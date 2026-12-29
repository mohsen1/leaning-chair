"""Check of the whole-chair solid model against CalculiX for one load case (default S5a, coarse mesh).
mode 'springs' : same bricks (C3D20), same loads, contact replaced by the converged closed set as spring elements -> checks elements, material axes, assembly, stress.
                 The CalculiX displacements are then used to test every contact point: closed points must be pressed together, open points must be apart.
mode 'contact' : CalculiX finds the open and closed contact areas itself (surface to surface, linear penalty). Started once and stopped by hand after about 8 minutes in the first load increment; no result, not used.
usage: global_ccx.py [case] [h] [springs|contact]"""
import os, sys, json, time, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from global_fe import Chair, ASH, KC, GP27
import global_run as gr
def export(c, path, mode):
    m = c.m; n = len(m.X); fmt = lambda v: f'{v:.9g}'
    with open(path+'.inp', 'w') as f:
        f.write('*NODE,NSET=NALL\n'+''.join(f'{i+1},{fmt(x)},{fmt(y)},{fmt(z)}\n' for i, (x, y, z) in enumerate(m.X)))
        for b, k in m.nb.items():
            idx = np.where(m.elb == k)[0]; f.write(f'*ELEMENT,TYPE=C3D20,ELSET=E{b}\n'); f.write(''.join(f'{i+1},'+','.join(map(str, m.conn[i, :15]+1))+',\n'+','.join(map(str, m.conn[i, 15:]+1))+'\n' for i in idx))
        a = c.mat; f.write(f"*MATERIAL,NAME=ASH\n*ELASTIC,TYPE=ENGINEERING CONSTANTS\n{a['EL']},{a['ER']},{a['ET']},{a['nLR']},{a['nLT']},{a['nRT']},{a['GLR']},{a['GLT']}\n{a['GRT']},293.\n")
        for b in m.nb: R = m.R[b]; f.write(f'*ORIENTATION,NAME=O{b}\n'+','.join(fmt(v) for v in np.r_[R[0], R[1]])+f'\n*SOLID SECTION,ELSET=E{b},MATERIAL=ASH,ORIENTATION=O{b}\n')
        ne = len(m.conn)+1; nn = n+1; fixed = []; B = c.B; st = np.arange(len(c.kk))
        def spring_ground(nd, d, k):
            nonlocal ne, nn; p = m.X[nd]-1000*d; f.write(f'*NODE\n{nn},{fmt(p[0])},{fmt(p[1])},{fmt(p[2])}\n*ELEMENT,TYPE=SPRINGA,ELSET=S{ne}\n{ne},{nd+1},{nn}\n*SPRING,ELSET=S{ne}\n\n{k:.8e}\n'); fixed.append(nn); ne += 1; nn += 1
        for r in range(c.nstruct if mode == 'springs' else 0):
            if c.act[r]: i = slice(B.indptr[r], B.indptr[r+1]); nd, dof = np.divmod(B.indices[i], 3); f.write(f'*ELEMENT,TYPE=SPRING2,ELSET=S{ne}\n{ne},{nd[0]+1},{nd[1]+1}\n*SPRING,ELSET=S{ne}\n{dof[0]+1},{dof[1]+1}\n{c.kk[r]:.8e}\n'); ne += 1
        for r in range(c.nstruct, len(c.kk)):
            if c.act[r]: i = slice(B.indptr[r], B.indptr[r+1]); nd, dof = np.divmod(B.indices[i], 3); d = np.zeros(3); d[dof] = B.data[i]; spring_ground(nd[0], d, c.kk[r])
        for i in np.where(c.dr > 0)[0]: spring_ground(i//3, np.eye(3)[i%3], c.dr[i])
        f.write('*BOUNDARY\n'+''.join(f'{i},1,3\n' for i in fixed))
        if mode == 'contact':
            f.write(f'*SURFACE INTERACTION,NAME=C\n*SURFACE BEHAVIOR,PRESSURE-OVERCLOSURE=LINEAR\n{KC},\n'); own = {b: k for b, k in m.nb.items()}
            def surf(nm, body, nodes):
                mk = np.zeros(n, bool); mk[nodes] = True; bs = [own[body]]+([own[d] for d in own if d[0] == 'D'] if body == 'P12' else []); e = np.where(np.isin(m.elb, bs))[0]; ls = []
                for k, fc in zip((1, 2, 3, 4, 5, 6), m.FACE): q = e[mk[m.conn[e][:, fc]].all(1)]; ls += [f'{i+1},S{k}\n' for i in q]
                f.write(f'*SURFACE,NAME={nm}\n'+''.join(ls)); return len(ls)
            J = {j['id']: j for j in m.J}
            for nm, a, b, nv, kind, ar in m.contacts:
                if kind == 'shoulder': rb, pb = J[nm]['rail'], J[nm]['post']; ax = int(np.argmax(abs(nv))); pl = m.X[a[0], ax]
                elif kind == 'seat': rb, pb = 'P12', 'P08' if nm == 'seatL' else 'P09'
                else: rb, pb = nm[:2], 'P08' if nm[:2] in ('D1', 'D2', 'D3') else 'P09'
                na, nb_ = a, b
                if kind == 'shoulder':                      # include the tenon perimeter nodes (shared) so that the faces next to the tenon are complete
                    bx = m.M[rb]['box']; on = np.where(abs(m.X[:, ax]-pl) < 1e-6)[0]; na = nb_ = on[np.all([(m.X[on, i] > bx[i][0]-1e-6) & (m.X[on, i] < bx[i][1]+1e-6) for i in range(3) if i != ax], axis=0)]
                    q = [(rb, na), (pb, nb_)]
                else: q = [(rb, na), (pb, nb_)]
                surf('R'+nm, *q[0]); surf('Q'+nm, *q[1]); f.write(f'*CONTACT PAIR,INTERACTION=C,TYPE=SURFACE TO SURFACE\nR{nm},Q{nm}\n')
        F = c.F.reshape(-1, 3); f.write('*STEP,INC=100\n*STATIC,SOLVER=SPOOLES\n'+('1.,1.\n' if mode == 'springs' else '0.5,1.\n')+'*CLOAD\n'+''.join(f'{i+1},{k+1},{F[i,k]:.9g}\n' for i in np.where(abs(F).max(1) > 1e-12)[0] for k in range(3) if abs(F[i, k]) > 1e-12)+'*NODE PRINT,NSET=NALL\nU\n*EL PRINT,ELSET=EP05\nS\n*END STEP\n')
def read(path, n):
    U = np.zeros((n, 3)); S = {}; mode = None
    for l in open(path+'.dat'):
        if 'displacements' in l: mode = 'u'; continue
        if 'stresses' in l: mode = 's'; S = {}; continue
        q = l.split()
        if mode == 'u' and len(q) == 4 and int(q[0]) <= n: U[int(q[0])-1] = [float(v) for v in q[1:]]
        if mode == 's' and len(q) >= 8: S[(int(q[0]), int(q[1]))] = [float(v) for v in q[2:8]]
    return U, S
if __name__ == '__main__':
    key = sys.argv[1] if len(sys.argv) > 1 else 'S5a'; h = float(sys.argv[2]) if len(sys.argv) > 2 else 10.; mode = sys.argv[3] if len(sys.argv) > 3 else 'springs'
    c = Chair(h); F, st = gr.loads(c, key); z = os.path.join(gr.WK, f'u_h{h:g}_{key}.npz'); act0 = np.load(z)['act'] if os.path.exists(z) else None; c.solve(F, st, act0=act0); wd = os.path.join(gr.WK, 'ccx'); os.makedirs(wd, exist_ok=True); tag = f'{key}_h{h:g}_{mode}'; p = os.path.join(wd, tag); export(c, p, mode); t = time.time()
    r = subprocess.run(['ccx', tag], cwd=wd, env=dict(os.environ, OMP_NUM_THREADS='2', CCX_NPROC_EQUATION_SOLVER='2'), capture_output=True, text=True); open(p+'.log', 'w').write(r.stdout); t = time.time()-t; U, S = read(p, len(c.m.X)); u = c.u.reshape(-1, 3)
    own = lambda uu: {k: float(np.hypot(*v['M'][1:])) for k, v in Chair.joint_forces(type('q', (), dict(m=c.m, u=uu.ravel(), fint=lambda s, mask: Chair.fint(c, mask, uu.ravel())))()).items()}
    A, B = own(u), own(U); K = {k: c.mean_disp(np.arange(len(u))) for k in ()}
    # fibre stress of P05: our 27-point values at the CalculiX points are compared through the same displacement field, so only maxima are compared
    e = np.where(c.m.elb == c.m.nb['P05'])[0]; ss = np.array([S[k] for k in sorted(S)]) if S else np.zeros((1, 6)); from global_fe import bmat; mx = 0
    from ofe import rot
    s27 = np.concatenate([np.einsum('kl,nli,ni->nk', c.Dm[1][1], bmat(c.m.X[c.m.conn[e]], xi)[0], c.u[c.dof[e]]) for xi, _ in GP27])
    gp = c.B@U.ravel(); bad = (gp < 0) != c.act; wrong = int(bad.sum()); worst = float(abs(gp[bad]).max()) if wrong else 0.      # contact conditions evaluated with the CalculiX displacements
    res = dict(contact_points=len(gp), contact_points_closed=int(c.act.sum()), contact_points_violating_sign_condition_with_ccx_result=wrong, largest_violation_mm=worst, case=key, h=h, mode=mode, dof=c.n, ccx_seconds=round(t), max_disp_own=float(np.linalg.norm(u, axis=1).max()), max_disp_ccx=float(np.linalg.norm(U, axis=1).max()), max_nodal_difference_mm=float(np.linalg.norm(U-u, axis=1).max()), joint_moments_own=A, joint_moments_ccx=B, max_moment_difference_Nm=max(abs(A[k]-B[k]) for k in A), P05_fibre_stress_own=[float(s27[:, 0].min()), float(s27[:, 0].max())], P05_stress_xx_ccx=[float(ss[:, 0].min()), float(ss[:, 0].max())])
    q = os.path.join(gr.OUT, 'calculix_check.json'); d = json.load(open(q)) if os.path.exists(q) else {}; d[tag] = res; json.dump(d, open(q, 'w'), indent=1); print(json.dumps({k: v for k, v in res.items() if 'joint_moments' not in k}, indent=1))
