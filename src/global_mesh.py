"""Structured 20-node brick mesh of the WHOLE chair, built from chair_params (same boxes, tenons and seat wedge as the CAD).
Everything is meshed in FRAME coordinates (e, f, z), where all frame members are axis aligned; only the seat wedge is mapped.

Joinery idealisation
 * version 2: every joint has TWO thin tenons. Each one is solid rail wood (grain along the rail) in its own mortise void cut out of the post,
   with the rib of post wood between them. Rectangular ends instead of rounded ones.
 * glue on the four long faces of each tenon = shared nodes. Tenon tip = free (glue pocket). Tenon length = mortise depth (24/10 instead of 23/9 mm).
 * rail shoulder / post face = separate nodes, one-way contact without friction and WITHOUT glue (glue on end grain is not counted).
 * seat: six loose tenons are stubs that belong to the seat. Centre pair glued into the side rails (shared nodes). The outer four can slide
   front to back and pull out; they only bear on the top and bottom of their slots (one-way contact).
 * seat end faces against the side rails: one-way contact, no glue. 1 mm gap to front and rear rail: no contact.
 * arrises (R1) are ignored."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp

COR = np.array([[0,0,0],[2,0,0],[2,2,0],[0,2,0],[0,0,2],[2,0,2],[2,2,2],[0,2,2]])
MID = np.array([[1,0,0],[2,1,0],[1,2,0],[0,1,0],[1,0,2],[2,1,2],[1,2,2],[0,1,2],[0,0,1],[2,0,1],[2,2,1],[0,2,1]])
OFFS = np.vstack([COR, MID])            # C3D20 node order (Abaqus / CalculiX)

def refine(req, h, hmax, fine):
    """req = mandatory lines, h = target size inside the 'fine' zones, hmax = largest size elsewhere (graded)."""
    req = sorted(set(round(float(v), 6) for v in req)); out = [req[0]]
    for a, b in zip(req[:-1], req[1:]):
        infine = any(a >= x0-1e-6 and b <= x1+1e-6 for x0, x1 in fine); L = b-a
        if infine: n = max(1, int(np.ceil(L/h-1e-9))); pts = np.linspace(a, b, n+1)[1:]
        else:                          # symmetric geometric grading from h at both ends to hmax
            s = [0.0]; step = h
            while s[-1] < L/2-1e-9: s.append(s[-1]+step); step = min(step*1.6, hmax)
            half = np.array(s)*(L/2/s[-1]); pts = np.r_[a+half[1:], b-half[::-1][1:]]
        out += list(pts)
    return np.array(out)

class Mesh:
    def __init__(s, h=10.0, hmax=25.0, theta=None, glued_shoulders=False, all_seat_glued=False):
        s.h, s.theta = h, theta; d = cp.derived(theta); s.d = d; M = cp.members(theta); J = cp.joints(theta); s.M, s.J = M, J; H = d['h']; S = cp.S; P = d['pitch']
        # tenon boxes, length extended to the mortise depth: joint -> list of two boxes
        T = {j['id']: [[tuple(r) for r in b] for b in j['mortises']] for j in J}
        # mandatory lines ----------------------------------------------------------------
        e = {-S/2, S/2, P-S/2, P+S/2}; f = set(); z = {-200, -170, 170, 200}
        for m in M.values(): f |= set(m['box'][1])
        for bs in T.values():
            for b in bs: e |= set(b[0]); f |= set(b[1]); z |= set(b[2])
        eD = {'P08': 1.0, 'P09': P-S/2+15.0}                                        # loose tenon depth lines in the side rails (14 and 15 mm)
        e |= set(eD.values()); dom = cp.dominos(theta); topL, topR = d['seat_left'][1], d['seat_right'][1]
        for top in (topL, topR): f |= {top-cp.DOM_DOWN-cp.DOM_T/2, top-cp.DOM_DOWN+cp.DOM_T/2}
        for zc in cp.DOM_Z: z |= {zc-cp.DOM_W/2, zc+cp.DOM_W/2}
        zonef = [(m['box'][1][0]-1e-3, m['box'][1][1]+1e-3) for q, m in M.items() if m['axis'] != 'f']
        s.e = refine(e, h, hmax, [(-S/2, S/2), (P-S/2, P+S/2)]); s.f = refine(f, h, hmax, zonef); s.z = refine(z, h, min(hmax, 20), [(-200, -170), (170, 200)]+[(zc-11, zc+11) for zc in cp.DOM_Z])
        ix = lambda arr, v: int(np.argmin(np.abs(arr-v))); s.ix = ix
        rng = lambda arr, r: (ix(arr, r[0]), ix(arr, r[1])); s.rng = rng
        # cells ---------------------------------------------------------------------------
        body = {}                                                                    # body -> set of cells as int arrays
        def cells(box):
            r = [rng(a, b) for a, b in zip((s.e, s.f, s.z), box)]; g = np.meshgrid(*[np.arange(*q) for q in r], indexing='ij'); return np.stack([q.ravel() for q in g], 1)
        key = lambda c: c[:, 0]*10**8+c[:, 1]*10**4+c[:, 2]
        for pid, m in M.items():
            c = cells(m['box'])
            for j in J:
                for bx in T[j['id']]:
                    if j['post'] == pid: c = c[~np.isin(key(c), key(cells(bx)))]
                    if j['rail'] == pid: c = np.vstack([c, cells(bx)])
            body[pid] = c
        # seat wedge uses the f-lines of the LEFT rail; mapped geometry
        jl = np.arange(ix(s.f, topL-S), ix(s.f, topL)+1); jr = np.arange(ix(s.f, topR-S), ix(s.f, topR)+1); assert len(jl) == len(jr); s.jl, s.jr = jl, jr
        body['P12'] = cells(((S/2, P-S/2), (topL-S, topL), (-170, 170)))
        stub = {}
        for k, dm in enumerate(dom):
            zr = (dm['z']-cp.DOM_W/2, dm['z']+cp.DOM_W/2); er = (eD['P08'], S/2) if dm['rail'] == 'P08' else (P-S/2, eD['P09']); fr = (dm['f']-cp.DOM_T/2, dm['f']+cp.DOM_T/2); bx = (er, fr, zr); c = cells(bx); stub[dm['id']] = (bx, dm)
            r = body[dm['rail']]; body[dm['rail']] = r[~np.isin(key(r), key(c))]; body[dm['id']] = c
        s.bodies = list(body)
        # nodes ---------------------------------------------------------------------------
        half = lambda a: np.sort(np.r_[a, (a[1:]+a[:-1])/2]); s.E2, s.F2, s.Z2 = half(s.e), half(s.f), half(s.z)
        K = lambda b, ijk: ((b*4096+ijk[..., 0])*4096+ijk[..., 1])*4096+ijk[..., 2]
        s.K = K; allk = []; el_b = []
        for n, (pid, c) in enumerate(body.items()): allk.append(K(n, 2*c[:, None, :]+OFFS[None])); el_b.append(np.full(len(c), n))
        keys = np.vstack(allk); s.elb = np.concatenate(el_b); uk, inv = np.unique(keys, return_inverse=True); conn = inv.reshape(keys.shape)
        bod = uk >> 36; I = np.stack([(uk >> 24) & 4095, (uk >> 12) & 4095, uk & 4095], 1).astype(int)
        X = np.stack([s.E2[I[:, 0]], s.F2[I[:, 1]], s.Z2[I[:, 2]]], 1)
        nb = {p: i for i, p in enumerate(s.bodies)}; s.nb = nb; look = lambda b, i, j, k: s._find(uk, K(b, np.array([i, j, k])))
        # map flat-cut floor-parallel foot bevel on the lowest brick layer of P01..P04 (f0 -> f0 + (e - e_left)*tan(theta))
        if cp.FLAT_FEET:
            tan_t = np.tan(np.radians(d['theta_deg']))
            for pid in ('P01', 'P02', 'P03', 'P04'):
                e0 = M[pid]['box'][0][0]; f0 = M[pid]['box'][1][0]
                f_top = float(next(v for v in s.f if v >= f0 + 20.0))
                qm = (bod == nb[pid]) & (X[:, 1] <= f_top + 1e-6)
                alpha = np.clip((f_top - X[qm, 1]) / (f_top - f0), 0.0, 1.0)
                X[qm, 1] += alpha * (X[qm, 0] - e0) * tan_t
        # map seat
        q = bod == nb['P12']; fl = X[q, 1]; t = (X[q, 0]-S/2)/cp.SPAN; f0, f1 = d['seat_left'][0], d['seat_right'][0]
        r2 = np.interp(fl, s.F2[2*jl[0]:2*jl[-1]+1], s.F2[2*jr[0]:2*jr[-1]+1]); below = fl < s.f[jl[1]]-1e-9; a = (s.f[jl[1]]-fl)/(s.f[jl[1]]-s.f[jl[0]]); r2 = np.where(below, s.f[jr[1]]-a*(s.f[jr[1]]-f1), r2)
        X[q, 1] = fl*(1-t)+r2*t
        zq = X[q, 2]; g = cp.SEAT_GAP; zl = np.array([s.z[ix(s.z, -170)+1], s.z[ix(s.z, 170)-1]])
        zq = np.where(zq < zl[0], zl[0]-(zl[0]-zq)*(zl[0]+170-g)/(zl[0]+170), np.where(zq > zl[1], zl[1]+(zq-zl[1])*(170-g-zl[1])/(170-zl[1]), zq)); X[q, 2] = zq
        # merge (glue) and contact pairs ----------------------------------------------------
        par = np.arange(len(uk))
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        def union(a, b):
            for x, y in zip(a, b):
                x, y = find(x), find(y)
                if x != y: par[max(x, y)] = min(x, y)
        def grid(r): g_ = np.meshgrid(*[np.arange(2*a, 2*b+1) for a, b in r], indexing='ij'); return np.stack([q_.ravel() for q_ in g_], 1)
        def both(b1, n1, b2, n2):
            p, q_ = np.searchsorted(uk, K(b1, n1)), np.searchsorted(uk, K(b2, n2)); p = np.minimum(p, len(uk)-1); q_ = np.minimum(q_, len(uk)-1); ok = (uk[p] == K(b1, n1)) & (uk[q_] == K(b2, n2)); return p[ok], q_[ok]
        cont = []; s.cname = []
        for j in J:
            ax = 0 if j['dir'] == 'e' else 2; o = [1, 2] if ax == 0 else [0, 1]
            for bx in T[j['id']]:
                r = [rng(a, b) for a, b in zip((s.e, s.f, s.z), bx)]; g_ = grid(r); on = np.zeros(len(g_), bool)
                for a in o: on |= (g_[:, a] == 2*r[a][0]) | (g_[:, a] == 2*r[a][1])
                union(*both(nb[j['rail']], g_[on], nb[j['post']], g_[on]))
            fb = [list(rng(a, b)) for a, b in zip((s.e, s.f, s.z), M[j['rail']]['box'])]; side = fb[ax][0] if j['side'] < 0 else fb[ax][1]; fb[ax] = [side, side]
            p, q_ = both(nb[j['rail']], grid(fb), nb[j['post']], grid(fb)); nv = np.zeros(3); nv[ax] = j['side']   # normal from rail to post
            if glued_shoulders: union(p, q_)
            else: cont.append((j['id'], p, q_, nv, 'shoulder'))
        rl, rr = 2*jl[0], 2*jr[0]; nj = 2*(len(jl)-1)
        zr = (ix(s.z, -170)*2+1, ix(s.z, 170)*2-1); gg = np.stack([q_.ravel() for q_ in np.meshgrid(np.arange(nj+1), np.arange(zr[0], zr[1]+1), indexing='ij')], 1)
        iL, iR = 2*ix(s.e, S/2), 2*ix(s.e, P-S/2); sl = np.c_[np.full(len(gg), iL), gg[:, 0]+rl, gg[:, 1]]; sr = np.c_[np.full(len(gg), iR), gg[:, 0]+rl, gg[:, 1]]; rrn = np.c_[np.full(len(gg), iR), gg[:, 0]+rr, gg[:, 1]]; up = gg[:, 0] >= 2
        for did, (bx, dm) in stub.items():                                            # stubs: bond to seat face, glue or bearing in the rail
            r = [rng(a, b) for a, b in zip((s.e, s.f, s.z), bx)]; g_ = grid(r); left = dm['rail'] == 'P08'; face = g_[:, 0] == (iL if left else iR); gs = g_[face].copy()
            if not left: gs[:, 1] += rl-rr
            union(*both(nb['P12'], gs, nb[did], g_[face]))
            if dm['glued'] or all_seat_glued:
                on = (g_[:, 1] == 2*r[1][0]) | (g_[:, 1] == 2*r[1][1]) | (g_[:, 2] == 2*r[2][0]) | (g_[:, 2] == 2*r[2][1]); union(*both(nb[did], g_[on], nb[dm['rail']], g_[on]))
            else:
                for jj, sg in ((2*r[1][0], -1.), (2*r[1][1], 1.)):
                    on = (g_[:, 1] == jj) & (~face); p, q_ = both(nb[did], g_[on], nb[dm['rail']], g_[on]); cont.append((did+('b' if sg < 0 else 't'), p, q_, np.array([0, sg, 0.]), 'slot'))
        p, q_ = both(nb['P12'], sl[up], nb['P08'], sl[up]); cont.append(('seatL', p, q_, np.array([-1., 0, 0]), 'seat')); p, q_ = both(nb['P12'], sr[up], nb['P09'], rrn[up]); cont.append(('seatR', p, q_, np.array([1., 0, 0]), 'seat'))
        root = np.array([find(i) for i in range(len(uk))]); ur, new = np.unique(root, return_inverse=True); s.X = X[ur]; s.conn = new[conn]
        s.nodebody = [set() for _ in ur]
        C = []; 
        for nm, p, q_, nv, kind in cont:
            a, b = new[p], new[q_]; k = a != b; a, b = a[k], b[k]
            if not len(a): continue
            _, u1 = np.unique(a*10**7+b, return_index=True); C.append((nm, a[u1], b[u1], nv, kind))
        s.contacts = C; s._materials(); s._areas()
    @staticmethod
    def _find(uk, k): p = np.searchsorted(uk, k); return p
    def _materials(s):
        """rows of R = material axes L, R, T in frame coordinates"""
        ax = {'e': np.array([[1,0,0],[0,1,0],[0,0,1.]]), 'f': np.array([[0,1,0],[1,0,0],[0,0,1.]]), 'z': np.array([[0,0,1],[0,1,0],[1,0,0.]])}
        a = np.arctan2((s.d['seat_right'][0]+s.d['seat_right'][1]-s.d['seat_left'][0]-s.d['seat_left'][1])/2, cp.SPAN)       # seat grain runs left to right along the board
        L, up, z = np.array([np.cos(a), np.sin(a), 0]), np.array([-np.sin(a), np.cos(a), 0]), np.array([0, 0, 1.])
        seat = np.array([L, up, z]) if getattr(cp, 'SEAT_CUT', 'flat') == 'flat' else np.array([L, z, up])                    # flat sawn: T = depth, R = thickness
        s.R = {b: ax[s.M[b]['axis']] if b in s.M else seat if b == 'P12' else ax['e'] for b in s.bodies}
    def _areas(s):
        """lumped nodal area on every contact face (HRZ weights of an 8-node face: corners 1/36.. use 4*(1/36)+4*(8/36))"""
        F = np.array([[0,3,2,1,11,10,9,8],[4,5,6,7,12,13,14,15],[0,1,5,4,8,17,12,16],[1,2,6,5,9,18,13,17],[2,3,7,6,10,19,14,18],[3,0,4,7,11,16,15,19]]); s.FACE = F
        out = []
        for nm, a, b, nv, kind in s.contacts:
            ar = np.zeros(len(s.X)); mark = np.zeros(len(s.X), bool); mark[a] = True
            for f in F:
                c = s.conn[:, f]; ok = mark[c].all(1)
                if ok.any():
                    c = c[ok]; A = np.linalg.norm(np.cross(s.X[c[:, 2]]-s.X[c[:, 0]], s.X[c[:, 3]]-s.X[c[:, 1]]), axis=1)/2
                    np.add.at(ar, c[:, :4], (A/36)[:, None]); np.add.at(ar, c[:, 4:], (A*8/36)[:, None])
            w = ar[a]; m = w[w > 0].min() if (w > 0).any() else 1.; out.append((nm, a, b, nv, kind, np.where(w > 0, w, m)))
        s.contacts = out
    def volume(s):
        g = np.array([-1, 1])/np.sqrt(3); v = np.zeros(len(s.conn))
        for a in g:
            for b in g:
                for c in g: v += np.abs(np.linalg.det(np.einsum('ia,nib->nab', dshape(a, b, c), s.X[s.conn])))
        return {b: v[s.elb == i].sum() for b, i in s.nb.items()}
def shape(x, y, z):
    s = (OFFS-1.); N = np.zeros(20)
    for i, (a, b, c) in enumerate(s):
        if i < 8: N[i] = (1+a*x)*(1+b*y)*(1+c*z)*(a*x+b*y+c*z-2)/8
        else: N[i] = (1-x*x if a == 0 else 1+a*x)*(1-y*y if b == 0 else 1+b*y)*(1-z*z if c == 0 else 1+c*z)/4
    return N
def dshape(x, y, z):
    s = (OFFS-1.); D = np.zeros((20, 3))
    for i, (a, b, c) in enumerate(s):
        if i < 8:
            p, q, r = 1+a*x, 1+b*y, 1+c*z; t = a*x+b*y+c*z-2; D[i] = [a*q*r*(t+p)/8, b*p*r*(t+q)/8, c*p*q*(t+r)/8]
        else:
            u = [(1-v*v if k == 0 else 1+k*v) for k, v in zip((a, b, c), (x, y, z))]; du = [(-2*v if k == 0 else k) for k, v in zip((a, b, c), (x, y, z))]
            D[i] = [du[0]*u[1]*u[2]/4, u[0]*du[1]*u[2]/4, u[0]*u[1]*du[2]/4]
    return D
if __name__ == '__main__':
    import chair_cad as cc, time
    plain = cc.build(joinery=False, arris=False)
    for h, hx in ((30., 60.), (10., 25.), (6., 25.)):
        t = time.time(); m = Mesh(h, hmax=hx); v = m.volume(); print(f'h={h}: {len(m.conn)} bricks, {len(m.X)} nodes, {3*len(m.X)} dof, {sum(len(c[1]) for c in m.contacts)} contact pairs, {time.time()-t:.1f}s')
    J = cc.build(arris=False); 
    m = Mesh(10.); v = m.volume()
    for p in cp.members(): print(p, 'mesh %.1f cm3, CAD with joinery %.1f cm3'%(v[p]/1000, J[p].val().Volume()/1000))
    print('P12', round(v['P12']/1000, 1), J['P12'].val().Volume()/1000, 'CAD plain', plain['P12'].val().Volume()/1000)
