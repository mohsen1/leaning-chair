"""Parametric B-rep model (CadQuery / OpenCascade) built from chair_params."""
import cadquery as cq, math, functools, os
import chair_params as cp
R0 = 1e-3


def rbox(b, r_axis=None, r=0.0):
    (x0, x1), (y0, y1), (z0, z1) = b
    w = cq.Workplane('XY').box(x1-x0, y1-y0, z1-z0).translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    if r: w = w.edges({'e': '|X', 'f': '|Y', 'z': '|Z'}[r_axis]).fillet(r)
    return w


def slot(b, d, r):  # tenon / mortise with rounded top & bottom, axis d
    return rbox(b, d, r-R0)


def tenon_solids(j, fit=True):
    """the two tenons of a joint, each running 1 mm into the rail for a clean union"""
    out = []; k = 0 if j['dir'] == 'e' else 2; i = 2-k
    for box in j['tenons']:
        b = [list(r) for r in box]
        if fit: b[i][0] += cp.FIT_T/2; b[i][1] -= cp.FIT_T/2; b[1][0] += cp.FIT_H/2; b[1][1] -= cp.FIT_H/2
        r = (b[i][1]-b[i][0])/2
        if j['side'] < 0: b[k][1] += 1
        else: b[k][0] -= 1
        tip = ('<' if j['side'] < 0 else '>')+('X' if j['dir'] == 'e' else 'Z')
        out.append(slot(b, j['dir'], r).faces(tip).chamfer(0.8))
    return out


def mortise_solids(j):
    out = []; k = 0 if j['dir'] == 'e' else 2
    for box in j['mortises']:
        b = [list(r) for r in box]
        if j['side'] < 0: b[k][1] += 1
        else: b[k][0] -= 1
        out.append(slot(b, j['dir'], j['T']/2))
    return out


def domino_box(d, l_rail, l_seat, w, t=None):
    t = t or cp.DOM_T; e = d['e_face']; s = d['into_seat']; a, b = sorted((e-s*l_rail, e+s*l_seat))
    return rbox(((a, b), (d['f']-t/2, d['f']+t/2), (d['z']-w/2, d['z']+w/2)), 'e', t/2-R0)


def seat_plain(theta=None, gap=None, seat=None):
    d = cp.derived(theta, seat); g = cp.SEAT_GAP if gap is None else gap; e0, e1 = cp.S/2, cp.S/2+cp.SPAN; D = cp.SPAN/2-g
    return cq.Workplane('XY').workplane(offset=-D).polyline([(e0, d['seat_left'][0]), (e1, d['seat_right'][0]), (e1, d['seat_right'][1]), (e0, d['seat_left'][1])]).close().extrude(2*D)


def sharp_zones(pid, theta=None):
    """boxes in which the arris rounding of a member is undone, because another part meets it there in a flush butt joint.
    Posts: the band where a rail or stretcher touches.  Side rails: the inner top arris along the seat."""
    M = cp.members(theta); r = cp.ARRIS*1.05; Z = []
    for j in cp.joints(theta):
        if j['post'] != pid: continue
        b = M[j['rail']]['box']; p = M[pid]['box']; k = 0 if j['dir'] == 'e' else 2; face = b[k][0] if j['side'] < 0 else b[k][1]
        z = [list(q) for q in p]; z[1] = list(b[1]); z[k] = [face-r, face] if j['side'] < 0 else [face, face+r]; Z.append(z)
    if pid in ('P08', 'P09'):
        b = M[pid]['box']; e = b[0][1] if pid == 'P08' else b[0][0]; D = cp.SPAN/2-cp.SEAT_GAP
        Z.append([[e-r, e] if pid == 'P08' else [e, e+r], [b[1][1]-r, b[1][1]], [-D, D]])
    return Z


@functools.lru_cache(None)
def build(theta=None, joinery=True, arris=True, seat=None):
    """dict id -> cq.Workplane in FRAME coordinates; seat = 'wedge' | 'even' (default chair_params.SEAT_FORM)"""
    M = cp.members(theta); J = cp.joints(theta); out = {}
    for pid, m in M.items():
        w = rbox(m['box'])
        if arris and cp.ARRIS:
            w = w.edges({'e': '|X', 'f': '|Y', 'z': '|Z'}[m['axis']]).fillet(cp.ARRIS)
            if m['axis'] == 'f': w = w.faces('<Y or >Y').edges().fillet(cp.ARRIS*.999)      # foot and top end of every post and leg
            for z in sharp_zones(pid, theta): w = w.union(rbox(z), clean=True)              # joint lines stay sharp and closed
        if joinery:
            for j in J:
                if j['rail'] == pid:
                    for s in tenon_solids(j): w = w.union(s)
                if j['post'] == pid:
                    for s in mortise_solids(j): w = w.cut(s)
            for d in cp.dominos(theta):
                if d['rail'] == pid: w = w.cut(domino_box(d, cp.DOM_RAIL+1, 1, cp.DOM_W+(0 if d['glued'] else cp.DOM_SLOT_EXTRA)))
        out[pid] = w
    s = seat_plain(theta, None if joinery else 0.0, seat)
    if arris and joinery: s = s.faces('>Z or <Z').edges('>Y or <Y').fillet(.8)              # front and rear edges only; the ends butt against the side rails
    if joinery:
        for d in cp.dominos(theta): s = s.cut(domino_box(d, 1, cp.DOM_SEAT+1, cp.DOM_W))
    out['P12'] = s
    if joinery:
        for d in cp.dominos(theta): out['H01_'+d['id']] = domino_box(d, cp.DOM_RAIL, cp.DOM_SEAT, cp.DOM_W-.2, cp.DOM_T-.05)
    return out


def frame_to_cad(theta=None):
    d = cp.derived(theta); A, E = d['A'], d['E']; c = lambda v: (v[0], -v[2], v[1])     # frame z -> CAD -Y
    return cq.Location(cq.Plane(origin=c(A), xDir=c(E), normal=c((0, 0, 1))))


def in_cad(w, theta=None): return w.val().moved(frame_to_cad(theta)) if w.solids().size() == 1 else w.vals()[0].moved(frame_to_cad(theta))


if __name__ == '__main__':
    import trimesh, numpy as np, time, itertools; t = time.time()
    plain = build(joinery=False, arris=False); g = trimesh.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../reference/original/95_chair.glb'), process=False)
    G = {}
    for n in g.graph.nodes_geometry:
        T, k = g.graph[n]; m = g.geometry[k].copy(); m.apply_transform(T); m.apply_scale(1000); m.merge_vertices(merge_tex=True, merge_norm=True); G[n] = m
    for pid, w in plain.items():
        s = in_cad(w); v = np.array([p.toTuple() for p in s.Vertices()])[:, [0, 2, 1]]*[1, 1, -1]; vol = s.Volume()/1000
        best = min(G.items(), key=lambda kv: np.linalg.norm(kv[1].centroid-v.mean(0))); gv = best[1].vertices
        dd = max(np.min(np.linalg.norm(gv-p, axis=1)) for p in v); print(pid, best[0][:24], 'max vertex deviation %.3f mm' % dd, 'vol %.1f / %.1f cm3' % (vol, best[1].volume/1000))
    J = build(); bad = []
    for a, b in itertools.combinations(J, 2):
        A, B = J[a].val().BoundingBox(), J[b].val().BoundingBox()
        if A.xmin < B.xmax-1e-6 and B.xmin < A.xmax-1e-6 and A.ymin < B.ymax-1e-6 and B.ymin < A.ymax-1e-6 and A.zmin < B.zmax-1e-6 and B.zmin < A.zmax-1e-6:
            v = J[a].val().intersect(J[b].val()).Volume()
            if v > 1e-3: bad.append((a, b, round(v, 3)))
    print('INTERFERENCES (mm3):', bad or 'none')
    vols = {k: round(w.val().Volume()/1000, 1) for k, w in J.items()}; print('with joinery', vols, 'not a single solid:', {k: w.solids().size() for k, w in J.items() if w.solids().size() != 1} or 'none', 'invalid:', [k for k, w in J.items() if not w.val().isValid()] or 'none', round(time.time()-t, 1), 's')
