"""CNC tables: every machined feature of every part in its machining coordinates (see export_cad.datum).
Joinery version 3: every frame joint uses LOOSE TWIN TENONS (milled ash H02..H07) bonded with slow-set structural toughened epoxy.
Each post mortise (M1a, M1b) and rail-end mortise (R1a, R1b) has its own row; "a" always lies nearer to the outer face of the chair.
Posts P01..P04 also include the 10.0 deg flat-cut floor-parallel foot bevel (C1).
Writes cnc/cnc_features.csv, cnc/<part>.csv, cnc/test_pieces.csv, cnc/joints.csv, cnc/cnc_tables.xlsx, cnc/tolerance_chain.csv, cnc/mating_check.csv,
and cnc/options/P12_even_board.csv for the other seat version.
verify() rebuilds each part from the CSV text alone (no access to the parameters) and compares it with the CAD part.
mating() puts every loose twin tenon into both its post mortise and its rail-end mortise and measures the clearance.
Run:  python src/cnc_tables.py"""
import os, sys, csv, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import chair_params as cp, chair_cad as cc, export_cad as ex
ROOT = ex.ROOT; F3 = lambda x: round(float(x), 3)+0.0
COLS = ['part', 'op', 'feature', 'pair', 'joint', 'type', 'joint_type', 'face', 'X', 'Y', 'Z', 'dir_X', 'dir_Y', 'dir_Z', 'long_axis', 'long', 'width', 'depth', 'corner_R', 'tip_chamfer',
        'centre_distance', 'between', 'wall_outer', 'wall_inner', 'cutter', 'depth_step', 'tol_position', 'tol_pair', 'tol_long', 'tol_width', 'tol_depth', 'mates_with', 'note']

# ---- tolerance scheme (single place; drawings and documents import it; realistic for solid ash + gap-filling structural epoxy) ----
TOL = dict(section='±0.10', section_match='all 11 members within 0.10', post_len='±0.20', shoulder='±0.10', shoulder_match='all 7 rails within 0.10', square='0.05 over 30 (0.1°)',
           m_pos='±0.10', m_face='±0.08', pair='±0.08', m_w='+0.06/-0.02', m_l='+0.15/0', m_d='+0.50/0',
           t_t='+0.04/-0.04', t_w='0/-0.15', t_l='0/-0.50', t_off='±0.08',
           slot_w='+0.10/0', slot_slide_w='+0.15/0', seat_len='0/-0.20', seat_dep='±0.20', seat_thk='±0.15', seat_ang='±0.10°',
           foot_ang='±0.15°', foot='0.30', step='±0.20')
CLEN = 28.     # smallest cutting length of the mortise cutters: 27 mm rail mortise depth plus depth tolerance
CUT = dict(T2='6 mm upcut spiral (helical ramp + contour) or 8 mm Domino D8 cutter',
           T3='thickness planer / CNC profile with full-radius round-over bit on long edges (no 45° flat chamfers)',
           T4='sliding table saw', T5='R1 round-over or sanding block, by hand after glue-up', T6='planer / thicknesser, taper sled')


def mortise_cutter(w):
    """undersize solid-carbide upcut spiral with helical ramp + contour finish pass (avoids 100% full-width slotting)"""
    d = 4 if w >= 5.5 else 3
    return f'{d:g} mm carbide upcut spiral (helical ramp + contour pass for {w:g} mm mortise), reach ≥ {CLEN:g}'


def depth_step(depth, w):
    """starting value for deep mortising in hardwood with an undersize spiral cutter"""
    d = 4. if w >= 5.5 else 3.
    n = math.ceil(depth/(d*0.75)-1e-9); return f'{n} helical passes of {depth/n:.1f}, contour finish wall, blow chips clear'


SLOT_RULE = 'Every frame joint uses milled ash loose twin tenons (H02 to H07) in blind twin mortises on BOTH the post face and the square rail end. No inter-tenon end-grain slotting is needed. Round the long edges of every loose tenon to the full half-thickness radius (do not substitute 45° chamfers).'


# ---- seat P12: two versions, sizes of the bare wood ----
SEAT_NAME = {'wedge': 'version W, the wedge', 'even': 'version E, the even board'}; SEAT_SHEET = {f: 'C95-14' if f == cp.SEAT_FORM else 'C95-14'+dict(even='E', wedge='W')[f] for f in SEAT_NAME}
SEAT_BOX = 'Two versions. Choose one before anyone cuts it.'
def photo():
    "thickness of the front edge of the seat in FRAMA's product photo and at the same place in the 3D file"
    q = json.load(open(f'{ROOT}/analysis/seat_edge_photo.json'))['frama_1']; return q['photo_mm'][0], q['file_mm']
def seat_source():
    a, b = photo(); return f"FRAMA's 3D file shows the wedge. FRAMA's product photo shows an even board: the front edge measures {a:.1f} mm in the photo, against {b:.1f} mm at the same place in the 3D file."
SEAT_LEN = 'Cut the seat 0 to 0.20 shorter (bare wood; seat ends are NOT pre-painted) than the measured length of P05 and P06.'
def seat_depths():
    "rows (wood, [(moisture, gap after painting, painted depth, bare wood)]) from bom.py, the same table as on sheet C95-14"
    import bom
    return [(w, [(m, *bom.seat_row(m, w)) for m in bom.MCS]) for w, _ in bom.WOODS]
def seat_depth_line(): return '; '.join(f"{w}: "+', '.join(f'{m} % {c:.1f}' for m, _, _, c in q) for w, q in seat_depths())
FACE = lambda pid, v: _face(pid, v)
def _face(pid, v):
    d = ex.datum(pid); a = 'YZ'[0 if abs(v[1]) > .5 else 1]; base = d['faceY0' if a == 'Y' else 'faceZ0']; opp = dict(left='right', right='left', front='rear', rear='front', top='bottom', bottom='top')
    out = v['XYZ'.index(a)] > 0
    return (opp[base] if out else base)+' face'


def mortise_name(j): return f"M{[q['id'] for q in cp.joints() if q['post'] == j['post']].index(j['id'])+1}"
def rail_mortise_name(j): return 'R1' if ex.dir_local((j['side'], 0, 0) if j['dir'] == 'e' else (0, 0, j['side']), j['rail'])[0] < 0 else 'R2'
# Backward-compatible alias
tenon_name = rail_mortise_name


def pairs(rows, kind=('MORTISE',)):
    """groups the rows of a pair: [(row a, row b), ...]; a lies nearer to the outer face"""
    out = {}
    for r in rows:
        if r['type'] in kind: out.setdefault(r['pair'], []).append(r)
    return [tuple(sorted(v, key=lambda r: r['feature'])) for v in out.values()]


def across(r):
    if abs(float(r['dir_X'])) > .5: return 'Y'
    return 'Y' if abs(float(r['dir_Z'])) > .5 else 'Z'


def features(pid):
    """list of dicts (all numbers nominal; loose tenons H01..H07 already reduced by the fit clearance)"""
    R = []; add = lambda **k: R.append({**{c: '' for c in COLS}, **dict(part=pid), **k})
    dt = ex.datum(pid); J = cp.joints(); M = cp.members()
    if pid == 'H01':
        add(op=10, feature='BLANK', type='LOOSE_TENON', X=0, Y=0, Z=0, dir_X=1, dir_Y=0, dir_Z=0, long_axis='Z',
            long=F3(cp.DOM_W-.2), width=F3(cp.DOM_T-.05), depth=F3(cp.DOM_L), corner_R=F3((cp.DOM_T-.05)/2), tip_chamfer=0,
            note='beech, bought part (Domino 8 x 40), 6 pieces; DF 500 users trim length to 38.5 mm for 15+25 mm preset depths and sand outer 4 dry halves by 0.3 mm if using standard 8 mm cutter')
        return R
    if pid in ex.LT:
        lt = ex.LT[pid]
        add(op=10, feature='BLANK', type='LOOSE_TENON', X=0, Y=0, Z=0, dir_X=1, dir_Y=0, dir_Z=0, long_axis='Z',
            long=F3(lt['H']), width=F3(lt['T']), depth=F3(lt['L']), corner_R=F3(lt['T']/2), tip_chamfer=0.8,
            cutter=CUT['T3'], tol_long=TOL['t_w'], tol_width=TOL['t_t'], tol_depth=TOL['t_l'],
            mates_with=' '.join(lt['joints']),
            note=f"straight-grained kiln-dried ash, grain along X ({lt['L']:g} mm), {lt['qty']} pcs for chair; full-radius long edges R{lt['T']/2:.2f} (no 45° flat chamfers), 0.8 x 45° tip chamfer both ends; {lt['L_post']:g} mm in post + {lt['L_rail']:g} mm in rail")
        return R
    if pid == 'P12': return seat(R, add)
    S = cp.S; m = M[pid]; L = dt['L']; post = m['axis'] == 'f'
    add(op=10, feature='BLANK', type='BLANK', face='all', X=0, Y=0, Z=0, long_axis='X', long=F3(L), width=S, depth=S, cutter=CUT['T4'],
        tol_long=TOL['post_len'] if post else TOL['shoulder'], tol_width=TOL['section'], tol_depth=TOL['section'],
        note=('finished length from foot datum X=0 to top; leave +30 mm extra at top on P01, P03, P04 until open-end mortises are cut, then trim to length' if post else 'finished length between square end faces (340.0 mm); loose tenons H02..H07 sit inside end mortises'))
    if post and cp.FLAT_FEET:
        t = math.radians(cp.THETA); (e0, _), (f0, _), (z0, z1) = m['box']
        p_loc = ex.to_local((e0, f0, (z0+z1)/2), pid); n_loc = ex.dir_local((math.sin(t), -math.cos(t), 0), pid)
        add(op=15, feature='C1', type='PLANE_CUT', face='foot end', X=F3(p_loc[0]), Y=F3(p_loc[1]), Z=F3(p_loc[2]),
            dir_X=round(n_loc[0], 9)+0., dir_Y=round(n_loc[1], 9)+0., dir_Z=round(n_loc[2], 9)+0.,
            cutter=CUT['T4'], tol_position='±0.10', tol_width=TOL['foot_ang'],
            note=f"flat floor-parallel foot bevel: {cp.THETA:.1f}° from square (removes {cp.derived()['foot_bevel']:.2f} mm wedge on lean-side face; long edge stays at X=0); dir = outward normal")
    for j in J:
        if j['post'] != pid: continue
        nm = mortise_name(j); k = 0 if j['dir'] == 'e' else 2; v = [0, 0, 0]; v[k] = j['side']; u = ex.dir_local(v, pid); note = ['cut both mortises of the pair in one set-up using undersize spiral contour pass']; ax = 'Y' if abs(u[2]) > .5 else 'Z'; P = []
        for b in j['mortises']:
            ctr = [sum(q)/2 for q in b]; ctr[k] = b[k][1] if j['side'] < 0 else b[k][0]; P.append(ex.to_local(ctr, pid))
        c = [q['XYZ'.index(ax)] for q in P]; w = j['T']
        if j['open_end']: note.append(f"open leg end: {S-j['LO']-j['TH']:.0f} mm of wood stays above the mortise; cut while the leg is still +30 mm too long, then trim to length")
        if j['off']: note.append(f"pair sits {j['off']:g} mm off centre, towards the outer face")
        if j['cls'] == 'short': note.append(f"ends where the long pair {mortise_name(next(q for q in J if q['post'] == pid and q['id'] != j['id'] and q['cls'] == 'full' and abs(q['mortises'][0][1][0]-j['mortises'][0][1][0]) < 1))} runs past: cut that pair first")
        for t, p in zip('ab', P):
            add(op=20 if j['cls'] == 'full' else 25, feature=nm+t, pair=nm, joint=j['id'], type='MORTISE', joint_type=j['type'], face=_face(pid, tuple(-q for q in u)),
                X=F3(p[0]), Y=F3(p[1]), Z=F3(p[2]), dir_X=u[0], dir_Y=u[1], dir_Z=u[2], long_axis='X', long=j['TH'], width=w, depth=j['mdepth'],
                corner_R=w/2, centre_distance=F3(abs(c[1]-c[0])), between=F3(abs(c[1]-c[0])-w), wall_outer=F3(min(c)-w/2), wall_inner=F3(S-max(c)-w/2),
                cutter=mortise_cutter(w), depth_step=depth_step(j['mdepth'], w),
                tol_position=f"X {TOL['m_pos']}, {ax} {TOL['m_face']}", tol_pair=TOL['pair'], tol_long=TOL['m_l'], tol_width=TOL['m_w'], tol_depth=TOL['m_d'],
                mates_with=f"{j['loose_part']} / {j['rail']} {rail_mortise_name(j)}{t}", note='; '.join(note))
    for j in J:
        if j['rail'] != pid: continue
        nm = rail_mortise_name(j); k = 0 if j['dir'] == 'e' else 2
        # Rail mortise enters INTO the rail from the shoulder face (opposite of j['side'])
        v = [0, 0, 0]; v[k] = -j['side']; u = ex.dir_local(v, pid); P = []; w = j['T']
        for b in j['rail_mortises']:
            ctr = [sum(q)/2 for q in b]; ctr[k] = b[k][0] if j['side'] < 0 else b[k][1]; P.append(ex.to_local(ctr, pid))
        c = [q[1] for q in P]; rib = abs(c[1]-c[0])-w
        nt = '; '.join(filter(None, [f"end mortise pair for loose tenons {j['loose_part']} ({j['lr']:g} mm embedment + {j['rmdepth']-j['lr']:g} mm epoxy pocket)",
                                     f"pair sits {j['off']:g} mm off centre, towards the outer face" if j['off'] else '',
                                     'cut both end mortises in one set-up (vertical fixture or horizontal aggregate head)']))
        for t, p in zip('ab', P):
            add(op=30, feature=nm+t, pair=nm, joint=j['id'], type='MORTISE', joint_type=j['type'],
                face='left end (X=0)' if u[0] > 0 else f'right end (X={L:g})',
                X=F3(p[0]), Y=F3(p[1]), Z=F3(p[2]), dir_X=u[0], dir_Y=u[1], dir_Z=u[2], long_axis='Z', long=j['TH'], width=w, depth=j['rmdepth'],
                corner_R=w/2, centre_distance=F3(abs(c[1]-c[0])), between=F3(rib), wall_outer=F3(min(c)-w/2), wall_inner=F3(S-max(c)-w/2),
                cutter=mortise_cutter(w), depth_step=depth_step(j['rmdepth'], w),
                tol_position=f"Y {TOL['m_face']}, Z {TOL['m_pos']}", tol_pair=TOL['pair'], tol_long=TOL['m_l'], tol_width=TOL['m_w'], tol_depth=TOL['m_d'],
                mates_with=f"{j['loose_part']} / {j['post']} {mortise_name(j)}{t}", note=nt)
    R.sort(key=lambda r: (r['op'], r['feature']))
    for d in cp.dominos():
        if d['rail'] == pid:
            v = (-d['into_seat'], 0, 0); p = ex.to_local((d['e_face'], d['f'], d['z']), pid); u = ex.dir_local(v, pid)
            sl_w = cp.DOM_W + (0 if d['glued'] else cp.DOM_SLOT_EXTRA)
            sl_t = cp.DOM_T + (0 if d['glued'] else cp.DOM_SLIDE_T_CLEAR)
            add(op=40, feature='S'+d['id'][1:], joint=d['id'], type='SLOT', face=_face(pid, tuple(-q for q in u)),
                X=F3(p[0]), Y=F3(p[1]), Z=F3(p[2]), dir_X=u[0], dir_Y=u[1], dir_Z=u[2], long_axis='X', long=sl_w, width=F3(sl_t), depth=cp.DOM_RAIL+1,
                corner_R=F3(sl_t/2), cutter=CUT['T2'], depth_step=depth_step(cp.DOM_RAIL+1, sl_t),
                tol_position='X ±0.20, Z ±0.10', tol_long='+0.20/0', tol_width=TOL['slot_w'] if d['glued'] else TOL['slot_slide_w'], tol_depth=TOL['m_d'],
                mates_with='H01 / P12',
                note='tight slot, glued (16 mm CNC or 15 mm DF 500 with 38.5 mm trimmed Domino)' if d['glued'] else f"long sliding slot ({sl_w:g} x {sl_t:.2f} mm), stays DRY: clears movement up to {cp.MC_MAX:g} % MC and humid beech Domino swell")
    if cp.ARRIS:
        e = 'foot end (beveled) and upper end' if post else ''
        add(op=90, feature='E1', type='ARRIS', face='4 long arrises', X=0, long_axis='X', long=F3(L), corner_R=cp.ARRIS, cutter=CUT['T5'],
            note=('the two inner arrises (seat side) BEFORE pre-painting and gluing, nobody can reach them later; the outer ones by hand before finishing; stop at the shoulders' if pid in ('P05', 'P06') else 'by hand after glue-up, before finishing (ignore STEP edge break on CNC); stop at every joint line'+(', see the rows ARRIS_SHARP' if cc.sharp_zones(pid) else '')))
        if post: add(op=90, feature='E2', type='ARRIS_END', face=e, X=0, corner_R=cp.ARRIS, cutter=CUT['T5'], note='8 edges, both ends (including flat-cut foot perimeter); the edges of a joint line at the upper end stay sharp')
        for i, z in enumerate(cc.sharp_zones(pid), 1):
            a, b = ex.to_local([q[0] for q in z], pid), ex.to_local([q[1] for q in z], pid); lo = [min(p, q) for p, q in zip(a, b)]; hi = [max(p, q) for p, q in zip(a, b)]
            ax = next(n for n in (2, 1) if hi[n]-lo[n] < 2); out = -1. if lo[ax] < .01 else 1.; u = [0., 0., 0.]; u[ax] = out; c = [(p+q)/2 for p, q in zip(lo, hi)]; c[ax] = lo[ax] if out < 0 else hi[ax]; o = 3-ax
            who = next((j['rail'] for j in J if j['post'] == pid and _face(pid, tuple(u)) == _face(pid, tuple(-q for q in ex.dir_local((j['side'], 0, 0) if j['dir'] == 'e' else (0, 0, j['side']), pid))) and abs(ex.to_local([sum(q)/2 for q in M[j['rail']]['box']], pid)[0]-c[0]) < .01), 'P12')
            add(op=91, feature=f'K{i}', type='ARRIS_SHARP', face=_face(pid, tuple(u)), X=F3(c[0]), Y=F3(c[1]), Z=F3(c[2]), dir_X=u[0], dir_Y=u[1], dir_Z=u[2], long_axis='X', long=F3(hi[0]-lo[0]), width=F3(hi[o]-lo[o]), depth=F3(hi[ax]-lo[ax]), mates_with=who, note=f'joint line with {who}: do not round the arrises here')
    return R


def seat(R, add, form=None):
    form = form or cp.SEAT_FORM; d = cp.derived(seat=form); D = cp.SPAN-2*cp.SEAT_GAP; W = lambda e, f, z: ex.to_local((e, f, z), 'P12', seat=form); e0, e1 = cp.S/2, cp.S/2+cp.SPAN; zf = cp.SPAN/2-cp.SEAT_GAP
    tl, tr, br = W(e0, d['seat_left'][1], zf), W(e1, d['seat_right'][1], zf), W(e1, d['seat_right'][0], zf); g = seat_angles(form); t = math.radians(g['blade_tilt'])
    add(op=10, feature='BLANK', type='BLANK', face='all', X=0, Y=F3(-D/2), Z=0, long_axis='X', long=F3(tr[0]), width=D, depth=F3(tr[2]), cutter=CUT['T6'] if form == 'wedge' else CUT['T6'].split(',')[0], tol_long='+2/0 before the end cuts', tol_width=TOL['seat_dep'], tol_depth=TOL['seat_thk'],
        note=f"SEAT {SEAT_NAME[form].upper()}, sheet {SEAT_SHEET[form]}. {SEAT_BOX} Smallest box round the finished seat; 2 or 3 flat-sawn boards, grain along X. {D:g} = PAINTED depth (sized for {cp.MC_MAX:g} % MC / ~75 % RH). Cut the BARE wood by its moisture on the day of cutting, mm: {seat_depth_line()}. Leave both seat ends completely BARE before glue-up. Y = 0 is the middle of the depth: cut front and rear equally")
    n = lambda p, q: (-(q[2]-p[2])/math.hypot(q[0]-p[0], q[2]-p[2]), (q[0]-p[0])/math.hypot(q[0]-p[0], q[2]-p[2]))
    def plane(name, face, p, nx, nz, note, cutter, op): add(op=op, feature=name, type='PLANE_CUT', face=face, X=F3(p[0]), Y=0, Z=F3(p[2]), dir_X=round(nx, 9)+0., dir_Y=0, dir_Z=round(nz, 9)+0., cutter=cutter, tol_position='±0.10', tol_width=TOL['seat_ang'], note=note)
    if form == 'wedge': a = n(tl, tr); plane('C1', 'top face', tl, a[0], a[1], f"taper: top rises {g['taper']:.3f}° from left to right; {tl[2]:.2f} thick at the left arris, {tr[2]:.2f} at the right; dir = outward normal, wood outside is removed", CUT['T6'], 20)
    plane('C2', 'left end', (0, 0, 0), -math.cos(t), math.sin(t), f"saw blade tilted {g['blade_tilt']:.2f}° from square, bottom face on the table using a sliding crosscut sled (never trap offcut between tilted blade and rip fence); ends are parallel", CUT['T4'], 30)
    plane('C3', 'right end', br, math.cos(t), -math.sin(t), f'same blade tilt, second cut on crosscut sled; {cp.SPAN:g} mm nominal, measured square between the two end faces. {SEAT_LEN}', CUT['T4'], 30)
    R[-1]['tol_position'] = f"length {TOL['seat_len']} against the real rails"
    for q in cp.dominos():
        p = W(q['e_face'], q['f'], q['z']); u = ex.dir_local((q['into_seat'], 0, 0), 'P12', seat=form)
        add(op=40, feature='S'+q['id'][1:], joint=q['id'], type='SLOT', face='left end' if q['into_seat'] > 0 else 'right end', X=F3(p[0]), Y=F3(p[1]), Z=F3(p[2]), dir_X=u[0], dir_Y=u[1], dir_Z=u[2], long_axis='Y', long=cp.DOM_W, width=cp.DOM_T, depth=cp.DOM_SEAT+1, corner_R=cp.DOM_T/2,
            cutter=CUT['T2'], depth_step=depth_step(cp.DOM_SEAT+1, cp.DOM_T), tol_position='Y ±0.20, height ±0.10', tol_long='+0.20/0', tol_width=TOL['slot_w'], tol_depth=TOL['m_d'], mates_with='H01 / '+q['rail'],
            note=f"Y is measured from the MIDDLE of the seat depth, never from an edge; cut SQUARE to the end face (DF 500 users clamp seat upright against a 90° block on obtuse left end and set depth 25 mm with 38.5 mm trimmed Domino); centre {cp.DOM_DOWN:g} below top arris on end face; tenon glued here")
    add(op=90, feature='E1', type='ARRIS', face='4 arrises along X (front and rear, top and bottom)', X=0, long_axis='X', long=F3(tr[0]), corner_R=cp.ARRIS*.8, cutter=CUT['T5'], note='leave the arrises at the two ends sharp: they meet the side rails')
    return R


def seat_option():
    """rows of the other seat version, same columns, part name P12"""
    R = []; seat(R, lambda **k: R.append({**{c: '' for c in COLS}, **dict(part='P12'), **k}), ex.ALT); return R


def seat_angles(form=None):
    """measured on the solid: angles between the faces of the seat, not typed in"""
    s = ex.local_shape('P12', seat=form or cp.SEAT_FORM); N = {}
    for f in s.Faces():
        if f.geomType() == 'PLANE' and f.Area() > 3000: n = f.normalAt(); N['top' if n.z > .9 else 'bottom' if n.z < -.9 else 'left' if n.x < -.9 else 'right' if n.x > .9 else 'front' if n.y < 0 else 'rear'] = n
    A = lambda a, b: 180-math.degrees(math.acos(max(-1, min(1, N[a].dot(N[b])))))
    return dict(bottom_left=A('bottom', 'left'), bottom_right=A('bottom', 'right'), top_left=A('top', 'left'), top_right=A('top', 'right'), taper=180-math.degrees(math.acos(max(-1., N['top'].dot(N['bottom']))))+0., ends_parallel=180-math.degrees(math.acos(max(-1., N['left'].dot(N['right'])))), blade_tilt=90-A('bottom', 'left'), front_bottom=A('front', 'bottom'))


# ---------- independent rebuild: uses the CSV text only ----------
def rebuild(rows):
    import cadquery as cq
    f = lambda r, k: float(r[k]) if r[k] != '' else 0.; body = None
    def prism(r, extra_out):
        d = cq.Vector(f(r, 'dir_X'), f(r, 'dir_Y'), f(r, 'dir_Z')); xd = dict(X=(1, 0, 0), Y=(0, 1, 0), Z=(0, 0, 1))[r['long_axis']]
        p = cq.Vector(f(r, 'X'), f(r, 'Y'), f(r, 'Z'))-d.multiply(extra_out)
        w = cq.Workplane(cq.Plane(origin=p.toTuple(), xDir=xd, normal=d.toTuple())).slot2D(f(r, 'long'), f(r, 'width')).extrude(f(r, 'depth')+extra_out)
        if f(r, 'tip_chamfer'): w = w.faces(cq.selectors.DirectionMinMaxSelector(d)).chamfer(f(r, 'tip_chamfer'))
        return w
    for r in sorted(rows, key=lambda r: ({'BLANK': 0, 'LOOSE_TENON': 0, 'PLANE_CUT': 1, 'ARRIS': 2, 'ARRIS_END': 3, 'ARRIS_SHARP': 4}.get(r['type'], 5))):
        t = r['type']
        if t == 'BLANK': body = cq.Workplane('XY').box(f(r, 'long'), f(r, 'width'), f(r, 'depth'), centered=False).translate((f(r, 'X'), f(r, 'Y'), f(r, 'Z')))
        elif t == 'LOOSE_TENON':
            d = f(r, 'depth'); w = cq.Workplane(cq.Plane(origin=(-d/2, 0, 0), xDir=(0, 0, 1), normal=(1, 0, 0))).slot2D(f(r, 'long'), f(r, 'width')).extrude(d)
            if f(r, 'tip_chamfer'): w = w.faces('<X or >X').chamfer(f(r, 'tip_chamfer'))
            body = w
        elif t == 'PLANE_CUT':
            n = cq.Vector(f(r, 'dir_X'), f(r, 'dir_Y'), f(r, 'dir_Z'))
            xd = (0, 0, 1) if abs(n.y) > 0.9 else (0, 1, 0)
            body = body.cut(cq.Workplane(cq.Plane(origin=(f(r, 'X'), f(r, 'Y'), f(r, 'Z')), xDir=xd, normal=n.toTuple())).rect(2000, 2000).extrude(100))
        elif t == 'ARRIS':
            w = body.faces('<Y or >Y').edges('not(|Z)').edges('not(<X or >X)') if 'front and rear' in r['face'] else body.edges('|X'); body = w.fillet(f(r, 'corner_R'))
        elif t == 'ARRIS_END': body = body.faces('<X or >X').edges().fillet(f(r, 'corner_R')*.999)
        elif t == 'ARRIS_SHARP':
            n = cq.Vector(f(r, 'dir_X'), f(r, 'dir_Y'), f(r, 'dir_Z')); body = body.union(cq.Workplane(cq.Plane(origin=(f(r, 'X'), f(r, 'Y'), f(r, 'Z')), xDir=(1, 0, 0), normal=n.toTuple())).rect(f(r, 'long'), f(r, 'width')).extrude(-f(r, 'depth')))
        elif t in ('MORTISE', 'SLOT'): body = body.cut(prism(r, 1))
        else: raise ValueError(t)
    return ex.solid(body)


def misplaced(a, b, va, vb):
    for tol in (None, 1e-3, 2e-3, 5e-3):
        v = a.intersect(b, tol=tol).Volume(); sd = va+vb-2*v
        if -1e-3*vb < sd < 1.9*max(va, vb): return abs(sd)
    return points(a, b)*vb


def points(a, b, n=4000):
    import cadquery as cq
    q = b.BoundingBox(); g = np.random.default_rng(0); P = g.uniform((q.xmin, q.ymin, q.zmin), (q.xmax, q.ymax, q.zmax), (n, 3)); return float(np.mean([a.isInside(cq.Vector(*p), 1e-3) != b.isInside(cq.Vector(*p), 1e-3) for p in P]))


def verify():
    rows = list(csv.DictReader(open(f'{ROOT}/cnc/cnc_features.csv', encoding='utf-8'))); out = []; parts = cc.build(); rows += list(csv.DictReader(open(f'{ROOT}/cnc/test_pieces.csv', encoding='utf-8')))
    opt = list(csv.DictReader(open(f'{ROOT}/cnc/options/{ex.ALT_FILE}.csv', encoding='utf-8')))
    for pid in ex.PARTS+ex.LOOSE+list(ex.TEST)+[ex.ALT_FILE]:
        a = rebuild([r for r in rows if r['part'] == pid] if pid != ex.ALT_FILE else opt)
        b = ex.local_shape('P12', seat=ex.ALT) if pid == ex.ALT_FILE else ex.local_shape(pid, parts=parts) if pid not in ex.TEST else ex.test_piece(pid)
        va, vb = a.Volume(), b.Volume(); sd = misplaced(a, b, va, vb); bb = lambda s: (lambda q: np.array([q.xmin, q.xmax, q.ymin, q.ymax, q.zmin, q.zmax]))(s.BoundingBox(1e-5))
        r = dict(part=pid, volume_from_table_cm3=round(va/1000, 4), volume_CAD_cm3=round(vb/1000, 4), volume_difference_percent=round(100*(va-vb)/vb, 5), wrong_place_volume_percent=round(100*abs(sd)/vb, 5), largest_bound_difference_mm=round(float(abs(bb(a)-bb(b)).max()), 4), centre_of_mass_shift_mm=round((a.Center()-b.Center()).Length, 5))
        r['result'] = 'pass' if abs(r['volume_difference_percent']) < .1 and r['wrong_place_volume_percent'] < .1 and r['largest_bound_difference_mm'] < .02 and r['centre_of_mass_shift_mm'] < .02 else 'FAIL'; out.append(r); print(r)
    w = csv.DictWriter(open(f'{ROOT}/cnc/verification.csv', 'w', newline=''), out[0].keys()); w.writeheader(); w.writerows(out); assert all(r['result'] == 'pass' for r in out); return out


def tolerance_chain(n=200000, seed=1):
    """Monte Carlo over the epoxy + loose-twin-tenon tolerance scheme (uniform inside each limit). Calculation, not a measurement."""
    g = np.random.default_rng(seed); U = lambda a, b=None: g.uniform(-a if b is None else a, a if b is None else b, n); q = lambda v: (float(np.percentile(abs(v), 50)), float(np.percentile(abs(v), 95)), float(abs(v).max())); out = []
    rec = lambda name, v, lim, how: out.append(dict(check=name, median_mm=round(q(v)[0], 3), p95_mm=round(q(v)[1], 3), worst_in_200000_mm=round(q(v)[2], 3), limit_mm=lim, share_inside_limit_percent=round(100*float((abs(v) <= lim).mean()), 1), how=how))
    ft = [U(.10)+U(.05) for _ in range(4)]; rec('Rocking of the fourth foot, frames glued in the jigs', ft[0]-ft[1]-ft[2]+ft[3], .30, 'each flat foot sits in its jig pocket: stop ±0.10, foot bevel seating ±0.05')
    def foot():
        return U(.10)+U(.10)+U(.20, .35)*np.sign(U(1))
    nj = [foot()/2+foot()/2 for _ in range(4)]; rec('Same, joints pushed together without jigs', nj[0]-nj[1]-nj[2]+nj[3], .30, 'position errors ±0.10 on post and rail mortises, plus 0.60 mm loose-tenon height play taken up at random')
    st = U(.10)+U(.10)+U(.05); rec('Left to right foot step', st, .20, f"nominal {cp.derived()['h']:.2f} mm along the legs; two jig shoulders ±0.10, seating ±0.05")
    rec('Gap at one shoulder', abs(U(.05)+U(.03))+abs(U(.05)-U(.05))*cp.S/(cp.H_LEG-cp.S/2-cp.STR_C), .10, 'rail end out of square by up to 0.05 over 30, post face out of flat by up to 0.03, rail length spread 0.10')
    L = [U(.05) for _ in range(3)]; rec('Rail length mismatch inside one glue-up', np.maximum.reduce(L)-np.minimum.reduce(L), .10, 'three rails cut against the same stop')
    c1, c2 = (cp.FIT_T+U(-.02, .06)-U(-.04, .04) for _ in range(2))
    out.append(dict(check='Clearance of each loose tenon in thickness, total', median_mm=round(float(np.median(c1)), 3), p95_mm=round(float(np.percentile(c1, 95)), 3), worst_in_200000_mm=round(float(c1.max()), 3), limit_mm=.35, share_inside_limit_percent=round(100*float(((c1 >= .10-1e-9) & (c1 <= .35+1e-9)).mean()), 1), how=f'target 0.10 to 0.35 for structural toughened epoxy; smallest value {c1.min():.3f}'))
    dp = abs(U(.08)-U(.08)); rec('Loose twin tenons: missing room when post vs rail centre distance is off', np.maximum(0, dp-(c1+c2)/2), .0, 'centre distance ±0.08 on post mortises and ±0.08 on rail mortises, against mean clearance 0.20 mm; 0 = both tenons slide in smoothly')
    rec('Thickest epoxy bondline on one flat cheek', np.maximum(c1, c2)/2+dp/2, .35, 'pair centred in mortises; toughened structural epoxy stays at full strength up to 0.50 mm')
    w = csv.DictWriter(open(f'{ROOT}/cnc/tolerance_chain.csv', 'w', newline='', encoding='utf-8'), out[0].keys()); w.writeheader(); w.writerows(out); return out


def joint_table():
    """one row per joint, both members of the pair, for the drawings and the documents"""
    out = []
    for j in cp.joints():
        rm = [r for r in features(j['post']) if r['type'] == 'MORTISE' and r['joint'] == j['id']]
        rr = [r for r in features(j['rail']) if r['type'] == 'MORTISE' and r['joint'] == j['id']]
        a, b = rm; t, q = rr; x = across(a); lt = ex.LT[j['loose_part']]
        out.append(dict(joint=j['id'], joint_type=j['type'], loose_tenon=j['loose_part'], rail=j['rail'], rail_end=t['pair'], post=j['post'], mortise=a['pair'],
                        mortise_width=a['width'], mortise_height=a['long'], post_mortise_depth=a['depth'], rail_mortise_depth=t['depth'],
                        tenon_thickness=lt['T'], tenon_height=lt['H'], tenon_length=lt['L'], post_embed=lt['L_post'], rail_embed=lt['L_rail'],
                        centre_distance=a['centre_distance'], rib_between_mortises=a['between'],
                        wall_outer=a['wall_outer'], wall_inner=a['wall_inner'], post_X=a['X'], post_face=a['face'],
                        a_from_outer_face=a[x], b_from_outer_face=b[x], rail_a_from_outer_face=t['Y'], rail_b_from_outer_face=q['Y'], rail_height_centre_Z=t['Z'],
                        wood_above_mm=F3(cp.S-j['LO']-j['TH']) if j['open_end'] else '', cutter_mm=4 if a['width'] >= 5.5 else 3, depth_step=a['depth_step']))
    return out


def mating(rows):
    """checks every loose tenon pair inside BOTH its post mortises and its rail-end mortises (56 mated interfaces)."""
    f = lambda r, k: float(r[k]) if r[k] != '' else 0.; by = {(r['part'], r['feature']): r for r in rows}; out = []
    def frame(r, p): d = ex.datum(r['part']); return ex.V(d['o'])+d['X']*p[0]+d['Y']*p[1]+d['Z']*p[2]
    def direc(r, v): d = ex.datum(r['part']); return d['X']*v[0]+d['Y']*v[1]+d['Z']*v[2]
    for j in cp.joints():
        lt = ex.LT[j['loose_part']]; pn = mortise_name(j); rn = rail_mortise_name(j)
        for ch in 'ab':
            mp = by[(j['post'], pn+ch)]; mr = by[(j['rail'], rn+ch)]
            P, Q = frame(mp, [f(mp, k) for k in 'XYZ']), frame(mr, [f(mr, k) for k in 'XYZ'])
            up, ur = direc(mp, [f(mp, 'dir_'+k) for k in 'XYZ']), direc(mr, [f(mr, 'dir_'+k) for k in 'XYZ'])
            off = math.dist(P, Q); anti = up.dot(ur)
            for side_name, m, emb in (('post', mp, lt['L_post']), ('rail', mr, lt['L_rail'])):
                d = dict(joint=j['id'], loose_tenon=f"{j['loose_part']}_{j['id']}{ch}", side=side_name, mortise=f"{m['part']} {m['feature']}",
                         centre_error_mm=round(off, 4), clearance_thickness_mm=round(f(m, 'width')-lt['T'], 3),
                         clearance_height_mm=round(f(m, 'long')-lt['H'], 3), free_depth_mm=round(f(m, 'depth')-emb, 3))
                d['result'] = 'pass' if off < 2e-3 and abs(anti+1) < 1e-9 and abs(d['clearance_thickness_mm']-cp.FIT_T) < 1e-6 and abs(d['clearance_height_mm']-cp.FIT_H) < 1e-6 and d['free_depth_mm'] >= .99 else 'FAIL'
                out.append(d)
    assert len(out) == 4*len(cp.joints()) and all(d['result'] == 'pass' for d in out), [d for d in out if d['result'] != 'pass']
    return out


def test_rows(tp):
    """rows of a test piece: the same cuts as on the real part, moved along X"""
    t = ex.TEST[tp]; x0, x1 = t['x']; R = []
    for r in features(t['part']):
        if r['type'] == 'BLANK':
            R.append({**r, 'long': F3(x1-x0), 'X': 0, 'tol_long': '±0.5', 'note': t['use']}); continue
        if r['type'] != 'MORTISE' or not x0-1e-6 <= r['X'] <= x1+1e-6: continue
        if 'plain' in t and t['plain'][0]-1e-6 <= r['X'] <= t['plain'][1]+1e-6: continue
        R.append({**r, 'X': F3(r['X']-x0), 'mates_with': '', 'face': r['face'] if t['part'] <= 'P04' else ('left end (X=0)' if r['dir_X'] > 0 else f'right end (X={x1-x0:g})'),
                  'note': f"same cut as {t['part']} {r['feature']}"})
    for r in R: r['part'] = tp
    return R


def glue_area():
    """glued surface of all 14 joints on one side, m2: flat and round sides of both loose tenons in post AND rail, plus shoulders"""
    a = 0
    for j in cp.joints():
        h = j['TH']-cp.FIT_H; t = j['T']-cp.FIT_T; perim = 2*(h-t)+math.pi*t
        a += 2*perim*(j['length']+j['lr']) + cp.S**2 - 2*((h-t)*t+math.pi*t*t/4)
    return a/1e6


TITLE = {'part': 'Part', 'op': 'Op', 'feature': 'Feature', 'pair': 'Pair', 'joint': 'Joint', 'type': 'Type', 'joint_type': 'Joint type', 'face': 'Entry face', 'X': 'X centre', 'Y': 'Y centre', 'Z': 'Z centre', 'dir_X': 'dir X', 'dir_Y': 'dir Y', 'dir_Z': 'dir Z', 'long_axis': 'Long axis', 'long': 'Long', 'width': 'Width', 'depth': 'Depth / length', 'corner_R': 'Corner R',
         'tip_chamfer': 'Tip chamfer', 'centre_distance': 'Centre distance of the pair', 'between': 'Rib between', 'wall_outer': 'Wood to the outer face', 'wall_inner': 'Wood to the inner face', 'cutter': 'Cutter / tool', 'depth_step': 'Depth steps (starting values)', 'tol_position': 'Tol. position', 'tol_pair': 'Tol. centre distance', 'tol_long': 'Tol. long', 'tol_width': 'Tol. width', 'tol_depth': 'Tol. depth', 'mates_with': 'Mates with', 'note': 'Note'}
OPT_TAB = {'even': 'P12 even board', 'wedge': 'P12 wedge'}


def xlsx(rows, ver, chain, tests, mate):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter as gl
    wb = Workbook(); H = PatternFill('solid', fgColor='2F3640'); thin = Side(style='thin', color='C8CCD0'); box = Border(top=thin, bottom=thin, left=thin, right=thin)
    def table(ws, r0, head, data, widths=None):
        for c, h in enumerate(head, 1): x = ws.cell(r0, c, h); x.font = Font(bold=True, color='FFFFFF', name='Arial', size=9); x.fill = H; x.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center'); x.border = box
        for i, r in enumerate(data):
            for c, v in enumerate(r, 1):
                x = ws.cell(r0+1+i, c, None if v == '' else v); x.font = Font(name='Arial', size=9); x.border = box; num = isinstance(v, (int, float)); x.alignment = Alignment(wrap_text=not num, vertical='top', horizontal='right' if num else 'left')
                if isinstance(v, float): x.number_format = '0.00####' if abs(v) < 2 and v != round(v, 2) else '0.00'
        for c, w in enumerate(widths or [], 1): ws.column_dimensions[gl(c)].width = w
        ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 8; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws = wb.active; ws.title = 'Read me'; T = lambda r, t, b=False: ws.cell(r, 1, t).__setattr__('font', Font(name='Arial', size=12 if b else 10, bold=b))
    txt = [('CNC tables, 9.5° chair (Version 3: loose twin tenons + flat-cut feet), all sizes in mm', True), ('', False),
           (f"Built lean: {cp.THETA:.2f}°. Foot step between left and right: {cp.derived()['h']:.2f} mm along the legs. All four feet are bevel-cut {cp.THETA:.1f}° parallel to the floor.", False),
           ('Machining coordinates (right-handed):', True)]
    txt += [(s.strip(), False) for s in (
        'Posts P01 to P04: X = 0 at the long edge of the foot end, X runs up along the grain. Y = 0 and Z = 0 are the two outer faces. Foot end gets a 10.0° flat bevel cut (C1).',
        'Rails P05 to P11: plain 30 x 30 x 340.0 mm bars with blind twin mortises in both square end faces (R1 at X = 0, R2 at X = 340). Y = 0 outer face, Z = 0 top face (Z counts downwards).',
        'Seat P12: X = 0 at the lower arris of the left end, Z = 0 bottom face, Y = 0 MIDDLE of the depth. Leave both seat ends completely BARE before assembly.',
        'Loose tenons H01 (seat beech Domino) and H02 to H07 (milled ash frame tenons): centred at (0,0,0), X along length, Y along thickness, Z along height/width.',
        'Ignore the 1 mm arris edge break in cad/parts/*.step when generating CNC toolpaths; break visible arrises by hand after glue-up.')]
    txt += [('Seat P12: '+SEAT_BOX, True)]+[(s, False) for s in (
        f"Sheet P12 is {SEAT_NAME[cp.SEAT_FORM]} (drawing {SEAT_SHEET[cp.SEAT_FORM]}). Sheet {OPT_TAB[ex.ALT]} is {SEAT_NAME[ex.ALT]} (drawing {SEAT_SHEET[ex.ALT]}, file cnc/options/{ex.ALT_FILE}.csv). All other parts are the same for both.",
        seat_source(),
        f'The depth {cp.SPAN-2*cp.SEAT_GAP:g} mm is the painted size (sized for {cp.MC_MAX:g} % MC / ~75 % RH). Cut the BARE wood by its moisture on the day of cutting.',
        SEAT_LEN)]
    txt += [('Loose twin tenons + structural toughened epoxy', True)]
    txt += [(s, False) for s in (
        'Every frame joint has blind twin mortises in BOTH the post (M1a/M1b) and the square rail end (R1a/R1b), joined by two milled ash loose tenons (H02 to H07). "a" is always nearer the outer face.',
        f"Centre distance tolerance {TOL['pair']} mm; cut both mortises of each pair in one set-up using an undersize carbide spiral (4 mm for 6 mm mortises, 3 mm for 5 mm) with helical ramp + contour finish pass.",
        f"Each loose tenon has {cp.FIT_T:.2f} mm total thickness clearance (0.10 mm/cheek, ideal for gap-filling toughened structural epoxy such as West System G/flex 650) and {cp.FIT_H:.2f} mm height clearance (prevents cross-grain swell lock-up).",
        SLOT_RULE,
        'Shared corners in P01 and P03: the short pair ends where the long pair runs past. Cut the long pair first (op 20), then the short pair (op 25).')]
    for i, (s, b) in enumerate(txt, 1): T(i, s, b); ws.cell(i, 1).alignment = Alignment(wrap_text=True, vertical='top')
    ws.column_dimensions['A'].width = 124; ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 9; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
    for i, (t_, b) in enumerate(txt, 1): ws.row_dimensions[i].height = 17 if b else 13.5*(1+len(t_)//125)
    keys = [c for c in COLS]; wid = [6, 5, 9, 6, 7, 14, 7, 17, 10, 9, 9, 7, 7, 7, 7, 8, 8, 9, 8, 9, 11, 10, 10, 10, 32, 26, 19, 11, 12, 13, 12, 14, 48]
    qty_of = lambda p: 6 if p == 'H01' else (ex.LT[p]['qty'] if p in ex.LT else 1)
    ws = wb.create_sheet('Datums'); table(ws, 1, ['Part', 'Name', 'Name (German)', 'X = 0', 'Y = 0', 'Z = 0', 'Length L, mm', 'Quantity'],
        [[p, ex.NAME_EN[p], ex.NAME_DE[p], {'foot': 'foot datum (long edge)'}.get(ex.datum(p)['endX0'], ex.datum(p)['endX0']+' end' if 'P05' <= p <= 'P11' else ex.datum(p)['endX0']), ex.datum(p)['faceY0'], ex.datum(p)['faceZ0'], round(ex.datum(p)['L'], 3), qty_of(p)] for p in ex.PARTS+ex.LOOSE], [7, 26, 28, 20, 12, 12, 14, 9])
    ws = wb.create_sheet('Joints'); JT = joint_table(); table(ws, 1, [k.replace('_', ' ') for k in JT[0]], [list(r.values()) for r in JT], [7, 7, 8, 7, 7, 7, 7, 9, 9, 9, 9, 9, 9, 9, 8, 8, 9, 9, 8, 8, 9, 12, 10, 10, 10, 10, 10, 8, 8, 30]); ws.freeze_panes = 'B2'
    ws = wb.create_sheet('All features'); table(ws, 1, [TITLE[c] for c in keys], [[r[c] for c in keys] for r in rows], [10 if k.startswith('dir_') else w for k, w in zip(keys, wid)]); ws.freeze_panes = 'D2'; ws.auto_filter.ref = ws.dimensions
    def seat_tab(ws, form, data):
        red = PatternFill('solid', fgColor='F6D9D5'); A = lambda r, t, b=False, z=10: ws.cell(r, 1, t).__setattr__('font', Font(name='Arial', size=z, bold=b)); L, LC = 22, 7; A(1, f'P12  {ex.SEAT_EN[form]} / {ex.SEAT_DE[form]}   ({SEAT_NAME[form]}, drawing {SEAT_SHEET[form]})', True, 12)
        lines = [(SEAT_BOX, True), (f"This sheet: {SEAT_NAME[form]}. The other one: {SEAT_NAME[ex.ALT if form == cp.SEAT_FORM else cp.SEAT_FORM]}, sheet {OPT_TAB[ex.ALT] if form == cp.SEAT_FORM else 'P12'} of this file. Only P12 differs, all other parts are the same.", False), (seat_source(), False)]
        for i, (t_, b) in enumerate(lines, 2):
            ws.merge_cells(start_row=i, start_column=1, end_row=i, end_column=L); A(i, t_, b, 12 if b else 10)
            for c in range(1, L+1): ws.cell(i, c).fill = red
        A(5, 'X = 0: lower arris of the left end;  Y = 0: MIDDLE of the depth, + to the rear;  Z = 0: bottom face. The slots lie at Y = 0 and ±115 for every depth.'); A(6, f'{cp.SPAN-2*cp.SEAT_GAP:g} = painted depth (sized for {cp.MC_MAX:g} % MC / ~75 % RH). Cut the BARE wood to this table. Leave both seat ends bare before glue-up.', True); A(7, SEAT_LEN)
        r = 8; q = seat_depths(); hd = ['Wood moisture on the day of cutting']+['']*(LC-1)+[f'{m} %' for m, *_ in q[0][1]]; body = [v for w, c in q for v in ([f'{w}: cut the bare wood to, mm']+['']*(LC-1)+[x[3] for x in c], [f'{w}: gap front and rear after painting, mm']+['']*(LC-1)+[x[1] for x in c])]
        for i, v in enumerate([hd]+body):
            for c, x in enumerate(v, 1):
                k = ws.cell(r+i, c, x if x != '' else None); k.border = box; k.font = Font(name='Arial', size=9, bold=i == 0, color='FFFFFF' if i == 0 else '000000'); k.alignment = Alignment(horizontal='left' if c <= LC else 'center')
                if i == 0: k.fill = H
                elif c > LC: k.number_format = '0.0'
            ws.merge_cells(start_row=r+i, start_column=1, end_row=r+i, end_column=LC)
        r0 = r+len(body)+2; table(ws, r0, [TITLE[c] for c in keys[1:]], [[v[c] for c in keys[1:]] for v in data], [10 if k_.startswith('dir_') else w for k_, w in zip(keys[1:], wid[1:])])
    for p in ex.PARTS+ex.LOOSE:
        ws = wb.create_sheet(p); d = ex.datum(p)
        if p == 'P12': seat_tab(ws, cp.SEAT_FORM, [r for r in rows if r['part'] == p]); seat_tab(wb.create_sheet(OPT_TAB[ex.ALT]), ex.ALT, seat_option()); continue
        ws.cell(1, 1, f'{p}  {ex.NAME_EN[p]} / {ex.NAME_DE[p]}').font = Font(name='Arial', size=12, bold=True)
        ws.cell(2, 1, f"X = 0: {d['endX0']};  Y = 0: {d['faceY0']};  Z = 0: {d['faceZ0']}").font = Font(name='Arial', size=10)
        if p in ('P10', 'P11'): ws.cell(3, 1, 'P10 and P11 are identical: one program, two pieces').font = Font(name='Arial', size=10)
        table(ws, 4, [TITLE[c] for c in keys[1:]], [[r[c] for c in keys[1:]] for r in rows if r['part'] == p], wid[1:]); ws.freeze_panes = 'C5'
    ws = wb.create_sheet('Test pieces'); ws.cell(1, 1, f'Test pieces for the {3*len(ex.SAMPLES)} sample joints, three of each. Break them before the chair is glued: prototype protocol (docs/testing), part 2').font = Font(name='Arial', size=12, bold=True)
    for i, (k, t) in enumerate(ex.TEST.items(), 2): ws.cell(i, 1, f"{k}: {t['qty']} pieces, {t['use']}. Same faces as {t['part']}"+('.' if t['x'][0] <= 0 else f", X = 0 at X = {t['x'][0]:g} of {t['part']}.")).font = Font(name='Arial', size=10)
    ws.cell(len(ex.TEST)+2, 1, 'Order of gluing: '+';  '.join(f"{j}: {' + '.join(v)}" for j, v in ex.SAMPLES.items())+'. Let a stub cure for 24 h before the rail is glued. Include 30 extra loose tenons (6 each of H02, H04, H05, H06, H07) for the 9 sample joints.').font = Font(name='Arial', size=10); table(ws, len(ex.TEST)+4, [TITLE[c] for c in keys], [[r[c] for c in keys] for r in tests], wid)
    ws = wb.create_sheet('Tolerances'); table(ws, 1, ['Check', 'Median', '95 % below', 'Worst of 200 000', 'Limit', 'Share inside limit, %', 'How it was calculated'], [list(c.values()) for c in chain], [48, 10, 12, 14, 9, 14, 90]); ws.cell(len(chain)+3, 1, 'Monte Carlo calculation with every size spread evenly over its tolerance. It is an estimate, not a measurement.').font = Font(name='Arial', size=9, italic=True)
    ws = wb.create_sheet('Mating check'); table(ws, 1, ['Joint', 'Loose tenon', 'Side', 'Mortise', 'Centre error, mm', 'Clearance in thickness, mm', 'Clearance in height, mm', 'Free depth, mm', 'Result'], [list(v.values()) for v in mate], [8, 14, 7, 12, 14, 18, 18, 14, 10]); ws.cell(len(mate)+3, 1, 'Every loose tenon was placed in both its post mortise and its rail-end mortise. This checks the numbers, not a machined part.').font = Font(name='Arial', size=9, italic=True)
    ws = wb.create_sheet('Table check'); table(ws, 1, ['Part', 'Volume from table, cm³', 'Volume in CAD, cm³', 'Difference, %', 'Wood in the wrong place, %', 'Largest outline difference, mm', 'Shift of the centre of mass, mm', 'Result'], [list(v.values()) for v in ver], [8, 16, 16, 14, 18, 20, 20, 10]); ws.cell(len(ver)+3, 1, 'Each part was rebuilt from the CSV table alone and compared with the CAD solid. Limit 0.1 %.').font = Font(name='Arial', size=9, italic=True)
    wb.save(f'{ROOT}/cnc/cnc_tables.xlsx')


def write(name, rr, cols=None):
    with open(f'{ROOT}/cnc/{name}.csv', 'w', newline='', encoding='utf-8') as fh: w = csv.DictWriter(fh, cols or rr[0].keys()); w.writeheader(); w.writerows(rr)


def main():
    os.makedirs(f'{ROOT}/cnc', exist_ok=True); rows = [r for p in ex.PARTS+ex.LOOSE for r in features(p)]; tests = [r for t in ex.TEST for r in test_rows(t)]
    for name, rr in [('cnc_features', rows), ('test_pieces', tests)]+[(p, [r for r in rows if r['part'] == p]) for p in ex.PARTS+ex.LOOSE]: write(name, rr, COLS)
    os.makedirs(f'{ROOT}/cnc/options', exist_ok=True); write('options/'+ex.ALT_FILE, seat_option(), COLS); write('joints', joint_table()); m = mating(list(csv.DictReader(open(f'{ROOT}/cnc/cnc_features.csv', encoding='utf-8')))); write('mating_check', m)
    v = verify(); c = tolerance_chain(); xlsx(rows, v, c, tests, m); print({k: round(x, 4) for k, x in seat_angles().items()}); print(ex.ALT, {k: round(x, 4) for k, x in seat_angles(ex.ALT).items()}); [print(x) for x in c]
    print(f'{len(m)} mated loose-tenon interfaces (post + rail): all pass'); print(f"{len(v)} bodies ({len(ex.PARTS)+len(ex.LOOSE)} parts, {len(ex.TEST)} test pieces, 1 seat option) rebuilt from the tables, largest volume error {max(abs(r['volume_difference_percent']) for r in v)} %, largest misplaced volume {max(r['wrong_place_volume_percent'] for r in v)} %"); print(len(rows), 'features written,', len(tests), 'rows for the test pieces')


if __name__ == '__main__': main()
