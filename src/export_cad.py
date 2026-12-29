"""STEP export of the chair (assembly + one file per part) and a re-import check of every file.

Machining coordinates of a part (used by the STEP files, the CNC tables, the DXF files and the drawings)
  posts P01..P04   X = 0 at the long edge of the foot end, along the grain, up. Y = 0 and Z = 0 are the two OUTER faces.
                   The foot end has a 10.0 deg bevel cut parallel to the floor so all four feet sit flat.
  rails P05..P11   lay the rail in front of you, TOP face up, OUTER face away from you (you look at the inner face).
                   X = 0 at the left end face (shoulder), Y = 0 outer face, Z = 0 top face (Z counts downwards).
                   Every rail is a plain 30 x 30 x 340 mm bar with blind twin mortises in both square end faces.
  seat  P12        X = 0 at the lower arris of the left end, Z = 0 is the bottom face, Y = 0 is the MIDDLE of the depth.
                   X runs left to right along the grain, Y runs front to rear, Z up. The depth of the seat depends on the wood
                   moisture, so the slots are given from the middle (0 and +/-115) and stay right for every depth.
                   Two versions: W (wedge, default) and E (even board -> cad/options, cnc/options, sheet C95-14E).
  loose tenons     H01 (seat beech Domino) and H02..H07 (milled ash frame loose twin tenons):
                   centred at (0, 0, 0), X along length, Y along thickness, Z along height/width.
  test pieces TP1..TP8 are slices of real parts with the same datum faces; paired with H02..H07 loose tenons.
All systems are right-handed. Run:  python src/export_cad.py"""
import os, sys, json, math, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import chair_params as cp, chair_cad as cc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PARTS = [f'P{i:02d}' for i in range(1, 13)]
LT = cp.loose_tenon_types()
LOOSE = ['H01'] + list(LT.keys())      # H01 (seat Domino) + H02..H07 (milled ash loose twin tenons)
SEAT_EN = {'wedge': 'Seat, wedge', 'even': 'Seat, even board'}; SEAT_DE = {'wedge': 'Sitzplatte, Keil', 'even': 'Sitzplatte, gleichmäßig dick'}
NAME_EN = {**{k: v['name'] for k, v in cp.members().items()}, 'P12': SEAT_EN[cp.SEAT_FORM], 'H01': 'Loose tenon, seat',
           **{k: v['name_en'] for k, v in LT.items()}}
NAME_DE = {'P01': 'Pfosten hinten links', 'P02': 'Pfosten hinten rechts', 'P03': 'Bein vorne links', 'P04': 'Bein vorne rechts',
           'P05': 'Zarge vorne', 'P06': 'Zarge hinten', 'P07': 'Lehnenquerstück oben', 'P08': 'Seitenzarge links', 'P09': 'Seitenzarge rechts',
           'P10': 'Steg unten links', 'P11': 'Steg unten rechts', 'P12': SEAT_DE[cp.SEAT_FORM], 'H01': 'Loser Zapfen, Sitz',
           **{k: v['name_de'] for k, v in LT.items()}}
ALT = next(f for f in ('even', 'wedge') if f != cp.SEAT_FORM); ALT_FILE = {'even': 'P12_even_board', 'wedge': 'P12_wedge'}[ALT]
SHORT = {(1, 0, 0): 'right', (-1, 0, 0): 'left', (0, 1, 0): 'top', (0, -1, 0): 'bottom', (0, 0, 1): 'front', (0, 0, -1): 'rear'}

# sample joints: slices of the real parts (rails now have end mortises instead of protruding tenons; stubs are 50 mm long,
# machined on a full-length 300+ mm stick before safe crosscutting).
_L = cp.H_LEG
TEST = {'TP1': dict(part='P03', x=(_L-200, _L), plain=(_L-200, cp.STR_C+cp.S/2), qty=3, name='Test leg J01', de='Probe Bein J01', use='leg piece for J01, with the short mortises of J08 as in the chair; leave +30 mm trim allowance at top until mortised'),
        'TP2': dict(part='P05', x=(0., cp.SPAN), plain=(0., 160.), qty=3, name='Test rail J01', de='Probe Zarge J01', use='rail piece for J01, with end mortises for H05 at X=340 (far end X=0 plain)'),
        'TP3': dict(part='P08', x=(0., 50.), plain=(32., 50.), qty=3, name='Test stub J08', de='Probe Stummel J08', use='short stub with end mortises for H07; mill mortises on a 300+ mm stick before crosscutting to 50 mm'),
        'TP4': dict(part='P01', x=(cp.STR_C-100, cp.STR_C+100), qty=3, name='Test post J09', de='Probe Pfosten J09', use='post piece with a pair of type A, like J09'),
        'TP5': dict(part='P11', x=(0., cp.SPAN), plain=(180., cp.SPAN), qty=3, name='Test rail J09', de='Probe Zarge J09', use='rail piece with end mortises of type A for H02 (far end plain)'),
        'TP6': dict(part='P01', x=(_L-cp.S/2-100, _L-cp.S/2+100), qty=3, name='Test post J03', de='Probe Pfosten J03', use='post piece for J03, with the long mortises of J07 as in the chair'),
        'TP7': dict(part='P06', x=(0., cp.SPAN), plain=(180., cp.SPAN), qty=3, name='Test rail J03', de='Probe Zarge J03', use='rail piece for J03, with end mortises for H06 (far end plain)'),
        'TP8': dict(part='P08', x=(cp.SPAN-50., cp.SPAN), plain=(cp.SPAN-50., cp.SPAN-32.), qty=3, name='Test stub J07', de='Probe Stummel J07', use='short stub with end mortises for H04; mill mortises on a 300+ mm stick before crosscutting to 50 mm')}
SAMPLES = {'J09': ('TP4', 'TP5'), 'J01': ('TP1', 'TP3', 'TP2'), 'J03': ('TP6', 'TP8', 'TP7')}      # sample joint -> its bar pieces in the order of gluing
SAMPLE_TENONS = {'J09': [('J13', 'H02')], 'J01': [('J08', 'H07'), ('J01', 'H05')], 'J03': [('J07', 'H04'), ('J03', 'H06')]}


class V(tuple):
    __slots__ = ()
    def __new__(c, *a): return tuple.__new__(c, a if len(a) == 3 else a[0])
    def __neg__(s): return V(-s[0], -s[1], -s[2])
    def __add__(s, o): return V(*(a+b for a, b in zip(s, o)))
    def __mul__(s, k): return V(*(a*k for a in s))
    def cross(s, o): return V(s[1]*o[2]-s[2]*o[1], s[2]*o[0]-s[0]*o[2], s[0]*o[1]-s[1]*o[0])
    def dot(s, o): return sum(a*b for a, b in zip(s, o))


def _first_loose_joint(pid, theta=None):
    return next(j for j in cp.joints(theta) if j['loose_part'] == pid)


@functools.lru_cache(None)
def datum(pid, theta=None, seat=None):
    """dict(o, X, Y, Z in frame coordinates; faceY0, faceZ0, endX0 = plain names; L = member length)"""
    if pid == 'H01':
        d = cp.dominos(theta)[0]; o = V(d['e_face']+d['into_seat']*(cp.DOM_SEAT-cp.DOM_RAIL)/2, d['f'], d['z'])
        return dict(o=o, X=V(1, 0, 0), Y=V(0, 0, 1).cross(V(1, 0, 0)), Z=V(0, 0, 1), L=cp.DOM_L, faceY0='centre', faceZ0='centre', endX0='centre')
    if pid in LT:
        j = _first_loose_joint(pid, theta); b = j['tenons'][0]
        o = V(sum(b[0])/2, sum(b[1])/2, sum(b[2])/2)
        X = V(1, 0, 0) if j['dir'] == 'e' else V(0, 0, 1)
        Z = V(0, 1, 0)
        Y = Z.cross(X)
        return dict(o=o, X=X, Y=Y, Z=Z, L=j['loose_len'], faceY0='centre', faceZ0='centre', endX0='centre')
    if pid == 'P12':
        d = cp.derived(theta, seat); t = math.atan2(d['seat_right'][0]-d['seat_left'][0], cp.SPAN)
        return dict(o=V(cp.S/2, d['seat_left'][0], 0), X=V(math.cos(t), math.sin(t), 0), Y=V(0, 0, -1), Z=V(-math.sin(t), math.cos(t), 0),
                    L=cp.SPAN/math.cos(t), faceY0='middle of the depth', faceZ0='bottom', endX0='left')
    m = cp.members(theta)[pid]; b = m['box']; right = sum(b[0])/2 > cp.S and m['axis'] != 'e'; front = sum(b[2])/2 > 0
    ie, iz = V(-1 if right else 1, 0, 0), V(0, 0, -1 if front else 1); top = V(0, -1, 0)
    if m['axis'] == 'f': X = V(0, 1, 0); Y, Z = (ie, iz) if ie.cross(iz) == X else (iz, ie)
    else: Y = iz if m['axis'] == 'e' else ie; Z = top; X = Y.cross(Z)
    o = V(*(b[i][0] if (X[i]+Y[i]+Z[i]) > 0 else b[i][1] for i in range(3)))
    k = 'efz'.index(m['axis'])
    return dict(o=o, X=X, Y=Y, Z=Z, L=b[k][1]-b[k][0], faceY0=SHORT[tuple(-a for a in Y)], faceZ0=SHORT[tuple(-a for a in Z)], endX0=('foot' if m['axis'] == 'f' else SHORT[tuple(-a for a in X)]))


def loc_local_to_frame(pid, theta=None, seat=None):
    d = datum(pid, theta, seat); return cq.Location(cq.Plane(origin=tuple(d['o']), xDir=tuple(d['X']), normal=tuple(d['Z'])))


def solid(w):
    s = w.val() if isinstance(w, cq.Workplane) else w
    return s if s.ShapeType() == 'Solid' else s.Solids()[0]


def local_shape(pid, theta=None, parts=None, **kw):
    """solid of a part in its machining coordinates"""
    parts = parts or cc.build(theta, **kw)
    if pid == 'H01':
        w = parts['H01_D1']
    elif pid in LT:
        j = _first_loose_joint(pid, theta)
        w = parts[f"{pid}_{j['id']}a"]
    else:
        w = parts[pid]
    return solid(w).moved(loc_local_to_frame(pid, theta, kw.get('seat')).inverse)


def to_local(p, pid, theta=None, seat=None):
    d = datum(pid, theta, seat); v = V(*p)+(-d['o']); return tuple(v.dot(d[a]) for a in 'XYZ')


def dir_local(v, pid, theta=None, seat=None):
    d = datum(pid, theta, seat); return tuple(round(V(*v).dot(d[a]), 9)+0.0 for a in 'XYZ')


def test_piece(k, arris=False):
    """solid of a test piece in its own coordinates"""
    t = TEST[k]; x0, x1 = t['x']; s = local_shape(t['part'], parts=cc.build(None, True, arris))
    if 'plain' in t:
        a, b = t['plain']
        s = cq.Workplane(s).union(cq.Workplane('XY').box(b-a, cp.S, cp.S).translate(((a+b)/2, cp.S/2, cp.S/2)), clean=True).val()
    s = s.intersect(cq.Workplane('XY').box(x1-x0, 60, 60).translate(((x0+x1)/2, 15, 15)).val()).moved(cq.Location((-max(x0, 0), 0, 0))).Solids()[0]
    return cq.Workplane(s).combine(clean=True).val().Solids()[0]


COL = {**{p: cq.Color(.16, .15, .14) for p in PARTS}, 'P12': cq.Color(.24, .22, .2), 'H01': cq.Color(.8, .62, .4),
       **{k: cq.Color(.76, .58, .36) for k in LT}}


def set_schema():
    from OCP.Interface import Interface_Static
    from OCP.STEPControl import STEPControl_Writer
    STEPControl_Writer(); Interface_Static.SetCVal_s('write.step.schema', 'AP214IS'); Interface_Static.SetCVal_s('write.step.unit', 'MM')


def assembly(theta=None):
    parts = cc.build(theta); F = cc.frame_to_cad(theta); a = cq.Assembly(name='CHAIR_9_5_DEG')
    for p in PARTS: a.add(local_shape(p, theta, parts), name=p, loc=F*loc_local_to_frame(p, theta), color=COL[p])
    tn = local_shape('H01', theta, parts)
    for d in cp.dominos(theta):
        s = d['into_seat']; o = (d['e_face']+s*(cp.DOM_SEAT-cp.DOM_RAIL)/2, d['f'], d['z'])
        a.add(tn, name='H01_'+d['id'], loc=F*cq.Location(cq.Plane(origin=o, xDir=(s, 0, 0), normal=(0, 0, 1))), color=COL['H01'])
    lshapes = {pid: local_shape(pid, theta, parts) for pid in LT}
    for j in cp.joints(theta):
        pid = j['loose_part']; X = (1, 0, 0) if j['dir'] == 'e' else (0, 0, 1)
        for ch, b in zip('ab', j['tenons']):
            o = (sum(b[0])/2, sum(b[1])/2, sum(b[2])/2)
            a.add(lshapes[pid], name=f"{pid}_{j['id']}{ch}", loc=F*cq.Location(cq.Plane(origin=o, xDir=X, normal=(0, 1, 0))), color=COL[pid])
    return a


def read_named(path):
    """names, solids, volume and bounds as an outside CAD program would see them (XCAF reader)"""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ShapeTool
    from OCP.TDF import TDF_LabelSequence, TDF_Label
    from OCP.TDataStd import TDataStd_Name
    from OCP.TopLoc import TopLoc_Location
    doc = TDocStd_Document(TCollection_ExtendedString('x')); r = STEPCAFControl_Reader(); r.SetNameMode(True)
    assert r.ReadFile(path) == 1, path
    assert r.Transfer(doc); st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main()); top = TDF_LabelSequence(); st.GetFreeShapes(top); out = []
    def name(l):
        n = TDataStd_Name(); return n.Get().ToExtString() if l.FindAttribute(TDataStd_Name.GetID_s(), n) else ''
    def walk(l, loc, nm):
        ref = TDF_Label()
        if XCAFDoc_ShapeTool.IsReference_s(l):
            loc = loc.Multiplied(XCAFDoc_ShapeTool.GetLocation_s(l)); XCAFDoc_ShapeTool.GetReferredShape_s(l, ref); return walk(ref, loc, name(l))
        if XCAFDoc_ShapeTool.IsAssembly_s(l):
            c = TDF_LabelSequence(); XCAFDoc_ShapeTool.GetComponents_s(l, c)
            for i in range(1, c.Length()+1): walk(c.Value(i), loc, nm)
            return
        s = cq.Shape.cast(XCAFDoc_ShapeTool.GetShape_s(l)); s = cq.Shape.cast(s.wrapped.Moved(loc)); b = s.BoundingBox(1e-5)
        out.append(dict(name=nm or name(l), solids=len(s.Solids()), volume=s.Volume(), valid=s.isValid(), bounds=[b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax], shape=s))
    for i in range(1, top.Length()+1): walk(top.Value(i), TopLoc_Location(), name(top.Value(i)))
    return out


def check(path, want):
    """want: dict name -> cq.Shape (expected, placed). Returns rows, raises on a mismatch."""
    got = {g['name']: g for g in read_named(path)}; assert set(got) == set(want), (path, sorted(got), sorted(want)); rows = []
    for n, s in want.items():
        g = got[n]; b = s.BoundingBox(1e-5); bb = [b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax]; dv = abs(g['volume']-s.Volume())/s.Volume(); db = max(abs(p-q) for p, q in zip(bb, g['bounds']))
        ok = g['solids'] == 1 and g['valid'] and dv < 1e-6 and db < 2e-3
        rows.append(dict(file=os.path.relpath(path, ROOT), name=n, solids=g['solids'], valid=g['valid'], volume_cm3=round(g['volume']/1000, 3), rel_volume_error=float('%.2e' % dv), max_bound_error_mm=round(db, 5), bounds_mm=[round(x, 3)+0. for x in g['bounds']], ok=ok)); assert ok, rows[-1]
    return rows


def clashes(parts):
    """every pair of solids (dict name -> cq.Shape) that shares more than 0.001 mm3"""
    import itertools
    bad = []; B = {k: s.BoundingBox() for k, s in parts.items()}
    for a, b in itertools.combinations(parts, 2):
        A, C = B[a], B[b]
        if all(getattr(A, k+'min') < getattr(C, k+'max')-1e-6 and getattr(C, k+'min') < getattr(A, k+'max')-1e-6 for k in 'xyz'):
            v = parts[a].intersect(parts[b]).Volume()
            if v > 1e-3: bad.append((a, b, round(v, 3)))
    return bad


def sample_in_frame(k):
    """a test piece at the place in the chair that its slice comes from (frame coordinates)"""
    t = TEST[k]; return test_piece(k).moved(cq.Location((max(t['x'][0], 0), 0, 0))).moved(loc_local_to_frame(t['part']))


def sample_check():
    """the pieces + loose tenons of every sample joint put together: no clash, shoulders closed. J09 is a slice of J11 and J13, so its rail & tenons move to the post"""
    parts = cc.build(arris=False); out = {}
    for j, ids in SAMPLES.items():
        P = {k: sample_in_frame(k) for k in ids}
        shift = cq.Vector(-(cp.SPAN+cp.S), -cp.derived()['h'], 0) if j == 'J09' else None
        if shift is not None: P['TP5'] = P['TP5'].translate(shift)
        for jid, hp in SAMPLE_TENONS[j]:
            for ch in 'ab':
                nm = f'{hp}_{jid}{ch}'; s = solid(parts[nm])
                if shift is not None: s = s.translate(shift)
                P[nm] = s
        bad = clashes(P); post = P[ids[0]]; gap = {k: round(post.distance(P[k]), 5) for k in ids[1:]}; out[j] = dict(pieces=list(ids), loose_tenons=[hp for _, hp in SAMPLE_TENONS[j]], clashes_mm3=bad, gap_post_to_piece_mm=gap); assert not bad and max(gap.values()) < 1e-3, out[j]
    return out


def seat_facts(form):
    """numbers of a seat version, measured on its solid: size, thickness square to the bottom face, volume, mass, wood left beside the slots"""
    s = local_shape('P12', seat=form); b = s.BoundingBox(1e-5); d = cp.derived(seat=form); c = datum('P12', seat=form)['X'][0]; e = (d['seat_left'][1]-d['seat_left'][0])*c, (d['seat_right'][1]-d['seat_right'][0])*c
    F = cc.seat_plain(seat=form).val().Faces(); face = {k: next(f for f in F if f.normalAt().y*n > .5) for k, n in (('top', 1), ('bottom', -1))}; wood = min(cc.domino_box(q, 0., cp.DOM_SEAT+1, cp.DOM_W).val().distance(f) for q in cp.dominos() for f in face.values())
    return dict(form=form, length_mm=round(b.xlen, 3), depth_mm=round(b.ylen, 3), height_mm=round(b.zlen, 3), thick_left_mm=round(e[0], 3), thick_right_mm=round(e[1], 3), volume_cm3=round(s.Volume()/1000, 2), mass_g_at_690=round(s.Volume()*690e-6), least_wood_beside_a_slot_mm=round(wood, 2))


def option_seat():
    """STEP file and checks of the other seat version. Only P12 may differ: every other part is compared with the main model."""
    os.makedirs(f'{ROOT}/cad/options', exist_ok=True); s = local_shape('P12', seat=ALT); q = f'{ROOT}/cad/options/{ALT_FILE}.step'; cq.Assembly(s, name=ALT_FILE, color=COL['P12']).export(q); rows = check(q, {ALT_FILE: s})
    a, b = ({k: solid(w) for k, w in cc.build(seat=f).items()} for f in (cp.SEAT_FORM, ALT)); diff = {k: max(abs(a[k].Volume()-b[k].Volume()), (a[k].Center()-b[k].Center()).Length) for k in a}; same = [k for k in a if diff[k] < 1e-9]; assert sorted(set(a)-set(same)) == ['P12'], diff
    bad = clashes(b); assert not bad, bad; touch = {r: round(b['P12'].distance(b[r]), 5) for r in ('P08', 'P09', 'P05', 'P06')}; assert touch['P08'] < 1e-6 and touch['P09'] < 1e-6 and abs(min(touch['P05'], touch['P06'])-cp.SEAT_GAP) < 1e-4, touch
    return rows, dict(version=ALT, file=f'cad/options/{ALT_FILE}.step', clashes_with_all_other_parts_mm3=bad, bodies_compared=len(b), bodies_identical_to_the_main_model=len(same), only_different_part='P12', distance_to_mm=touch, seat=seat_facts(ALT), main_seat=seat_facts(cp.SEAT_FORM))


def main():
    set_schema(); os.makedirs(f'{ROOT}/cad/parts', exist_ok=True); parts = cc.build(); rows = []
    a = assembly(); p = f'{ROOT}/cad/chair_assembly.step'; a.export(p); F = cc.frame_to_cad()
    want = {k: solid(w).moved(F) for k, w in parts.items()}; rows += check(p, want)
    n_asm = len(want)
    for pid in PARTS+LOOSE:
        s = local_shape(pid, parts=parts); q = f'{ROOT}/cad/parts/{pid}.step'; cq.Assembly(s, name=pid, color=COL[pid]).export(q); rows += check(q, {pid: s})
    os.makedirs(f'{ROOT}/cad/test_pieces', exist_ok=True)
    for k in TEST: s = test_piece(k); q = f'{ROOT}/cad/test_pieces/{k}.step'; cq.Assembly(s, name=k, color=COL['P01']).export(q); rows += check(q, {k: s})
    main_bad = clashes({k: solid(w) for k, w in parts.items()}); assert not main_bad, main_bad; sm = sample_check(); ro, opt = option_seat(); rows += ro
    hdr = open(p, encoding='latin1').read(3000); sch = hdr[hdr.index('FILE_SCHEMA'):].split(';')[0]
    tot = [min(r['bounds_mm'][i] for r in rows[:n_asm]) if i % 2 == 0 else max(r['bounds_mm'][i] for r in rows[:n_asm]) for i in range(6)]
    json.dump(dict(schema=sch, theta_deg=cp.THETA, flat_feet=cp.FLAT_FEET, loose_tenons=True, assembly_bounds_mm=tot,
                   datum={p: {k: (list(v) if isinstance(v, V) else v) for k, v in datum(p).items()} for p in PARTS+LOOSE},
                   clashes_main_model_mm3=main_bad, sample_joints=sm, seat_option=opt, checks=rows),
              open(f'{ROOT}/cad/step_verification.json', 'w'), indent=1)
    print(sch); print('assembly bounds (CAD axes, Z up):', tot); print(f'{len(rows)} bodies re-imported from {len(PARTS)+len(LOOSE)+2+len(TEST)} STEP files: all names, single solids, volumes and bounds agree')
    print('no clash between any two parts, also with the other seat version; sample joints', ', '.join(sm), 'go together without a clash'); print('seat option:', opt['seat'], '| main:', opt['main_seat'])


if __name__ == '__main__':
    main()
    for p in PARTS+LOOSE: d = datum(p); print(p, 'o', [round(x, 3) for x in d['o']], 'X', tuple(d['X']), 'Y=0', d['faceY0'], 'Z=0', d['faceZ0'], 'X=0', d['endX0'], 'L', round(d['L'], 3))
