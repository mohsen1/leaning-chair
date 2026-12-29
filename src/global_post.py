"""Post-processing of the solid model runs: net-section stress of legs and posts at the mortises, forces through the seat, member and joint utilisation tables.
usage: global_post.py h ; reads fea/global/work/u_h{h}_*.npz, writes fea/global/members_h{h}.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp, global_run as gr
from global_fe import Chair
MOR, MOR05 = 105., 80.      # mean and 5th percentile bending strength of clear ash (research/03_material_ash.md 2.2)
KEYS = ['S1', 'S2', 'S3', 'S4', 'S5a', 'S5b', 'D1', 'D2', 'U1', 'U2']
def net_props(post, f):
    """section properties of a post at height f with all mortises there empty (0.25 mm raster), axes e and z about the net centroid"""
    b = cp.members()[post]['box']; q = .25; e = np.arange(b[0][0]+q/2, b[0][1], q); z = np.arange(b[2][0]+q/2, b[2][1], q); E, Z = np.meshgrid(e, z, indexing='ij'); on = np.ones(E.shape, bool)
    for j in cp.joints():
        for m in j['mortises']:
            if j['post'] == post and m[1][0] <= f <= m[1][1]: on &= ~((E > m[0][0]) & (E < m[0][1]) & (Z > m[2][0]) & (Z < m[2][1]))
    A = on.sum()*q*q; ec, zc = E[on].mean(), Z[on].mean(); return A, ec, zc, ((E[on]-ec)**2).sum()*q*q, ((Z[on]-zc)**2).sum()*q*q, ((E[on]-ec)*(Z[on]-zc)).sum()*q*q, E[on], Z[on]
def bend(p, N, Me, Mz, c0):
    """extreme stress from axial force N at the gross centroid c0 and moments (N.m) about e and z, unsymmetrical bending.
    Includes exact axial-force eccentricity N*(c0 - c_net) about the net section centroid."""
    A, ec, zc, Izz, Iee, Iez, E, Z = p; Me, Mz = Me*1000 + N*(c0[1]-zc), Mz*1000 - N*(c0[0]-ec); D = Iee*Izz-Iez**2; x, y = E-ec, Z-zc
    a = (-Mz*Iee-Me*Iez)/D; b = (Me*Izz+Mz*Iez)/D; s = N/A+a*x+b*y; return float(np.abs(s).max())
def seat_domino_check(c):
    """Explicit check of the 6 seat Dominos (D1..D6) and the 5.9 mm ash lip above/below the 8 mm seat slots."""
    m = c.m; out = {}
    for d in cp.dominos(c.theta):
        did = d['id']; sel = (m.elb == m.nb[did])
        if not sel.any(): continue
        # Vertical shear force transferred through the Domino into the side rail (from Domino internal forces on rail face)
        f = c.fint(sel); nd = np.unique(m.conn[sel])
        e_face = d['e_face']; at_face = nd[abs(m.X[nd, 0] - e_face) < 1e-6]
        F_dom = f[at_face].sum(0)
        # Nominal bearing on 5.9 mm ash seat lip (depth 25 mm, width 22 mm -> lip shear plane 2*25*5.9 = 295 mm2, bearing 25*22 = 550 mm2)
        V_vert = float(abs(F_dom[1]))
        tau_lip = V_vert / (2.0 * cp.DOM_SEAT * 5.9)      # shear stress on two 5.9 mm lip planes (ash fv ~ 12.5 MPa mean, 9 MPa p05)
        sig_bear = V_vert / (cp.DOM_SEAT * cp.DOM_W)       # bearing pressure on seat slot wall (fc90 ~ 8.0 MPa)
        out[did] = dict(rail=d['rail'], glued=bool(d['glued']), F_N=F_dom.round(1).tolist(), V_vert_N=round(V_vert, 1),
                        lip_shear_MPa=round(tau_lip, 2), slot_bearing_MPa=round(sig_bear, 2), lip_shear_use_p05=round(tau_lip/9.0, 3))
    return out
def seat_link(c):
    """force and moment that each side rail applies to the seat, about the shoulder point of the seat-level rails (e = 15 or 355, f = 430, z = 0), frame axes"""
    m = c.m; f = c.fint((m.elb == m.nb['P12'])); f -= c.F.reshape(-1, 3)*np.isin(np.arange(len(m.X)), np.unique(m.conn[m.elb == m.nb['P12']]))[:, None]; nd = np.unique(m.conn[m.elb == m.nb['P12']]); out = {}
    for s, e in (('left', 15.), ('right', 355.)): i = nd[abs(m.X[nd, 0]-e) < 1e-6]; out[s] = dict(F=f[i].sum(0).tolist(), M=(np.cross(m.X[i]-[e, 430, 0], f[i]).sum(0)/1000).tolist())
    return out
def across_grain(c, j, R=3.):
    """wood of the post around one joint: largest stresses averaged over a sphere of radius R (N/mm2). Tension across the grain is what would start a split along the leg"""
    from scipy.spatial import cKDTree
    m = c.m; b = m.M[j['rail']]['box']; ax = 0 if j['dir'] == 'e' else 2; ctr = np.array([np.mean(q) for q in b]); ctr[ax] = b[ax][0]-12 if j['side'] < 0 else b[ax][1]+12
    ec = m.X[m.conn[:, :8]].mean(1); sel = (m.elb == m.nb[j['post']]) & (np.abs(ec[:, 1]-ctr[1]) < 40); S, X, idx = c.stress(sel); w = np.repeat(c.vol[idx][:, None]/8, 8, 1).ravel(); X = X.reshape(-1, 3); S = S.reshape(-1, 6)
    pick = np.where(np.abs(X[:, 1]-ctr[1]) < 28)[0]; T = cKDTree(X); out = np.zeros((len(pick), 6))
    for i, q in enumerate(T.query_ball_point(X[pick], R)): out[i] = (S[q]*w[q][:, None]).sum(0)/w[q].sum()
    s90 = (out[:, 1]+out[:, 2])/2+np.hypot((out[:, 1]-out[:, 2])/2, out[:, 5]); i = int(np.argmax(s90))
    return dict(tension_across_grain=float(s90[i]), at_efz=X[pick][i].round(1).tolist(), shear_along_grain=float(np.hypot(out[:, 3], out[:, 4]).max()), rolling_shear=float(np.abs(out[:, 5]).max()))
if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 10.; c = Chair(h); D = json.load(open(os.path.join(gr.OUT, f'solid_h{h:g}.json'))); out = dict(h=h, cases={}); m = c.m
    for k in KEYS:
        p = os.path.join(gr.WK, f'u_h{h:g}_{k}.npz')
        if not os.path.exists(p): continue
        c.u = np.load(p)['u'].astype(float); c.F, _ = gr.loads(c, k); r = dict(seat=seat_link(c), seat_dominos=seat_domino_check(c), net={}); 
        for post in ('P01', 'P02', 'P03', 'P04'):
            best = (0,)
            for j in cp.joints():
                if j['post'] != post: continue
                lo, hi = j['mortises'][0][1]; prop = net_props(post, (lo+hi)/2); bx = m.M[post]['box']; c0 = (np.mean(bx[0]), np.mean(bx[2]))
                for f in (lo-3, hi+3):
                    if not bx[1][0]+1 < f < bx[1][1]-1: continue
                    pl, F, M = c.section(post, f); s = bend(prop, F[1], M[0], M[2], c0)
                    if s > best[0]: best = (s, j['id'], pl, F[1], M[0], M[2])
            r['net'][post] = dict(zip(('sigma', 'at_joint', 'f', 'N', 'Me', 'Mz'), [float(v) if not isinstance(v, str) else v for v in best]))
        r['post_wood_3mm_average'] = {j['id']: across_grain(c, j) for j in m.J}
        q = max(r['post_wood_3mm_average'].items(), key=lambda v: v[1]['tension_across_grain']); print(f"     tension across the grain in the posts, 3 mm average: largest beside {q[0]} {q[1]['tension_across_grain']:.1f} N/mm2, beside J09 {r['post_wood_3mm_average']['J09']['tension_across_grain']:.1f}")
        nom = D[k]['nominal']; r['gross'] = {q: v['sigma'] for q, v in nom.items()}; mx = max(max(r['gross'].values()), max(v['sigma'] for v in r['net'].values())); r['max_sigma'] = mx; r['utilisation_mean'] = mx/MOR; r['utilisation_p05'] = mx/MOR05; out['cases'][k] = r
        g = max(r['gross'], key=r['gross'].get); w = max(r['net'], key=lambda q: r['net'][q]['sigma']); print(f"{k:4s} gross section {g} {r['gross'][g]:.1f} N/mm2 | at a mortise {w} {r['net'][w]['at_joint']} {r['net'][w]['sigma']:.1f} N/mm2 | use {mx/MOR:.2f} of mean, {mx/MOR05:.2f} of 5 % value | seat carries M {np.round(r['seat']['left']['M'][2],1)}, {np.round(r['seat']['right']['M'][2],1)} N.m, thrust {np.round(r['seat']['left']['F'][0])} N")
    for post in ('P01', 'P02', 'P03', 'P04'): out.setdefault('net_sections', {})[post] = {j['id']: dict(zip(('A', 'Izz', 'Iee'), [net_props(post, sum(j['mortises'][0][1])/2)[i] for i in (0, 3, 4)])) for j in cp.joints() if j['post'] == post}
    p = os.path.join(gr.OUT, 'hand_check.json')
    if os.path.exists(p):                      # moment balance of the lean mechanism: hand calculation = rail ends + seat ends
        H = json.load(open(p)); out['lean_balance'] = {}
        for k, r in out['cases'].items():
            if k in H: a = abs(H[k]['hand_total_Nm']); q = H[k]['solid_rail_end_sum_Nm']; e = r['seat']['left']['M'][2]+r['seat']['right']['M'][2]; out['lean_balance'][k] = dict(hand_Nm=a, rail_ends_Nm=abs(q), seat_ends_Nm=float(np.sign(q)*e), sum_Nm=float(abs(q)+np.sign(q)*e)); print('lean balance', k, {i: round(j, 1) for i, j in out['lean_balance'][k].items()})
    json.dump(out, open(os.path.join(gr.OUT, f'members_h{h:g}.json'), 'w'), indent=1)
