"""Fast version of the beam-frame model (frame3d.py) for calibration, second-order effects and Monte Carlo.
Same elements and springs as frame3d.Frame; assembly is vectorised and the solver is sparse. Checked against frame3d in __main__."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, frame3d as f3, demand as dm, chair_params as cp
JT = dm.JT
JID = {'P05L': 'J01', 'P05R': 'J02', 'P06L': 'J03', 'P06R': 'J04', 'P07L': 'J05', 'P07R': 'J06', 'P08r': 'J07', 'P08f': 'J08', 'P09r': 'J09', 'P09f': 'J10', 'P10r': 'J11', 'P10f': 'J12', 'P11r': 'J13', 'P11f': 'J14'}
def spring_keys(j): return j[:3]+('a' if j[3] in 'Lr' else 'b')
def kset(kb, kw=None, base=None):
    """dict joint -> strong-axis stiffness (N.mm/rad) => stiffness table for frame3d.chair"""
    b = dict(base or f3.K); out = dict(b)
    for j in JT: q = dict(b); q['kb'] = kb[j] if isinstance(kb, dict) else kb; q['kw'] = (kw[j] if isinstance(kw, dict) else kw) if kw is not None else q['kw']; out[spring_keys(j)] = q
    return out
_orig = f3.Frame.solve
def stiffness(s):
    """sparse stiffness of all beams and springs without supports, and the load vector"""
    X = np.array(s.X); n = len(X)*6; ne = len(s.el); a = np.array([e[0] for e in s.el]); b = np.array([e[1] for e in s.el]); sec = np.array([e[2] for e in s.el], float); up = np.array([e[3] for e in s.el]); E = np.array([e[5] or f3.MAT['E'] for e in s.el], float); G = np.array([e[6] or f3.MAT['G'] for e in s.el], float)
    d = X[b]-X[a]; L = np.linalg.norm(d, axis=1); x = d/L[:, None]; y = np.cross(up, x); y /= np.linalg.norm(y, axis=1)[:, None]; z = np.cross(x, y); R = np.stack([x, y, z], 1); bw, hh = sec.T; A = bw*hh; Iz = hh*bw**3/12; Iy = bw*hh**3/12; mn, mx = np.minimum(bw, hh), np.maximum(bw, hh); J = mx*mn**3*(1/3-.21*mn/mx*(1-mn**4/12/mx**4)); k = np.zeros((ne, 12, 12)); ky = 5/6
    ea, t = E*A/L, G*J/L; k[:, 0, 0] = k[:, 6, 6] = ea; k[:, 0, 6] = k[:, 6, 0] = -ea; k[:, 3, 3] = k[:, 9, 9] = t; k[:, 3, 9] = k[:, 9, 3] = -t
    for I, (v, r), sg in ((Iz, (1, 5), 1), (Iy, (2, 4), -1)):
        p = 12*E*I/(G*A*ky*L*L); c = E*I/(1+p); ix = [v, r, v+6, r+6]; m = np.array([[12/L**3, sg*6/L**2, -12/L**3, sg*6/L**2], [sg*6/L**2, (4+p)/L, -sg*6/L**2, (2-p)/L], [-12/L**3, -sg*6/L**2, 12/L**3, -sg*6/L**2], [sg*6/L**2, (2-p)/L, -sg*6/L**2, (4+p)/L]])*c
        for i in range(4):
            for j in range(4): k[:, ix[i], ix[j]] += m[i, j]
    T = np.zeros((ne, 12, 12)); 
    for i in range(4): T[:, 3*i:3*i+3, 3*i:3*i+3] = R
    ke = np.einsum('nki,nkl,nlj->nij', T, k, T, optimize=True); dof = np.hstack([a[:, None]*6+np.arange(6), b[:, None]*6+np.arange(6)]); s._k, s._T, s._dof = k, T, dof
    ns = len(s.sp); sa = np.array([q[0] for q in s.sp]); sb = np.array([q[1] for q in s.sp]); sR = np.array([q[2] for q in s.sp]); sk = np.array([q[3] for q in s.sp]); sT = np.zeros((ns, 6, 6)); sT[:, :3, :3] = sR; sT[:, 3:, 3:] = sR; kk = np.einsum('nki,nk,nkj->nij', sT, sk, sT); k2 = np.block([[kk, -kk], [-kk, kk]]); sd = np.hstack([sa[:, None]*6+np.arange(6), sb[:, None]*6+np.arange(6)])
    D = np.vstack([dof, sd]); V = np.concatenate([ke, k2]); f = np.zeros(n)
    for nd, F in s.F.items(): f[nd*6:nd*6+6] += F
    if getattr(s, 'extra', None) is not None: f += s.extra
    K = sp.csc_matrix((V.ravel(), (np.repeat(D, 12, 1).ravel(), np.tile(D, (1, 12)).ravel())), shape=(n, n)); return K, f
def mass(s, rho=690e-12):
    """lumped mass matrix diagonal (t, mm): beams only, rigid links and the seat cross beams carry no mass"""
    X = np.array(s.X); m = np.zeros(len(X)*6)
    for a, b, (bw, hh), up, tag, E, G in s.el:
        if tag in ('rigid', 'P12x'): continue
        L = np.linalg.norm(X[b]-X[a]); q = rho*bw*hh*L/2
        for n in (a, b): m[n*6:n*6+3] += q; m[n*6+3:n*6+6] += q*(bw*bw+hh*hh+L*L)/12
    return m
def fast_solve(s):
    K, f = stiffness(s); n = len(f); bi = np.array([nd*6+do for nd, do in s.bc]); bv = np.array([1e9 if do < 3 else 1e13 for _, do in s.bc]); K = (K+sp.csc_matrix((bv, (bi, bi)), shape=(n, n))).tocsc(); lu = sla.splu(K, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=0.); s.u = lu.solve(f); s.u += lu.solve(f-K@s.u); s.f = f; s.res = np.abs(K@s.u-f).max(); s.lu = lu; return s
f3.Frame.solve = fast_solve
def loads(fr, key, theta=None, dx=0., dz=0., q=1., ps=1.):
    """load case at true seat centreline X = xs (including backrest load on P07 at X = xs); dx, dz = seat shift, q = load factor"""
    jn = fr.jn; d = cp.derived(theta); t = np.radians(d['theta_deg'])
    xs = (cp.to_world((15, d['seat_left'][1], 0), theta)[0]+cp.to_world((355, d['seat_right'][1], 0), theta)[0])/2
    sy = (cp.to_world((15, d['seat_left'][1], 0), theta)[1]+cp.to_world((355, d['seat_right'][1], 0), theta)[1])/2
    ec_mid = (xs - d['A'][0] - 785.*np.sin(t)) / np.cos(t)
    ec_top = (xs - d['A'][0] - 800.*np.sin(t)) / np.cos(t)
    rail_y = cp.to_world((ec_mid, 785., -185.), theta)[1]; top = cp.to_world((ec_top, 800., -185.), theta)[1]
    b = lambda F: F*(top-100-sy)/(rail_y-sy)
    # Apply backrest load on P07 distributed linearly to nearest rail nodes around true seat centreline e = ec_mid
    def H_back(F):
        s_frac = float(np.clip((ec_mid - 15.) / cp.SPAN, 0., 1.))
        pts = sorted(jn['P07'].items())
        for (t0, n0), (t1, n1) in zip(pts[:-1], pts[1:]):
            if t0 - 1e-9 <= s_frac <= t1 + 1e-9:
                w1 = (s_frac - t0) / (t1 - t0); w0 = 1. - w1
                fr.load(n0, [q*w0*v for v in F]+[0, 0, 0]); fr.load(n1, [q*w1*v for v in F]+[0, 0, 0]); return
        fr.load(jn['P07'][.5], [q*v for v in F]+[0, 0, 0])
    L = lambda P, x=xs, z=dm.A_Z: f3.seat_load(fr, P*q, x+dx, z+dz); H = lambda r, F: fr.load(jn[r][.5], [q*v for v in F]+[0, 0, 0]); rear, front = ('P01', 'P02'), ('P03', 'P04')
    if key == 'S1': L(1300); st = []
    elif key == 'S2': L(1450*ps); H_back([0, 0, -b(450)]); st = [(p, 2) for p in rear]
    elif key == 'S3': L(1300, z=100.); st = []
    elif key == 'S4': L(1000); H('P06', [0, 0, 400]); st = [(p, 2) for p in front]
    elif key == 'S5a': L(1000, x=xs-57.8); H('P08', [300, 0, 0]); st = [('P02', 0), ('P04', 0)]
    elif key == 'S5b': L(1000, x=xs+52.2); H('P09', [-300, 0, 0]); st = [('P01', 0), ('P03', 0)]
    elif key == 'D1': L(1000*ps); H_back([0, 0, -b(300)]); st = [(p, 2) for p in rear]
    elif key == 'D2': L(800, x=xs+102.2, z=100.); st = []
    elif key == 'U1': L(1079); st = []
    elif key == 'U2': L(1079*.85, x=xs+60, z=-20.); H_back([0, 0, -140]); st = [(p, 2) for p in rear]
    elif key == 'R0': L(800); st = [(p, a) for p in fr.post for a in (0, 2)]
    elif key in ('RX+', 'RX-', 'RZ+', 'RZ-', 'RT'):
        L(800); st = [(p, a) for p in fr.post for a in (0, 2)]
        if key == 'RT': H('P08', [0, 0, 100]); H('P09', [0, 0, -100])
        else: H(*{'RX+': ('P08', [100, 0, 0]), 'RX-': ('P09', [-100, 0, 0]), 'RZ+': ('P06', [0, 0, 100]), 'RZ-': ('P05', [0, 0, -100])}[key])
    return st
def contact(fr, st):
    """one-way feet: one factorisation without floor, then the closed set is found by testing all 15 combinations on the 4 x 4 foot flexibility"""
    names = ('P01', 'P02', 'P03', 'P04'); ft = [fr.post[p]['foot'] for p in names]; fr.bc = [(fr.post[p]['foot'], d) for p, d in st]
    for n in ft:
        a = fr.node(fr.X[n]); fr.spring(a, n, np.eye(3), np.array([.5, .02, .5, 0, 0, 0]), 'gnd'); fr.bc += [(a, i) for i in range(6)]
    fr.solve(); u0 = fr.u; iy = np.array([n*6+1 for n in ft]); I = np.zeros((len(u0), 4)); I[iy, range(4)] = 1.; G = fr.lu.solve(I); S = G[iy]; KF = 1e9; best = None
    for m in range(15, 0, -1):
        ix = np.array([i for i in range(4) if m >> i & 1]); f = np.zeros(4); f[ix] = np.linalg.solve(S[np.ix_(ix, ix)]+np.eye(len(ix))/KF, -u0[iy][ix]); d = u0[iy]+S@f; bad = max(0, -f.min())+1e3*max(0, -np.delete(d, ix).min() if len(ix) < 4 else 0)
        if best is None or bad < best[0]: best = (bad, f)
        if bad < 1e-3: break
    fr.u = u0+G@best[1]; r = {(fr.post[p]['foot'], 1): best[1][i] for i, p in enumerate(names)}
    for nd, do in fr.bc:
        if do < 3: r[(nd, do)] = -1e9*fr.u[nd*6+do]
    fr.contact_error = best[0]; return fr, r, None
def case(key, theta=None, k=None, sec=None, E=None, G=None, dx=0., dz=0., q=1., pdelta=0, seat_fix=0., tip_guard=True):
    m0 = dict(f3.MAT); 
    if E: f3.MAT['E'] = E
    if G: f3.MAT['G'] = G
    try:
        U = None; ps = 1.
        for it in range(pdelta+1):
            fr = f3.chair(theta, k=k or f3.K, sec=sec, seat_fix=seat_fix); fr.gnd = {}
            if U is not None: fr.X = [x+u for x, u in zip(fr.X, U)]
            nx = len(fr.X)
            if key in ('S2', 'D1'):                      # EN 1728 6.4: raise the seat load until the chair does not tip backwards (front feet keep at least 10 N)
                X0, sp0 = list(fr.X), list(fr.sp)
                for _ in range(40):
                    fr.X, fr.sp, fr.F = list(X0), list(sp0), {}; st = loads(fr, key, theta, dx, dz, q, ps); fr, r, act = contact(fr, st)
                    if min(r[(fr.post['P03']['foot'], 1)], r[(fr.post['P04']['foot'], 1)]) >= 10. or not tip_guard: break
                    ps *= 1.02
                fr.ps = ps
            else: st = loads(fr, key, theta, dx, dz, q); fr, r, act = contact(fr, st)
            U = fr.u.reshape(-1, 6)[:nx, :3]
        return fr, r, fr.spring_forces()
    finally: f3.MAT.clear(); f3.MAT.update(m0)
def moments(sf): return {j: float(np.hypot(sf[j][4], sf[j][5])/1000) for j in JT}
def signed(sf): return {j: (sf[j][4]/1000, sf[j][5]/1000) for j in JT}
def feet(fr, r): return [float(r.get((fr.post[p]['foot'], 1), 0.)) for p in ('P01', 'P02', 'P03', 'P04')]
def member_stress(fr):
    """largest extreme-fibre stress |N|/A+|My|/W+|Mz|/W per member (gross section)"""
    fe = np.einsum('nij,njk,nk->ni', fr._k, fr._T, fr.u[fr._dof]); out = {}
    for i, e in enumerate(fr.el):
        if e[4][0] != 'P' or e[4] in ('P12x',): continue
        b, h = e[2]; W1, W2 = b*h*h/6, h*b*b/6
        for o in (0, 6): q = abs(fe[i, o])/(b*h)+abs(fe[i, o+4])/W1+abs(fe[i, o+5])/W2; out[e[4]] = max(out.get(e[4], 0), q)
    return out
if __name__ == '__main__':
    import time
    f3.Frame.solve = _orig; a = dm.case('S5a sideways 300 to lean +1000'); f3.Frame.solve = fast_solve; t = time.time(); b = case('S5a'); t = time.time()-t; print('fast %.0f ms'%(1000*t)); d = max(abs(moments(a[2])[j]-moments(b[2])[j]) for j in JT); print('largest moment difference between frame3d.py and the fast solver: %.2e N.m'%d)
    for q, n in dict(S1='S1 seat static 1300', S2='S2 seat+back static', S3='S3 front edge 1300', S4='S4 leg forward 400+1000', S5b='S5b sideways 300 away +1000', D2='D2 durability front corner 800 (lean side)').items(): x, y = case(q, tip_guard=False), dm.case(n); print(q, 'largest difference to demand.py %.3f N.m'%max(abs(moments(x[2])[j]-moments(y[2])[j]) for j in JT), 'contact error', x[0].contact_error)
    for k in ('S1', 'S5a', 'U1'):
        A, B = moments(case(k)[2]), moments(case(k, pdelta=4)[2]); print(k, 'P-delta factor on the largest left-right rail moment', round(max(B[j] for j in JT[:6])/max(A[j] for j in JT[:6]), 3))
