"""Runs the EN 12520 / EN 1728 load cases, daily use and stiffness cases on the whole-chair solid model.
usage: global_run.py h [case keys...]  |  global_run.py lean9.5 [case keys...]     results: fea/global/solid_h{h}.json (summary) and fea/global/work/*.npz (displacements, not a deliverable)"""
import os, sys, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp
from global_fe import Chair
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'fea', 'global'); WK = os.path.join(OUT, 'work'); os.makedirs(WK, exist_ok=True)
XS, ZB, ZF = 7.8, ('P01', 'P02'), ('P03', 'P04')          # seat centre X; loading point A is z = +5 (175 mm in front of the back rail face)
def geo(theta=None):
    """Height of P07 axis and top edge at the true seat centreline X_world = XS (EN 1728 6.4), plus seat centre Y."""
    d = cp.derived(theta); t = np.radians(d['theta_deg'])
    xs = (cp.to_world((15, d['seat_left'][1], 0), theta)[0] + cp.to_world((355, d['seat_right'][1], 0), theta)[0]) / 2
    ec_mid = (xs - d['A'][0] - 785.*np.sin(t)) / np.cos(t)
    ec_top = (xs - d['A'][0] - 800.*np.sin(t)) / np.cos(t)
    rail_y = cp.to_world((ec_mid, 785., -185.), theta)[1]
    top = cp.to_world((ec_top, 800., -185.), theta)[1]
    sy = (cp.to_world((15, d['seat_left'][1], 0), theta)[1] + cp.to_world((355, d['seat_right'][1], 0), theta)[1]) / 2
    return rail_y, top, sy, xs
def loads(c, key):
    """-> force vector, stops [(foot, axis 0=X 2=Z, direction that is blocked)]"""
    th = c.theta; rail_y, top, sy, xs = geo(th); eps = 1e-6
    L = lambda V, x=xs, z=5.: c.seat_load(V, x, z)
    # Apply backrest push centred on the true seat centreline X = xs (not P07 geometric midpoint e=185)
    back = lambda F: c.rail_push('P07', lambda X: abs(X[:, 2]+170) < eps, (125, 100, 100), [0, 0, -F], center_x=xs)
    rear = lambda F: c.rail_push('P06', lambda X: abs(X[:, 2]+200) < eps, (50, 50, 50), [0, 0, F])
    sidel = lambda F: c.rail_push('P08', lambda X: abs(X[:, 0]+15) < eps, (50, 50, 50), [F, 0, 0]); sider = lambda F: c.rail_push('P09', lambda X: abs(X[:, 0]-385) < eps, (50, 50, 50), [F, 0, 0])
    sideZ = lambda F: c.rail_push('P08', lambda X: abs(X[:, 0]+15) < eps, (60, 60, 60), [0, 0, F])+c.rail_push('P09', lambda X: abs(X[:, 0]-385) < eps, (60, 60, 60), [0, 0, -F])
    rs = [(p, 2, -1) for p in ZB]; fs = [(p, 2, 1) for p in ZF]; allst = [(p, a, s) for p in ZB+ZF for a in (0, 2) for s in (1, -1)]; g = lambda: c.gravity()
    return {
     'S1': lambda: (L(1300), []),
     'S2': lambda: (L(1450)+back(450*(top-100-sy)/(rail_y-sy)), rs),
     'S3': lambda: (L(1300, z=100.), []),
     'S4': lambda: (L(1000)+rear(400), fs),
     'S5a': lambda: (L(1000, x=-50.)+sidel(300), [('P02', 0, 1), ('P04', 0, 1)]),
     'S5b': lambda: (L(1000, x=60.)+sider(-300), [('P01', 0, -1), ('P03', 0, -1)]),
     'D1': lambda: (L(1000)+back(300*(top-100-sy)/(rail_y-sy)), rs),
     'D2': lambda: (L(800, x=110., z=100.), []),
     'U1': lambda: (L(1079), []),
     'U2': lambda: (L(1079*.85, x=XS+60, z=-20.)+back(140), rs),
     'G': lambda: (g(), []),
     'R0': lambda: (L(800), allst), 'RX+': lambda: (L(800)+sidel(100), allst), 'RX-': lambda: (L(800)+sider(-100), allst), 'RZ-': lambda: (L(800)+c.rail_push('P05', lambda X: abs(X[:, 2]-200) < eps, (50, 50, 50), [0, 0, -100]), allst), 'RZ+': lambda: (L(800)+rear(100), allst), 'RT': lambda: (L(800)+sideZ(100), allst),
    }[key]()
_ry, _tp, _sy, _ = geo()
_FB_S2, _FB_D1 = round(450*(_tp-100-_sy)/(_ry-_sy)), round(300*(_tp-100-_sy)/(_ry-_sy))
NAMES = dict(S1='Seat static 1300 N', S2=f'Seat 1450 N + back rail {_FB_S2} N', S3='Front edge 1300 N', S4='Leg forward 400 N + 1000 N', S5a='Sideways 300 N to lean side + 1000 N', S5b='Sideways 300 N away from lean + 1000 N', D1=f'Durability 1000 N + back rail {_FB_D1} N', D2='Durability front corner 800 N, lean side', U1='Daily use: 110 kg seated, centred', U2='Daily use: 110 kg, 60 mm to lean side, leaning back')
DEMAND = dict(S1='S1 seat static 1300', S2='S2 seat+back static', S3='S3 front edge 1300', S4='S4 leg forward 400+1000', S5a='S5a sideways 300 to lean +1000', S5b='S5b sideways 300 away +1000', D1='D1 durability 1000+300', D2='D2 durability front corner 800 (lean side)', U1='U1 seated 110 kg centred', U2='U2 seated 110 kg, 60 mm to lean side, leaning back')
def keypoints(c):
    m = c.m; P7 = m.nb['P07']; n = lambda b, f: np.unique(m.conn[m.elb == m.nb[b]])[f(m.X[np.unique(m.conn[m.elb == m.nb[b]])])]; mid = lambda ln, v: ln[np.argmin(abs(ln-v))]; em, zm = mid(m.e, 185.), mid(m.z, 0.)
    K = {'back rail centre': n('P07', lambda X: abs(X[:, 0]-em) < 1e-6), 'front rail centre': n('P05', lambda X: abs(X[:, 0]-em) < 1e-6), 'rear rail centre': n('P06', lambda X: abs(X[:, 0]-em) < 1e-6), 'left side rail centre': n('P08', lambda X: abs(X[:, 2]-zm) < 1e-6), 'right side rail centre': n('P09', lambda X: abs(X[:, 2]-zm) < 1e-6), 'seat centre': n('P12', lambda X: (abs(X[:, 0]-em) < 1e-6) & (abs(X[:, 2]-zm) < 1e-6))}
    return {k: c.mean_disp(v).round(4).tolist() for k, v in K.items()}
def near_joint(c, X, elb, pad=10.):
    """True where a point lies within pad of a tenon, mortise, shoulder or loose tenon"""
    m = c.m; out = np.zeros(len(X), bool)
    for j in m.J:
        b = m.M[j['rail']]['box']; ax = 0 if j['dir'] == 'e' else 2; sh = b[ax][0] if j['side'] < 0 else b[ax][1]; lo = [r[0] for r in b]; hi = [r[1] for r in b]
        if j['side'] < 0: lo[ax], hi[ax] = sh-30, sh
        else: lo[ax], hi[ax] = sh, sh+30
        out |= np.all((X > np.array(lo)-pad) & (X < np.array(hi)+pad), axis=1)
    for d in cp.dominos(c.theta): out |= (abs(X[:, 0]-d['e_face']) < 15+pad) & (abs(X[:, 1]-d['f']) < 4+pad) & (abs(X[:, 2]-d['z']) < 11+pad)
    return out
def stress_summary(c):
    S, X, idx = c.stress(); m = c.m; res = {}; elb = m.elb; nj = near_joint(c, X.reshape(-1, 3), None).reshape(X.shape[:2])
    for b in cp.members(c.theta) | {'P12': 0}:
        q = elb == m.nb[b]; s = S[q].reshape(-1, 6); clear = ~nj[q].ravel(); xx = X[q].reshape(-1, 3); r = {}
        for nm, msk in (('clear', clear), ('joint_zone', ~clear)):
            if not msk.any(): continue
            t = s[msk]; r[nm] = dict(sL_max=float(t[:, 0].max()), sL_min=float(t[:, 0].min()), tau_max=float(np.hypot(t[:, 3], t[:, 4]).max()), roll_max=float(abs(t[:, 5]).max()), sR_max=float(t[:, 1].max()), sT_max=float(t[:, 2].max()), sR_min=float(t[:, 1].min()), sT_min=float(t[:, 2].min()), at=xx[msk][np.argmax(abs(t[:, 0]))].round(0).tolist())
        res[b] = r
    return res, S, X
def nominal(c):
    """largest nominal beam stress N/A + M/W per member outside the joint zones, gross 30 x 30 section"""
    m = c.m; out = {}
    for b, mm in m.M.items():
        ax = {'e': 0, 'f': 1, 'z': 2}[mm['axis']]; ln = (m.e, m.f, m.z)[ax]; lo, hi = mm['box'][ax]; pl = [v for v in ln if lo+.5 < v < hi-.5]; best = (0,)
        ax_mid = [np.mean(q) for q in mm['box']]
        for v in pl[::1 if len(pl) < 25 else 2]:
            p = np.array(ax_mid); p[ax] = v
            if any(abs(v-np.mean(m.M[j['rail']]['box'][ax])) < 14.9 for j in m.J if j['post'] == b): continue
            _, F, M = c.section(b, v); o = [i for i in range(3) if i != ax]; sig = abs(F[ax])/900+(abs(M[o[0]])+abs(M[o[1]]))*1000/4500; tau = 1.5*np.hypot(F[o[0]], F[o[1]])/900+abs(M[ax])*1000/(.208*27000)
            if sig > best[0]: best = (float(sig), float(v), float(F[ax]), float(M[o[0]]), float(M[o[1]]), float(tau))
        out[b] = dict(zip(('sigma', 'pos', 'N', 'Ma', 'Mb', 'tau'), best))
    return out
_co = {}
def coarse_guess(c, k, h0=10.):
    """first guess of the open and closed contact points, mapped from the coarser run (nearest point of the same contact face)"""
    from scipy.spatial import cKDTree; f = os.path.join(WK, f'u_h{h0:g}_{k}.npz')
    if c.h >= h0 or not os.path.exists(f): return None
    if h0 not in _co: _co[h0] = Chair(h0, verbose=False)
    d = _co[h0]; _, st = loads(c, k); a0 = np.load(f)['act'].astype(bool); d.build_contacts(st); c.build_contacts(st)
    if len(a0) != len(d.kk): return None
    out = np.ones(len(c.kk), bool); i = j = 0
    for (n1, _, b1, *_r), (n2, _, b2, *_q) in zip(d.m.contacts, c.m.contacts): assert n1 == n2; out[j:j+len(b2)] = a0[i:i+len(b1)][cKDTree(d.m.X[b1]).query(c.m.X[b2])[1]]; i += len(b1); j += len(b2)
    for t in np.unique(c.tag[c.nstruct:]): out[c.tag == t] = a0[d.tag == t].mean() > .5
    return out
def run(h, keys, **kw):
    tag = kw.pop('tag', ''); path = os.path.join(OUT, f'solid_h{h:g}{tag}.json'); kw.setdefault('hmax', max(25., 2*h)); c = Chair(h, **kw); res = json.load(open(path)) if os.path.exists(path) else {}; act = None
    for k in keys:
        t = time.time(); F, st = loads(c, k); wf = os.path.join(WK, f'u_h{h:g}{tag}_{k}.npz'); old = np.load(wf)['act'] if os.path.exists(wf) else None; c.solve(F, st, act0=old if old is not None and len(old) >= sum(len(q[1]) for q in c.m.contacts) else (g if (g := coarse_guess(c, k)) is not None else act)); act = c.act; ss, S, X = stress_summary(c); jf = c.joint_forces()
        r = dict(name=NAMES.get(k, k), dof=int(c.n), contact_iterations=int(c.nit), unconverged=c.unconv, reactions={a: b.round(3).tolist() for a, b in c.react().items()}, balance=c.balance(), joints={a: dict(F=b['F'].round(2).tolist(), M=b['M'].round(3).tolist()) for a, b in jf.items()}, disp_world_mm=keypoints(c), max_disp=float(np.linalg.norm(c.u.reshape(-1, 3), axis=1).max()), stress=ss, nominal=nominal(c))
        if os.path.exists(path): res = json.load(open(path))
        res[k] = r; json.dump(res, open(path, 'w'), indent=1); np.savez_compressed(os.path.join(WK, f'u_h{h:g}{tag}_{k}.npz'), u=c.u.astype(np.float32), act=c.act, p=c.p.astype(np.float32))
        jm = {a: round(float(np.hypot(b['M'][1], b['M'][2])), 1) for a, b in jf.items()}; print(f"h={h:g} {k:4s} {time.time()-t:5.0f}s it={c.nit} unconv={c.unconv} feet={[round(float(c.react()['floor'+p][1])) for p in ZB+ZF]} work err {r['balance']['work_error_rel']:.1e} M={jm} back rail u={r['disp_world_mm']['back rail centre']}", flush=True)
if __name__ == '__main__':
    if sys.argv[1] == 'lean9.5': run(10., sys.argv[2:] or ['S2', 'S5a'], theta=9.5, tag='_lean9.5'); sys.exit()
    h = float(sys.argv[1]); keys = sys.argv[2:] or ['S1', 'S3', 'D2', 'U1', 'S2', 'D1', 'U2', 'S4', 'S5a', 'S5b', 'G', 'R0', 'RX+', 'RX-', 'RZ-', 'RZ+', 'RT']; run(h, keys)
