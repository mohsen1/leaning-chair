"""Surface mesh and results of the whole-chair solid model for the web manual -> fea/viewer/*.json (schema in fea/viewer/README.md).
usage: global_viewer.py [h]   needs fea/global/work/u_h{h}_{case}.npz from global_run.py"""
import os, sys, json, base64; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp, global_run as gr
from global_fe import Chair, bmat
from global_mesh import COR
OUT = os.path.join(gr.ROOT, 'fea', 'viewer'); CASES = ['U1', 'S1', 'S2', 'S4', 'S5a', 'S5b']
TXT = dict(U1='A 110 kg person sits in the middle of the seat. Vertical load only.', S1='EN 1728 seat static test: 1300 N on the seat.', S2=f'EN 1728 seat and back static test: 1450 N on the seat, {gr._FB_S2} N backwards on the back rail at the seat centreline, stops behind the rear feet.',
           S4='EN 1728 leg forward test: 400 N forwards at the rear seat rail, 1000 N on the seat, stops in front of the front feet.', S5a='EN 1728 leg sideways test towards the lean side: 300 N sideways, 1000 N on the seat, stops beside the lean-side feet.', S5b='EN 1728 leg sideways test away from the lean side: 300 N sideways, 1000 N on the seat, stops beside the other feet.')
b64 = lambda a: base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def skin(c):
    """outer quads: (body, face nodes (4), plane id). Hidden tenons, mortises and rail end faces are left out"""
    m = c.m; Q, E = [], []
    for k in range(6): Q.append(m.conn[:, m.FACE[k][:4]]); E.append(np.arange(len(m.conn)))
    fid = np.repeat(np.arange(6), len(m.conn)); Q, E = np.vstack(Q), np.concatenate(E); key = np.sort(Q, 1); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True); keep = cnt[inv.ravel()] == 1; Q, E, fid = Q[keep], E[keep], fid[keep]
    X = m.X[Q].mean(1); Xw = c.Xw[Q].mean(1); ok = np.zeros(len(Q), bool); body = m.elb[E]
    for b, k in m.nb.items():
        s = body == k
        if b[0] == 'D': continue
        if b == 'P12': ok |= s & (X[:, 0] > 15.01) & (X[:, 0] < 354.99) & ~((abs(X[:, 0]-15) < .01) | (abs(X[:, 0]-355) < .01)); continue
        bx = m.M[b]['box']; ax = {'e': 0, 'f': 1, 'z': 2}[m.M[b]['axis']]; on = np.zeros(len(Q), bool); inside = np.ones(len(Q), bool)
        for i in range(3): inside &= (X[:, i] > bx[i][0]-.01) & (X[:, i] < bx[i][1]+.01)
        for i in range(3):
            if i == ax and ax != 1: continue
            on |= (abs(X[:, i]-bx[i][0]) < .01) | (abs(X[:, i]-bx[i][1]) < .01)
        if ax == 1 and cp.FLAT_FEET:
            on |= abs(Xw[:, 1]) < 0.05
        ok |= s & on & inside
    return Q[ok], body[ok], fid[ok], E[ok]
def node_stress(c):
    """fibre-direction stress at element corners, averaged per member and node"""
    m = c.m; Xe = m.X[m.conn]; ue = c.u[c.dof]; n = len(m.X); key = m.elb.astype(np.int64)*n; S = np.zeros((len(m.conn), 8))
    for i, q in enumerate(COR-1.):
        for k, (_, CT, _) in c.Dm.items():
            j = np.where(c.mt == k)[0]
            for a in range(0, len(j), 6000): jj = j[a:a+6000]; B, _ = bmat(Xe[jj], q); S[jj, i] = np.einsum('l,nli,ni->n', CT[0], B, ue[jj], optimize=True)
    kk = (key[:, None]+m.conn[:, :8]).ravel(); uq, inv = np.unique(kk, return_inverse=True); v = np.bincount(inv, S.ravel())/np.bincount(inv); return uq, v, n
if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 10.; c = Chair(h); m = c.m; Q, body, fid, E = skin(c); vk = np.stack([np.repeat(body, 4), Q.ravel(), np.repeat(fid, 4)], 1); uq, inv = np.unique(vk, axis=0, return_inverse=True); inv = inv.ravel().reshape(-1, 4)
    ctr = {k: m.X[np.unique(m.conn[m.elb == k])].mean(0) for k in m.nb.values()}; P = c.Xw[uq[:, 1]]; tri = np.vstack([inv[:, [0, 1, 2]], inv[:, [0, 2, 3]]]); tb = np.r_[body, body]; te = np.r_[E, E]
    ec = c.Xw[m.conn[te][:, :8]].mean(1); nn = np.cross(P[tri[:, 1]]-P[tri[:, 0]], P[tri[:, 2]]-P[tri[:, 0]]); flip = (nn*(P[tri].mean(1)-ec)).sum(1) < 0; tri[flip] = tri[flip][:, [0, 2, 1]]
    o = np.argsort(tb, kind='stable'); tri, tb = tri[o], tb[o]; parts = [dict(id=b, name='Seat' if b == 'P12' else m.M[b]['name'], indexStart=int(3*np.searchsorted(tb, k)), indexCount=int(3*(tb == k).sum())) for b, k in m.nb.items() if (tb == k).any()]
    ps = 0.03; assert len(P) < 65536; os.makedirs(OUT, exist_ok=True)
    mesh = dict(schema='leaning-chair-fea/1', units='mm', axes='X right, Y up, Z front (same as the manufacturer GLB, times 1000)', vertexCount=len(P), triangleCount=len(tri), positionScale=ps, positions=b64(np.round(P/ps).astype('<i2')), indices=b64(tri.astype('<u2')), parts=parts); json.dump(mesh, open(OUT+'/mesh.json', 'w'), separators=(',', ':'))
    index = []; R = json.load(open(os.path.join(gr.OUT, f'solid_h{h:g}.json')))
    for k in CASES:
        c.u = np.load(os.path.join(gr.WK, f'u_h{h:g}_{k}.npz'))['u'].astype(float); U = (c.u.reshape(-1, 3)@c.Q.T)[uq[:, 1]]; kk, v, n = node_stress(c); s = v[np.searchsorted(kk, uq[:, 0].astype(np.int64)*n+uq[:, 1])]; F, st = gr.loads(c, k); mx = float(np.linalg.norm(U, axis=1).max()); ds = max(abs(U).max()/32000, 1e-6); ss = .01
        r = R[k]; jm = {a: round(float(np.hypot(b['M'][1], b['M'][2])), 1) for a, b in r['joints'].items()}; from global_frame import JID
        arrows = []; f = F.reshape(-1, 3)
        top = {'P12': 'seat', 'P07': 'back rail', 'P06': 'rear seat rail', 'P08': 'left side rail', 'P09': 'right side rail'}
        for b, lab in top.items():
            i = np.unique(m.conn[m.elb == m.nb[b]]); g = f[i]; w = np.linalg.norm(g, axis=1)
            if w.sum() > 5: arrows.append(dict(on=lab, point=(np.abs(w)@c.Xw[i]/w.sum()).round(1).tolist(), force_N=(c.Q@g.sum(0)).round(0).tolist()))
        d = dict(schema='leaning-chair-fea/1', id=k, name=gr.NAMES[k], text=TXT[k], displacementScale=ds, displacement=b64(np.round(U/ds).astype('<i2')), maxDisplacement=round(mx, 2), scalarName='stress along the grain', scalarUnit='N/mm2', scalarSigned=True, scalarScale=ss, scalar=b64(np.clip(np.round(s/ss), -32000, 32000).astype('<i2')), scalarRange=[round(float(s.min()), 1), round(float(s.max()), 1)], displayRange=[-30, 30], suggestedExaggeration=int(max(1, round(60/mx))), loads=arrows, floorReactions={p: r['reactions']['floor'+p][1].__round__(0) for p in ('P01', 'P02', 'P03', 'P04')}, jointMoments_Nm={JID[a]: b for a, b in jm.items()})
        json.dump(d, open(f'{OUT}/case_{k}.json', 'w'), separators=(',', ':')); index.append(dict(id=k, file=f'case_{k}.json', name=d['name'], text=TXT[k], maxDisplacement=d['maxDisplacement'], worstJoint=max(d['jointMoments_Nm'], key=d['jointMoments_Nm'].get), worstJointMoment_Nm=max(d['jointMoments_Nm'].values()))); print(k, 'max displacement', round(mx, 2), 'stress', d['scalarRange'], 'loads', arrows)
    jj = {}
    for j in cp.joints(): q = np.array([np.mean([m[i] for m in j['mortises']]) for i in range(3)]); jj[j['id']] = dict(point=cp.to_world(tuple(q), 10.).round(1).tolist() if hasattr(cp.to_world(tuple(q), 10.), 'round') else [round(float(v), 1) for v in cp.to_world(tuple(q), 10.)], post=j['post'], rail=j['rail'])
    json.dump(dict(schema='leaning-chair-fea/1', mesh='mesh.json', joints=jj, cases=index), open(OUT+'/index.json', 'w'), indent=1); tot = sum(os.path.getsize(os.path.join(OUT, q)) for q in os.listdir(OUT)); print('vertices', len(P), 'triangles', len(tri), 'total size %.2f MB'%(tot/1e6))
