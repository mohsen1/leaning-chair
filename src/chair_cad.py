"""Parametric B-rep model (CadQuery / OpenCascade) built from chair_params.
Version 3: flat-cut floor-parallel feet (10 deg bevel) + milled ash loose twin tenons (H02..H07) in all 14 frame joints."""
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


def loose_tenon_solids(j, fit=True):
    """the two loose ash tenons of a joint (a = nearer outer face, b = inner), chamfered 0.8 x 45 deg at BOTH tips"""
    out = []; k = 0 if j['dir'] == 'e' else 2; i = 2-k
    for box in j['tenons']:
        b = [list(r) for r in box]
        if fit: b[i][0] += cp.FIT_T/2; b[i][1] -= cp.FIT_T/2; b[1][0] += cp.FIT_H/2; b[1][1] -= cp.FIT_H/2
        r = (b[i][1]-b[i][0])/2
        ax = 'X' if j['dir'] == 'e' else 'Z'
        out.append(slot(b, j['dir'], r).faces(f'<{ax} or >{ax}').chamfer(0.8))
    return out


# Backward-compatible alias used by manual_film.py sample()
def tenon_solids(j, fit=True):
    return loose_tenon_solids(j, fit=fit)


def mortise_solids(j):
    """post mortise voids (extended 1 mm out of the post face for clean boolean cut)"""
    out = []; k = 0 if j['dir'] == 'e' else 2
    for box in j['mortises']:
        b = [list(r) for r in box]
        if j['side'] < 0: b[k][1] += 1
        else: b[k][0] -= 1
        out.append(slot(b, j['dir'], j['T']/2))
    return out


def rail_mortise_solids(j):
    """rail-end mortise voids (extended 1 mm out of the rail shoulder for clean boolean cut)"""
    out = []; k = 0 if j['dir'] == 'e' else 2
    for box in j['rail_mortises']:
        b = [list(r) for r in box]
        if j['side'] < 0: b[k][0] -= 1
        else: b[k][1] += 1
        out.append(slot(b, j['dir'], j['T']/2))
    return out


def domino_box(d, l_rail, l_seat, w, t=None):
    t = t or cp.DOM_T; e = d['e_face']; s = d['into_seat']; a, b = sorted((e-s*l_rail, e+s*l_seat))
    return rbox(((a, b), (d['f']-t/2, d['f']+t/2), (d['z']-w/2, d['z']+w/2)), 'e', t/2-R0)


def foot_cut_solid(m, theta=None):
    """half-space solid removing the wedge below Y_world = 0 on a post/leg foot end"""
    t = math.radians(cp.THETA if theta is None else theta)
    (e0, _), (f0, _), (z0, z1) = m['box']
    pl = cq.Plane(origin=(e0, f0, (z0+z1)/2), xDir=(0, 0, 1), normal=(math.sin(t), -math.cos(t), 0))
    return cq.Workplane(pl).rect(100, 100).extrude(40)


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
        if cp.FLAT_FEET and m['axis'] == 'f':
            w = w.cut(foot_cut_solid(m, theta))
        if arris and cp.ARRIS:
            w = w.edges({'e': '|X', 'f': '|Y', 'z': '|Z'}[m['axis']]).fillet(cp.ARRIS)
            if m['axis'] == 'f':
                # Top end and flat-cut foot end both get R1 break (foot end is the face with smallest Y)
                w = w.faces('<Y or >Y').edges().fillet(cp.ARRIS*.999)
            for z in sharp_zones(pid, theta): w = w.union(rbox(z), clean=True)              # joint lines stay sharp and closed
        if joinery:
            for j in J:
                if j['rail'] == pid:
                    for s in rail_mortise_solids(j): w = w.cut(s)
                if j['post'] == pid:
                    for s in mortise_solids(j): w = w.cut(s)
            for d in cp.dominos(theta):
                if d['rail'] == pid:
                    sl_w = cp.DOM_W + (0 if d['glued'] else cp.DOM_SLOT_EXTRA)
                    sl_t = cp.DOM_T + (0 if d['glued'] else cp.DOM_SLIDE_T_CLEAR)
                    w = w.cut(domino_box(d, cp.DOM_RAIL+1, 1, sl_w, sl_t))
        out[pid] = w
    s = seat_plain(theta, None if joinery else 0.0, seat)
    if arris and joinery: s = s.faces('>Z or <Z').edges('>Y or <Y').fillet(.8)              # front and rear edges only; the ends butt against the side rails
    if joinery:
        for d in cp.dominos(theta): s = s.cut(domino_box(d, 1, cp.DOM_SEAT+1, cp.DOM_W))
    out['P12'] = s
    if joinery:
        for d in cp.dominos(theta): out['H01_'+d['id']] = domino_box(d, cp.DOM_RAIL, cp.DOM_SEAT, cp.DOM_W-.2, cp.DOM_T-.05)
        for j in J:
            for ch, sol in zip('ab', loose_tenon_solids(j)):
                out[f"{j['loose_part']}_{j['id']}{ch}"] = sol
    return out


def frame_to_cad(theta=None):
    d = cp.derived(theta); A, E = d['A'], d['E']; c = lambda v: (v[0], -v[2], v[1])     # frame z -> CAD -Y
    return cq.Location(cq.Plane(origin=c(A), xDir=c(E), normal=c((0, 0, 1))))


def in_cad(w, theta=None): return w.val().moved(frame_to_cad(theta)) if w.solids().size() == 1 else w.vals()[0].moved(frame_to_cad(theta))


if __name__ == '__main__':
    import numpy as np, time, itertools; t = time.time()
    J = build(); bad = []
    for a, b in itertools.combinations(J, 2):
        A, B = J[a].val().BoundingBox(), J[b].val().BoundingBox()
        if A.xmin < B.xmax-1e-6 and B.xmin < A.xmax-1e-6 and A.ymin < B.ymax-1e-6 and B.ymin < A.ymax-1e-6 and A.zmin < B.zmax-1e-6 and B.zmin < A.zmax-1e-6:
            v = J[a].val().intersect(J[b].val()).Volume()
            if v > 1e-3: bad.append((a, b, round(v, 3)))
    print('INTERFERENCES (mm3):', bad or 'none')
    # Verify all four flat feet lie flush on Z_cad = Y_world = 0
    for pid in ('P01', 'P02', 'P03', 'P04'):
        s = in_cad(J[pid])
        bb = s.BoundingBox(1e-5)
        print(f'  {pid}: world Y_min={bb.zmin:.4f} mm, Y_max={bb.zmax:.2f} mm, vol={s.Volume()/1000:.2f} cm3, valid={s.isValid()}')
    print('total parts:', len(J), 'not a single solid:', {k: w.solids().size() for k, w in J.items() if w.solids().size() != 1} or 'none',
          'invalid:', [k for k, w in J.items() if not w.val().isValid()] or 'none', round(time.time()-t, 1), 's')
