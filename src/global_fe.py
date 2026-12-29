"""Whole-chair orthotropic solid FE on global_mesh.Mesh. 20-node bricks, 27 integration points, PARDISO, one-way contact by active set.
Units N, mm, MPa. Unknowns and mesh are in FRAME axes (e, f, z); loads and floor are given in WORLD (GLB) axes and rotated."""
import os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp, sparse_solve, chair_params as cp, ofe
from global_mesh import Mesh, shape, dshape
ASH = dict(EL=13000., ER=1500., ET=820., GLR=1340., GLT=890., GRT=270., nLR=.30, nLT=.52, nRT=.70)     # research/material_ash.json, mean, 12 % MC
RHO = 690e-12          # t/mm3
KC = 5e4               # contact penalty N/mm3
KFLOOR = 5e4           # vertical stiffness of floor + sole per foot, N/mm (hard floor)
KSTOP = 5e4
g3 = [-np.sqrt(.6), 0., np.sqrt(.6)]; w3 = [5/9, 8/9, 5/9]
GP27 = [((a, b, c), wa*wb*wc) for a, wa in zip(g3, w3) for b, wb in zip(g3, w3) for c, wc in zip(g3, w3)]
g2 = [-1/np.sqrt(3), 1/np.sqrt(3)]; GP8 = [((a, b, c), 1.) for a in g2 for b in g2 for c in g2]
def bmat(X, xi):
    dN = dshape(*xi); J = np.einsum('ia,nib->nab', dN, X); dt = np.linalg.det(J); D = np.einsum('ia,nab->nib', dN, np.linalg.inv(J).transpose(0, 2, 1)); n = len(X); B = np.zeros((n, 6, 60)); x, y, z = D[..., 0], D[..., 1], D[..., 2]
    B[:, 0, 0::3] = x; B[:, 1, 1::3] = y; B[:, 2, 2::3] = z; B[:, 3, 0::3] = y; B[:, 3, 1::3] = x; B[:, 4, 0::3] = z; B[:, 4, 2::3] = x; B[:, 5, 1::3] = z; B[:, 5, 2::3] = y
    return B, np.abs(dt)
class Chair:
    def __init__(s, h=10., theta=None, mat=ASH, verbose=True, seat_scale=1., drop=(), **kw):
        """seat_scale: factor on the stiffness of the seat panel; drop: kinds of contact that are left out ('seat', 'slot', 'shoulder'). Both are used by global_triangle.py only"""
        t = time.time(); s.m = m = Mesh(h, theta=theta, **kw); s.mat = mat; s.seat_scale = seat_scale; m.contacts = [q for q in m.contacts if q[4] not in drop]; s.C = ofe.cmat(mat); s.n = 3*len(m.X); s.theta = theta; s.h = h; d = m.d
        s.Q = np.array([d['E'], d['F'], d['Z']]).T                 # world = Q @ frame
        s.A = np.array(d['A']); s.Xw = m.X@s.Q.T+s.A; s.up = s.Q.T@np.array([0, 1., 0]); s.xw = s.Q.T@np.array([1., 0, 0]); s.zw = np.array([0, 0, 1.])
        s.assemble(); s.feet(); 
        if verbose: print(f'  mesh h={h}: {len(m.conn)} bricks, {s.n} dof, assembled in {time.time()-t:.1f}s', flush=True)
    def assemble(s):
        m = s.m; Xe = m.X[m.conn]; rel = np.round(Xe-Xe[:, :1], 5).reshape(len(Xe), -1); mt = np.array([{'f': 0, 'e': 1, 'z': 2, 's': 3}[('s' if b == 'P12' else 'e' if b[0] == 'D' else m.M[b]['axis'])] for b in m.bodies])[m.elb]; s.mt = mt
        s.Dm = {}
        for b in m.bodies:
            k = {'f': 0, 'e': 1, 'z': 2, 's': 3}['s' if b == 'P12' else 'e' if b[0] == 'D' else m.M[b]['axis']]; T = ofe.rot(m.R[b]); s.Dm[k] = (T.T@s.C@T, s.C@T, m.R[b])
        uq, first, inv = np.unique(np.c_[mt, rel], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); s.uq, s.inv = len(uq), inv; KE = np.zeros((len(uq), 60, 60)); vol = np.zeros(len(uq)); s.first = first
        for k, (D, _, _) in s.Dm.items():
            ii = np.where(mt[first] == k)[0]
            for xi, w in GP27:
                B, dt = bmat(Xe[first[ii]], xi); KE[ii] += np.einsum('nki,kl,nlj,n->nij', B, D, B, dt*w, optimize=True); vol[ii] += dt*w
        if s.seat_scale != 1.: KE[mt[first] == 3] *= s.seat_scale
        s.KE, s.vol = KE, vol[inv]; n = s.n; iu = np.triu_indices(60); K = sp.csr_matrix((n, n)); s.dof = (m.conn[:, :, None]*3+np.arange(3)).reshape(len(m.conn), 60)
        for a in range(0, len(m.conn), 12000):
            dof = s.dof[a:a+12000]; v = KE[inv[a:a+12000]][:, iu[0], iu[1]]; r, c = dof[:, iu[0]], dof[:, iu[1]]; lo, hi = np.minimum(r, c), np.maximum(r, c)
            K = K+sp.csr_matrix((v.ravel(), (lo.ravel(), hi.ravel())), shape=(n, n))
        s.Ku = K                                                     # upper triangle
        # lumped (HRZ) and consistent-enough mass per node, volume based
        N2 = np.zeros((len(uq), 20))
        for xi, w in GP27:
            N = shape(*xi); 
            for k in s.Dm: ii = np.where(mt[first] == k)[0]; _, dt = bmat(Xe[first[ii]], xi); N2[ii] += dt[:, None]*w*N[None]**2
        N2 *= (vol/N2.sum(1))[:, None]; s.nv = np.bincount(m.conn.ravel(), N2[inv].ravel(), minlength=len(m.X))        # nodal volume
    def feet(s):
        m = s.m; P = m.d['pitch']; h = m.d['h']; s.foot = {}
        for pid, e0, f0, z0 in (('P01', 0, 0, -185), ('P02', P, h, -185), ('P03', 0, 0, 185), ('P04', P, h, 185)):
            el = np.unique(m.conn[m.elb == m.nb[pid]]); X = m.X[el]; zs = z0-15 if z0 < 0 else z0+15; zin_v = z0+15 if z0 < 0 else z0-15
            if cp.FLAT_FEET:
                # Full 30.46 x 30 mm flat floor-parallel foot face on Y_world = 0 with 8-node quadratic face area weights
                on, ar = s.face(pid, lambda Xf: abs((Xf @ s.Q.T + s.A)[:, 1]) < 1e-3)
                w = ar / ar.sum(); base = on
            else:
                on = el[(abs(X[:, 0]-e0-15) < 1e-6) & (abs(X[:, 1]-f0) < 1e-6)]; on = on[np.argsort(m.X[on, 2])]; z = m.X[on, 2]; w = np.zeros(len(on))
                for i in range(0, len(on)-2, 2): L = z[i+2]-z[i]; w[i:i+3] += L*np.array([1, 4, 1])/6
                w = w/w.sum(); base = el[abs(X[:, 1]-f0) < 1e-6]
            s.foot[pid] = dict(edge=on, w=w, zface=base[abs(m.X[base, 2]-zs) < 1e-6], zin=base[abs(m.X[base, 2]-zin_v) < 1e-6], base=base)
    # --- constraint rows: gap = B u, force = k * max(0, -gap)  ----------------------------------
    def build_contacts(s, stops=(), bilateral=False):
        r, c, v, k, tag = [], [], [], [], []; n = 0
        def add(node, vec, kk, tg, other=None, ivec=None):
            nonlocal n
            for i in range(3):
                if vec[i]: r.append(n); c.append(3*node+i); v.append(vec[i])
                if other is not None and vec[i]: r.append(n); c.append(3*other+i); v.append(-vec[i])
            k.append(kk); tag.append(tg); n += 1
        for nm, a, b, nv, kind, ar in s.m.contacts:
            for p, q, w in zip(a, b, ar): add(q, nv, KC*w, nm, p)          # gap = (u_post - u_rail).n
        s.nstruct = n
        for pid, f in s.foot.items():
            for nd, w in zip(f['edge'], f['w']): add(nd, s.up, KFLOOR*w, 'floor'+pid)
        for pid, ax, sg in stops:                                             # sg = direction in which the foot is NOT allowed to move
            f = s.foot[pid]; vec = -sg*(s.xw if ax == 0 else s.zw); nn = f['edge'] if ax == 0 else (f['zface'] if (sg > 0) == (s.m.X[f['edge'][0], 2] > 0) else f['zin']); 
            for nd in nn: add(nd, vec, KSTOP/len(nn), 'stop'+pid+'xz'[ax > 0])
        s.B = sp.csr_matrix((v, (r, c)), shape=(n, s.n)); s.kk = np.array(k); s.tag = np.array(tag)
    def setup(s, stops, kdrift):
        """constant sparsity pattern (all contacts present) so that the symbolic factorisation is done once"""
        s.build_contacts(stops); s.dr = np.zeros(s.n); n = s.n
        for f in s.foot.values():
            for i in range(3): np.add.at(s.dr, 3*f['edge']+i, kdrift*f['w'])                                      # very weak springs, only against rigid drift
        B = s.B; nn = np.diff(B.indptr); R, C, V, W = [], [], [], []                                             # triplets of k*B'B, upper part
        for q in np.unique(nn):
            rows = np.where(nn == q)[0]; st = B.indptr[rows][:, None]+np.arange(q); ci, vi = B.indices[st], B.data[st]
            for i in range(q):
                for j in range(q): ok = ci[:, i] <= ci[:, j]; R.append(ci[ok, i]); C.append(ci[ok, j]); V.append(vi[ok, i]*vi[ok, j]*s.kk[rows[ok]]); W.append(rows[ok])
        R, C, V, W = map(np.concatenate, (R, C, V, W)); one = lambda v: np.ones(len(v)); K = s.Ku.tocoo()
        P = sp.csr_matrix((np.r_[one(R), one(K.row), np.ones(n)], (np.r_[R, K.row, np.arange(n)], np.r_[C, K.col, np.arange(n)])), shape=(n, n)); P.sort_indices()
        key = np.repeat(np.arange(n, dtype=np.int64), np.diff(P.indptr))*n+P.indices; pos = lambda r, c: np.searchsorted(key, r.astype(np.int64)*n+c)
        s.base = np.bincount(pos(K.row, K.col), K.data, minlength=len(key)); s.base += np.bincount(pos(np.arange(n), np.arange(n)), s.dr, minlength=len(key)); s.cp, s.cv, s.cw, s.P = pos(R, C), V, W, P
        if getattr(s, 'ps', None) is not None: s.ps.free_memory(everything=True)
        s.ps = sparse_solve.Solver(mtype=2); s.fresh = True
    def lin(s, act, F):
        s.P.data = s.base+np.bincount(s.cp, s.cv*act[s.cw], minlength=len(s.base)); b = np.asfortranarray(F.reshape(s.n, -1)); s.ps.set_phase(12 if s.fresh else 22); s.fresh = False; s.ps._call_pardiso(s.P, b); s.ps.set_phase(33); return s.ps._call_pardiso(s.P, b).reshape(F.shape)
    def solve(s, F, stops=(), kdrift=.05, maxit=40, verbose=False, act0=None):
        s.setup(stops, kdrift); act = np.ones(len(s.kk), bool)
        if act0 is not None: act[:s.nstruct] = act0[:s.nstruct]; act = act0.astype(bool).copy() if len(act0) == len(act) else act
        seen = set()
        for it in range(maxit):
            u = s.lin(act, F); gap = s.B@u; new = gap < 0; nch = int((new != act).sum())
            if verbose: print(f'    contact iteration {it}: {act.sum()} closed, {nch} changed', flush=True)
            if nch == 0: break
            key = new.tobytes()
            if key in seen and it > 12: break
            seen.add(key); act = new
        s.u, s.gap, s.act, s.nit = u, gap, act, it+1; s.p = np.where(act, -s.kk*gap, 0.); s.F = F; s.unconv = nch; return u
    # --- loads -----------------------------------------------------------------------------------
    def patch(s, nodes, area, centre, radius, resultant, moment_free=True, shape_='disc', half=None):
        """distribute a world force on nodes with weights area*(inside pad), corrected so force and moment about the pad centre are exact"""
        X = s.Xw[nodes]; d = X-centre; F = np.array(resultant, float); n = F/np.linalg.norm(F); t = d-np.outer(d@n, n)
        if shape_ == 'disc': w = area*(np.linalg.norm(t, axis=1) <= radius+1e-6)
        else: w = area*np.all(np.abs(t) <= np.array(half)+1e-6, axis=1)
        a = np.array([0, 0, 1.]) if abs(n[2]) < .9 else np.array([1., 0, 0]); a = np.cross(n, a); a /= np.linalg.norm(a); b = np.cross(n, a); A = np.vstack([np.ones(len(w)), t@a, t@b]); W = A*w; l = np.linalg.solve(W@A.T, [1, 0, 0]); q = W.T@l
        f = np.zeros((len(s.m.X), 3)); f[nodes] = q[:, None]*(s.Q.T@F)[None]; return f.ravel()
    def face(s, body, pick):
        """nodes and lumped areas of the outer element faces of a body for which pick(X_frame) is true at all face nodes"""
        m = s.m; c = m.conn[m.elb == m.nb[body]]; ar = np.zeros(len(m.X)); mk = np.zeros(len(m.X), bool); idx = np.unique(c); mk[idx] = pick(m.X[idx])
        for f in m.FACE:
            q = c[:, f]; q = q[mk[q].all(1)]
            if len(q): A = np.linalg.norm(np.cross(m.X[q[:, 2]]-m.X[q[:, 0]], m.X[q[:, 3]]-m.X[q[:, 1]]), axis=1)/2; np.add.at(ar, q[:, :4], (A/36)[:, None]); np.add.at(ar, q[:, 4:], (A*8/36)[:, None])
        i = np.where(ar > 0)[0]; return i, ar[i]
    def seat_load(s, P, x, z, r=100., H=(0., 0.)):
        d = s.m.d; f0, f1 = d['seat_left'][1], d['seat_right'][1]; n, a = s.face('P12', lambda X: abs(X[:, 1]-(f0+(X[:, 0]-15)/cp.SPAN*(f1-f0))) < 1e-6)
        X = s.Xw[n]; yc = np.interp(x, [X[:, 0].min(), X[:, 0].max()], [X[np.argmin(X[:, 0]), 1], X[np.argmax(X[:, 0]), 1]]); c = np.array([x, yc, z]); s.loadpt = c
        # vertical load; pad radius measured in plan
        return s.patch(n, a, c, r, [0, -P, 0])+(s.patch(n, a, c, r, [H[0], 0, 0]) if H[0] else 0)
    def rail_push(s, body, pick, half, F, center_x=None):
        n, a = s.face(body, pick); X = s.Xw[n]; c = (X.min(0)+X.max(0))/2
        if center_x is not None:
            # Interpolate Y along the tilted rail at the specified world X (e.g., true seat centreline X = +7.8 mm on P07)
            c = c.copy(); i0, i1 = int(np.argmin(X[:, 0])), int(np.argmax(X[:, 0]))
            c[0] = center_x; c[1] = float(np.interp(center_x, [X[i0, 0], X[i1, 0]], [X[i0, 1], X[i1, 1]]))
        s.pushpt = c; return s.patch(n, a, c, None, F, shape_='box', half=half)
    def gravity(s, rho=RHO, g=9810.): return (s.nv[:, None]*rho*g*(-s.up)[None]).ravel()
    # --- results ---------------------------------------------------------------------------------
    def fint(s, mask, u=None):
        """internal nodal forces of the selected elements"""
        u = s.u if u is None else u; i = np.where(mask)[0]; ue = u[s.dof[i]]; fe = np.einsum('nij,nj->ni', s.KE[s.inv[i]], ue); return np.bincount(s.dof[i].ravel(), fe.ravel(), minlength=s.n).reshape(-1, 3)
    def joint_forces(s):
        """force and moment that the post applies to the rail end, cut at the shoulder plane, about the section centre; local axes axis / f / third as frame3d"""
        m = s.m; out = {}; ec = m.X[m.conn[:, :8]].mean(1)
        for j in m.J:
            bx = m.M[j['rail']]['box']; ax = 0 if j['dir'] == 'e' else 2; sh = bx[ax][0] if j['side'] < 0 else bx[ax][1]; inside = (ec[:, ax] > sh) if j['side'] < 0 else (ec[:, ax] < sh)
            mask = (m.elb == m.nb[j['rail']]) & inside; f = s.fint(mask); nd = np.unique(m.conn[mask]); nd = nd[abs(m.X[nd, ax]-sh) < 1e-6]; c = np.array([np.mean(b) for b in bx]); c[ax] = sh; F = f[nd].sum(0); M = np.cross(m.X[nd]-c, f[nd]).sum(0)
            R = np.eye(3) if ax == 0 else np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]); F, M = R@F, R@M; suf = ('L' if j['side'] < 0 else 'R') if ax == 0 else ('r' if j['side'] < 0 else 'f')
            out[j['rail']+suf] = dict(F=F, M=M/1000)
        return out
    def section(s, body, pos, tol=1e-6):
        """section forces of a member at the mesh plane next to pos along its axis -> plane, N, V1, V2, T, M1, M2 (N, N.m) in frame axes"""
        m = s.m; ax = {'e': 0, 'f': 1, 'z': 2}[m.M[body]['axis']]; lines = (m.e, m.f, m.z)[ax]; pl = lines[np.argmin(abs(lines-pos))]; ec = m.X[m.conn[:, :8]].mean(1); mask = (m.elb == m.nb[body]) & (ec[:, ax] > pl); f = s.fint(mask); nd = np.unique(m.conn[mask]); nd = nd[abs(m.X[nd, ax]-pl) < 1e-6]
        c = np.array([np.mean(b) for b in m.M[body]['box']]); c[ax] = pl; return pl, f[nd].sum(0), np.cross(m.X[nd]-c, f[nd]).sum(0)/1000
    def stress(s, elems=None):
        """(n,8,6) stresses at the 2x2x2 Gauss points in material axes LL RR TT LR LT RT, and positions (frame)"""
        m = s.m; idx = np.arange(len(m.conn)) if elems is None else np.where(elems)[0]; S = np.zeros((len(idx), 8, 6)); Xp = np.zeros((len(idx), 8, 3)); Xe = m.X[m.conn[idx]]; ue = s.u[s.dof[idx]]
        for g, (xi, _) in enumerate(GP8):
            N = shape(*xi); Xp[:, g] = np.einsum('i,nij->nj', N, Xe)
            for k, (_, CT, _) in s.Dm.items():
                q = np.where(s.mt[idx] == k)[0]
                for a in range(0, len(q), 8000): qq = q[a:a+8000]; B, _ = bmat(Xe[qq], xi); S[qq, g] = np.einsum('kl,nli,ni->nk', CT, B, ue[qq], optimize=True)
        return S, Xp, idx
    def react(s):
        """floor and stop reactions in world axes, tag -> force vector on the chair"""
        out = {}; 
        for t in np.unique(s.tag[s.nstruct:]):
            i = np.where((s.tag == t))[0]; f = (s.B[i].T@s.p[i]).reshape(-1, 3).sum(0); out[str(t)] = s.Q@f
        out['drift'] = -(s.Q@(s.dr*s.u).reshape(-1, 3).sum(0)); return out
    def balance(s):
        """global force and moment balance, and work balance"""
        f = s.F.reshape(-1, 3); r = (s.B[s.nstruct:].T@s.p[s.nstruct:]-s.dr*s.u).reshape(-1, 3); W = s.Q.T; Fa, Fr = f.sum(0), r.sum(0); Ma, Mr = np.cross(s.m.X, f).sum(0), np.cross(s.m.X, r).sum(0)
        Ku = s.Ku@s.u+sp.triu(s.Ku, 1).T@s.u; el = .5*s.u@Ku; con = .5*(s.kk[s.act]*s.gap[s.act]**2).sum()+.5*(s.dr*s.u**2).sum(); ext = .5*s.F@s.u; res = Ku-s.F-s.B.T@s.p+s.dr*s.u
        return dict(applied_N=(s.Q@Fa).tolist(), reaction_N=(s.Q@Fr).tolist(), force_error_rel=float(np.linalg.norm(Fa+Fr)/np.linalg.norm(Fa)), moment_error_Nmm=float(np.linalg.norm(Ma+Mr)), moment_applied_Nmm=float(np.linalg.norm(Ma)),
                    external_work_Nmm=float(ext), elastic_energy_Nmm=float(el), contact_energy_Nmm=float(con), work_error_rel=float(abs(ext-el-con)/ext), max_residual_N=float(np.abs(res).max()))
    def mean_disp(s, nodes, w=None): U = s.u.reshape(-1, 3)[nodes]; w = np.ones(len(nodes)) if w is None else w; return s.Q@((U*w[:, None]).sum(0)/w.sum())
if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 10.; c = Chair(h); t = time.time(); F = c.seat_load(1300, 7.8, 5.)+0; c.solve(F, verbose=True); print('solve %.1fs'%(time.time()-t)); t = time.time(); c.solve(c.seat_load(1300, 7.8, 100.), verbose=True, act0=c.act); print('second case %.1fs'%(time.time()-t)) 
    for k, v in c.react().items(): print(k, v.round(2))
    print(c.balance()); print({k: np.r_[v['F'].round(0), v['M'].round(1)].tolist() for k, v in c.joint_forces().items()}); u = c.u.reshape(-1, 3)@c.Q.T; print('max |u|', np.linalg.norm(u, axis=1).max())
