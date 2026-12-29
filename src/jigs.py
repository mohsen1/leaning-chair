"""Assembly jigs in 18 mm birch plywood: STEP, DXF 1:1, drawings PDF, cut list, and a check of the jigs against the chair solids.
Every size comes from chair_params.py, so another lean angle gives another jig step without editing this file.
Run:  python src/jigs.py"""
import os, sys, math, json, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from shapely.geometry import Polygon, box as sbox
import chair_params as cp, chair_cad as cc, export_cad as ex, cnc_tables as ct, drawings_dxf as dx
from drawings_lib import *
ROOT = ex.ROOT; OUT = f'{ROOT}/jigs'; S = cp.S; H = cp.derived()['h']; SP = cp.SPAN; T = 18.; TH = math.radians(cp.THETA); HL = cp.H_LEG; HP = cp.H_POST
FR = 40.; BW, BL = SP+2*S+2*FR, 600.       # board: fence width, board width and length
CLR = .2; EAR, BASE, TOP = S, 60., 220.   # closing jig: clearance in the span, ear width, depth below the lower feet, height of the body
GH, GB = 300., 105.                       # angle gauge: height, base
CAUL = (80., 30.); CORK = 3.; LC = (SP+2*S+40, 110.)
SPE = (45., SP-15.)                       # spacer positions of the closing jig (lower face, frame coordinate e)
f1 = lambda v: f'{v:.2f}'.rstrip('0').rstrip('.')

def plate():
    """closing jig plate in frame coordinates (e, f)"""
    a = S/2; b = a+SP; c = CLR/2
    return [(-a, -BASE), (b+EAR, -BASE), (b+EAR, H), (b-c, H), (b-c, TOP), (a+c, TOP), (a+c, 0), (-a, 0)]
RECT = lambda w, h: [(0, 0), (w, 0), (w, h), (0, h)]
def parts():
    """id -> dict(name, de, poly, holes [(x, y, d)], qty, use, tol)"""
    P = plate(); mx, my = P[0]; pl = [(x-mx, y-my) for x, y in P]; ho = [(e+T/2-mx, f-my, 4.5) for e in SPE for f in (-40., 40.)]
    gt = GH*math.tan(TH)
    return {
     'G01': dict(name='Side frame board', de='Rahmenbrett', poly=RECT(BL, BW), holes=[], qty=1, tol='edges straight within 0.2', use='flat base for both side frames; the back is the flat surface for the foot check'),
     'G02': dict(name='Foot fence', de='Fußanschlag', poly=RECT(BW, FR), holes=[(x, FR/2, 4.5) for x in (15., BW/2, BW-15.)], qty=1, tol='front edge straight within 0.1', use='all four foot ends push against it'),
     'G03': dict(name='Side fence, long', de='Seitenanschlag lang', poly=RECT(200., FR), holes=[(30., FR/2, 4.5), (170., FR/2, 4.5)], qty=1, tol='square to G02 within 0.1 over 355', use='sets the first leg square to the foot fence'),
     'G04': dict(name='Side fence, short', de='Seitenanschlag kurz', poly=RECT(50., FR), holes=[(12., FR/2, 4.5), (38., FR/2, 4.5)], qty=1, tol='in line with G03 within 0.1', use='as G03; the gaps leave room for the clamps'),
     'G05': dict(name='Closing jig plate', de='Schließlehre, Platte', poly=pl, holes=ho, qty=2, tol=f'step {H:.2f} ±0.10, span {SP-CLR:g} 0/-0.2, cut both plates as one stack', use='carries the feet at the right step and holds the clear span'),
     'G06': dict(name='Closing jig spacer', de='Schließlehre, Abstandhalter', poly=RECT(SP+S-T, 120.), holes=[], qty=2, tol='both the same length within 0.1, ends square', use='joins the two plates to a stiff box'),
     'G07': dict(name='Long caul', de='Zulage lang', poly=RECT(*LC), holes=[], qty=2, tol='ISO 2768-c', use='spreads the clamps at seat level; one face with 3 mm cork'),
     'G08': dict(name='Small caul', de='Zulage klein', poly=RECT(*CAUL), holes=[], qty=6, tol='ISO 2768-c', use='one under each clamp jaw; one face with 3 mm cork'),
     'G09': dict(name='Angle gauge', de='Winkellehre', poly=[(0, 0), (GB, 0), (GB, GH), (gt, GH)], holes=[], qty=1, tol=f'{cp.THETA:.1f}° ±0.05° (0.25 over {GH:g})', use='checks the lean of the finished chair and the tilt of the saw blade'),
     'G10': dict(name='Angle gauge foot', de='Winkellehre, Fuß', poly=RECT(GB, 60.), holes=[], qty=1, tol='ISO 2768-c', use='glued flush to the lower edge of G09, so that it stands by itself'),
    }
JP = parts()
def flat(k):
    """solid of a jig part, lying flat, z from 0 to 18"""
    w = cq.Workplane('XY').polyline(JP[k]['poly']).close().extrude(T)
    for x, y, d in JP[k]['holes']: w = w.cut(cq.Workplane('XY').circle(d/2).extrude(T).translate((x, y, 0)))
    return w.val()
def L(o, x, n): return cq.Location(cq.Plane(origin=o, xDir=x, normal=n))
def closing(shift=0.):
    """closing jig in frame coordinates, as it carries the finished chair"""
    x0, y0 = plate()[0]; zc = (SP+S)/2; out = {}
    for i, z in enumerate((-zc-T/2, zc-T/2)): out[f'G05_{"AB"[i]}'] = flat('G05').moved(L((x0, y0+shift, z), (1, 0, 0), (0, 0, 1)))
    lg = JP['G06']['poly'][1][0]
    for i, e in enumerate(SPE): out[f'G06_{"AB"[i]}'] = flat('G06').moved(L((e, -BASE+shift, lg/2), (0, 0, -1), (1, 0, 0)))
    return out
def board():
    """side frame board. x = along the legs from the board edge, y = across, z up. The foot ends stand at x = 40"""
    q = {'G01': flat('G01'), 'G02': flat('G02').moved(L((FR, 0, T), (0, 1, 0), (0, 0, 1))), 'G03': flat('G03').moved(cq.Location((FR+30, 0, T))), 'G04': flat('G04').moved(cq.Location((FR+330, 0, T)))}
    return q
def frame_on_board(side, chair):
    """side frame in board coordinates, outer face down. left: rear post P01 against the side fence, right: front leg P04 against it"""
    s = -1 if side == 'left' else 1; e0 = -S/2 if s < 0 else SP+1.5*S; f0 = 0. if s < 0 else H
    # board axes in frame coordinates: x = f, z = inward (+e for the left frame), y = z cross x
    zf = (1, 0, 0) if s < 0 else (-1, 0, 0); xf = (0, 1, 0); yf = (zf[1]*xf[2]-zf[2]*xf[1], zf[2]*xf[0]-zf[0]*xf[2], zf[0]*xf[1]-zf[1]*xf[0])
    o = (e0, f0, -yf[2]*(SP/2+S)); loc = L(o, xf, zf).inverse
    return {p: ex.solid(chair[p]).moved(loc).moved(cq.Location((FR, FR, T))) for p in (('P01', 'P03', 'P08', 'P10') if s < 0 else ('P02', 'P04', 'P09', 'P11'))}
# ---- G11: twin dummy tenons. They keep glue out of the open mortises for P05 and P06 during stage 1 ----
GD_T, GD_H, GD_GRIP = .3, 1., 25.      # thinner and lower than the mortise; short grip
CLAMP_F, REACH_MIN, REACH, REACH_SHORT = 430., 85., 95., 60.      # the clamp at the seat rail runs over both dummies. Reach = free height under its bar when the jaw tips rest on the board
def reach_needed(i): return S+GD_GRIP+DUM[i]['L']      # frame + grip + length of the tongues: only then the dummy comes out under the bar
def dummies():
    """joint -> sizes of the dummy, two tongues on a 30 x 30 grip, from the joint table"""
    J = {j['id']: j for j in cp.joints()}; out = {}
    for i in ('J01', 'J03'):
        j = J[i]; w = j['T']-GD_T; c = [S/2-j['off']-j['pitch']/2, S/2-j['off']+j['pitch']/2]; nb = next(q['rail'] for q in J.values() if q['post'] == j['post'] and q['id'] != i and abs(q['mortises'][0][1][0]-j['mortises'][0][1][0]) < 1)
        out[i] = dict(joint=j, rail=j['rail'], post=j['post'], neighbour=nb, T=w, H=j['TH']-GD_H, L=j['length'], c=c, slot=j['pitch']-w, z=j['LO']+j['TH']/2, size=f"2 x ({w:.1f} x {j['TH']-GD_H:g} x {j['length']:g})")
    return out
DUM = dummies()
def dummy(i):
    """solid: x = along the tongues (0 = shoulder, tongues negative), y = distance from the outer face, z = up from the lower rail face"""
    d = DUM[i]; b = cq.Workplane('XY').box(GD_GRIP, S, S, centered=False)
    for c in d['c']: b = b.union(cq.Workplane('XY').box(d['L']+1, d['T'], d['H']).edges('|X').chamfer(ct.tenon_chamfer(d['T'])*.95).translate(((1-d['L'])/2, c, d['z'])))
    return b.val()
def dummy_in_place(i):
    j = DUM[i]['joint']; M = cp.members(); b = M[j['rail']]['box']; mid = sum(b[2])/2; out = 1 if mid > 0 else -1; x = b[0][0] if j['side'] < 0 else b[0][1]; assert j['dir'] == 'e' and j['side'] < 0
    s = dummy(i); s = s if out > 0 else s.mirror('XZ')      # local y points inwards: -z at the front, +z at the rear
    return s.moved(cq.Location(cq.Plane(origin=(x, b[1][0], mid+out*S/2), xDir=(1, 0, 0), normal=(0, 1, 0))))
def pull_check(C):
    """pulls each dummy out of the clamped left side frame in small steps: clash with the frame and with the clamp bar, for three clamps"""
    out = {}; M = cp.members(); stage = [C[p] for p in ('P01', 'P03', 'P08', 'P10')]; bar = {r: cq.Workplane('XY').box(20, 12, 480).translate((-S/2+r+10, CLAMP_F, 0)).val() for r in (REACH_SHORT, REACH_MIN, REACH)}
    for i, d in DUM.items():
        s = dummy_in_place(i); n = 12; steps = [d['L']*k/n for k in range(n+1)]+[d['L']+1.]; at = [s.translate(cq.Vector(q, 0, 0)) for q in steps]; fr = max(sum(a.intersect(p).Volume() for p in stage) for a in at); row = dict(tongue_mm=d['L'], reach_needed_mm=reach_needed(i), clash_with_frame_while_pulling_mm3=round(fr, 4))
        for r, b in bar.items():
            hit = [q for q, a in zip(steps, at) if a.intersect(b).Volume() > 1e-3]; free = at[0].distance(b); row[f'clamp_{r:g}_mm_reach'] = dict(free_above_the_grip_mm=round(free, 2), comes_out=not hit, room_left_when_out_mm=round(free-d['L'], 2))
        out[i] = row
    ok = all(v['clash_with_frame_while_pulling_mm3'] < .01 and v[f'clamp_{REACH_MIN:g}_mm_reach']['comes_out'] and v[f'clamp_{REACH:g}_mm_reach']['comes_out'] and not v[f'clamp_{REACH_SHORT:g}_mm_reach']['comes_out'] for v in out.values()); assert ok, out; return out
def gauge(): return {'G09': flat('G09').moved(L((0, 0, 0), (1, 0, 0), (0, -1, 0))), 'G10': flat('G10').moved(cq.Location((0, 0, 0)))}
CO = cq.Color(.86, .74, .55)
def step():
    ex.set_schema(); a = cq.Assembly(name='CHAIR_JIGS'); want = {}
    def add(n, s): a.add(s, name=n, color=CO); want[n] = s
    up = L((0, 900, BASE), (1, 0, 0), (0, -1, 0))   # closing jig stands on its lower edge, Z up
    for n, s in board().items(): add(n, s)
    for n, s in closing().items(): add(n, s.moved(up))
    for i in range(2): add(f'G07_{i+1}', flat('G07').moved(cq.Location((700, i*140., 0))))
    for i in range(6): add(f'G08_{i+1}', flat('G08').moved(cq.Location((700+(i % 3)*100, 300+(i//3)*50., 0))))
    for n, s in gauge().items(): add(n, s.moved(cq.Location((700, 480, 0))) if n == 'G10' else s.moved(cq.Location((700, 480, 18))))
    for n, i in enumerate(DUM): add(f'G11_{i}', dummy(i).moved(cq.Location((900+n*90., 480, 0))))
    p = f'{OUT}/jig_assembly.step'; a.export(p); return ex.check(p, want)
def verify(chair):
    """the jigs against the CAD chair: no clash, contact at the feet, free removal"""
    res = {}; vol = lambda A, B: sum(a.intersect(b).Volume() for a in A for b in B if a.BoundingBox().xmin < b.BoundingBox().xmax)
    C = {k: ex.solid(w) for k, w in chair.items()}
    for sh in (0., -20., -100., -230., -300.): res[f'closing_jig_clash_mm3_moved_{-sh:g}_down'] = round(vol(closing(sh).values(), C.values()), 4)
    J = closing(); area = {}
    for leg, z in (('P01', 'G05_A'), ('P02', 'G05_A'), ('P03', 'G05_B'), ('P04', 'G05_B')):
        area[leg] = round(vol([J[z].moved(cq.Location((0, .05, 0)))], [C[leg]])/.05, 1)
    res['foot_contact_area_mm2'] = area; res['gap_foot_to_ear_mm'] = {l: round(J[z].distance(C[l]), 5) for l, z in (('P01', 'G05_A'), ('P02', 'G05_A'), ('P03', 'G05_B'), ('P04', 'G05_B'))}
    B = board()
    for side in ('left', 'right'):
        fr = frame_on_board(side, chair); res[f'board_clash_mm3_{side}'] = round(vol(B.values(), fr.values()), 4)
        near, far = ('P01', 'P03') if side == 'left' else ('P04', 'P02')
        res[f'board_gap_{side}_mm'] = {f'{k}-{b}': round(B[b].distance(fr[k]), 5) for k, b in ((near, 'G02'), (far, 'G02'), (near, 'G03'), (near, 'G04'), (near, 'G01'), (far, 'G01'))}
    a, b = JP['G09']['poly'][0], JP['G09']['poly'][3]; res['gauge_angle_deg'] = round(math.degrees(math.atan2(b[0]-a[0], b[1])), 4); res['step_mm'] = round(H, 3)
    res['foot_contact_lines_on_floor_mm'] = round((SP+S)/math.cos(TH), 2)
    for i, d in DUM.items():      # dummies in the open mortises, together with the parts of stage 1
        s = dummy_in_place(i); res[f'dummy_clash_mm3_{i}'] = round(sum(s.intersect(C[p]).Volume() for p in (d['post'], d['neighbour'])), 4)
        ins = s.intersect(cq.Workplane('XY').box(S, 60, 60).translate((0, sum(cp.members()[d['rail']]['box'][1])/2, sum(cp.members()[d['rail']]['box'][2])/2)).val()).Volume(); res[f'dummy_volume_inside_{d["post"]}_mm3'] = round(ins, 1); assert ins > .85*2*d['T']*d['H']*d['L'], ins      # both tongues are really inside
    res['dummy_pull'] = pull_check(C)      # raises if a dummy cannot be pulled under the clamp that the sheet asks for
    ok = all(v < .01 for k, v in res.items() if 'clash' in k) and all(v > 500 for v in area.values()) and max(list(res['gap_foot_to_ear_mm'].values())+list(res['board_gap_left_mm'].values())+list(res['board_gap_right_mm'].values())) < 1e-3 and abs(res['gauge_angle_deg']-cp.THETA) < 1e-3
    res['ok'] = ok; assert ok, res; return res
# ---------- cutting layout ----------
SHEET = (1000., 500.); KERF = 4.
NEST = [[('G01', 0, 0, 0), ('G05', 604, 0, 90), ('G07', 888, 0, 90), ('G08', 604, 404, 0), ('G08', 688, 404, 0), ('G08', 772, 404, 0), ('G08', 604, 438, 0), ('G08', 688, 438, 0), ('G08', 772, 438, 0)],
        [('G05', 0, 0, 0), ('G07', 404, 0, 0), ('G06', 404, 114, 0), ('G06', 404, 238, 0), ('G02', 0, 362, 0), ('G09', 760, 114, 90), ('G10', 870, 114, 0), ('G03', 0, 284, 0), ('G04', 204, 284, 0)]]
def nested(k, x, y, r):
    P = JP[k]['poly']; h = max(q[1] for q in P); w = max(q[0] for q in P)
    if r == 90 and k == 'G09': return [(px+x, py+y) for px, py in P]      # gauge stays upright
    return [((h-py+x, px+y) if r == 90 else (px+x, py+y)) for px, py in P]
def check_nest():
    n = {}
    for s in NEST:
        Q = [(k, Polygon(nested(k, x, y, r))) for k, x, y, r in s]; bb = sbox(0, 0, *SHEET)
        for i, (k, p) in enumerate(Q):
            n[k] = n.get(k, 0)+1; assert bb.contains(p), (k, p.bounds)
            for l, q in Q[i+1:]: assert p.distance(q) >= KERF-1e-6 or (p.distance(q) > 1.9), (k, l, p.distance(q))
    assert n == {k: v['qty'] for k, v in JP.items()}, n
    return sum(Polygon(v['poly']).area*v['qty'] for v in JP.values())/1e6
# ---------- DXF ----------
def dxfs():
    os.makedirs(f'{OUT}/dxf', exist_ok=True); out = []
    def draw(m, k, P, holes, label=True):
        m.add_lwpolyline(P, close=True, dxfattribs=dict(layer='CUT')); [m.add_circle((x, y), d/2, dxfattribs=dict(layer='CUT')) for x, y, d in holes]
        c = Polygon(P).representative_point(); dx.txt(m, k, c.x, c.y, 8, dx.TA.MIDDLE_CENTER) if label else None
    import ezdxf
    def chk(p, want):
        d = ezdxf.readfile(p); a = d.audit(); assert not a.errors; h = [e for e in d.modelspace().query('LWPOLYLINE[layer=="CUT"]')]; e = 0.
        for P in want: e = max(e, min(max(max(math.dist(a, b) for a, b in zip([v[:2] for v in q.get_points()], P)), 0) for q in h if len(q) == len(P)))
        assert e < 1e-6 and d.units == 4; out.append(dict(file=os.path.relpath(p, ROOT), version=d.dxfversion, outlines=len(h), largest_error_mm=e))
    for k, v in JP.items():
        d = dx.new(); m = d.modelspace(); P = v['poly']; draw(m, k, P, v['holes'], False); w = max(q[0] for q in P); h = max(q[1] for q in P)
        dx.txt(m, f"{k}  {v['name']} / {v['de']}   18 mm birch plywood   {v['qty']} pcs   scale 1:1   mm", 0, h+18, 5); dx.dimh(m, 0, w, 0, -12); dx.dimv(m, 0, h, 0, -12)
        if k == 'G05':
            dx.dimv(m, BASE, BASE+H, w, w+12); dx.dimh(m, P[6][0], P[3][0], h, h+8); dx.dimv(m, 0, BASE, w, w+24)
        if k == 'G09': dx.dimh(m, 0, P[3][0], h, h+8)
        if k == 'G01':   # marking lines for the frame
            for f, t in ((0, 'foot ends'), (cp.STR_C-S/2, 'stretcher'), (cp.STR_C+S/2, 'stretcher'), (HL-S, 'seat rail'), (HL, 'seat rail, top')): m.add_line((FR+f, FR), (FR+f, FR+SP+2*S), dxfattribs=dict(layer='DIM')); dx.txt(m, f'{f:g} {t}', FR+f-1.5, FR+S+6, 3, rot=90)
            for y in (FR, FR+S, FR+S+SP, FR+2*S+SP): m.add_line((FR, y), (BL, y), dxfattribs=dict(layer='DIM'))
        p = f'{OUT}/dxf/{k}.dxf'; d.saveas(p); chk(p, [P])
    for i, s in enumerate(NEST):
        d = dx.new(); m = d.modelspace(); dx.rect(m, 0, 0, *SHEET, 'HIDDEN'); W_ = []; dx.txt(m, f'Cutting layout {i+1} of {len(NEST)}: birch plywood 18 mm, {SHEET[0]:g} x {SHEET[1]:g} mm, scale 1:1, saw or cutter width up to {KERF:g} mm', 0, SHEET[1]+15, 8)
        for k, x, y, r in s:
            P = nested(k, x, y, r); hs = [(nested_pt(k, x, y, r, hx, hy))+(hd,) for hx, hy, hd in JP[k]['holes']]; draw(m, k, P, hs); W_.append(P)
        p = f'{OUT}/dxf/cutting_layout_{i+1}.dxf'; d.saveas(p); chk(p, W_)
    return out
def nested_pt(k, x, y, r, px, py):
    h = max(q[1] for q in JP[k]['poly']); return (h-py+x, px+y) if r == 90 and k != 'G09' else (px+x, py+y)
# ---------- drawings ----------
def drawings(chair, area):
    p = f'{OUT}/jig_drawings.pdf'; D = Doc(p, 'Jigs for the 9.5° chair', 'A3 landscape, first-angle projection, mm'); D.total = 4; PLY = 'Birch plywood, 18 mm'; sol = lambda d: list(d.values())
    # sheet 1: side frame board
    s = Sheet(D, title='Side frame board  G01 to G04', de='Rahmenbrett für beide Seitenrahmen', scale='3:10  (section 1:2)', size=f'{BL:g} x {BW:g} x {2*T:g}', mat=PLY, num='J95-01'); sc = .3; B = board(); x0, y0 = 42, 106
    fl = frame_on_board('left', chair); M = s.view(sol(B), (0, 0, 1), (1, 0, 0), x0, y0, sc, key='jb'); v, _ = hlr(sol(fl), (0, 0, 1), (1, 0, 0), False, 'jfl'); [s.poly([M(q) for q in P], 'phantom') for P in _uni(v)]
    s.text(23, 281, 'Plan, left side frame in place (dash-dot), outer face down', 2.9, f='LB'); X = lambda f: M((FR+f, 0))[0]
    s.dim(M((0, 0)), M((BL, 0)), -20, scale=sc, angle=0); s.dim(M((0, 0)), M((FR, 0)), -7, scale=sc, angle=0, side=-1); s.dim(M((FR+30, 0)), M((FR+230, 0)), -7, scale=sc, angle=0); s.dim(M((FR+330, 0)), M((FR+380, 0)), -7, scale=sc, angle=0, side=1); s.dim(M((FR, 0)), M((FR+330, 0)), -13.5, scale=sc, angle=0)
    s.dim(M((0, 0)), M((0, BW)), 13, scale=sc, angle=90); s.dim(M((0, 0)), M((0, FR)), 6, scale=sc, angle=90, side=1)
    s.dim(M((FR, FR)), M((FR+HP, FR+2*S+SP)), -8, scale=sc, angle=90, text=f'{SP+2*S:g}') if False else None
    yy = M((0, BW))[1]; [s.dim((X(0), yy), (X(f), yy), o, f'{f:g}', angle=0) for f, o in ((cp.STR_C, 5), (HL-S/2, 12), (HL, 19))]
    for f, o in ((cp.STR_C, 0), (HL-S/2, 0)): s.line((X(f), M((0, -6))[1]), (X(f), yy+4), 'cen'); 
    q0 = M((FR+cp.STR_C, FR)); 
    for f in (cp.STR_C, HL-S/2):
        for y, dd in ((FR-6, 1), (BW-FR+6, -1)): a = M((FR+f, y)); s.arrow(a, (0, dd), 4.5)
    s.text(M((FR+95, 230))[0], M((0, 236))[1], 'diagonals equal within 0.5', 2.6, 'c'); s.text(M((FR+95, 230))[0], M((0, 236))[1]-4.5, f'({math.hypot(SP+2*S, HL):.1f} foot corner to 445 mark)', 2.6, 'c')
    s.text(M((FR+cp.STR_C-S/2, 0))[0]-1.5, M((0, 240))[1], 'P10', 3, 'r', f='LB'); s.text(M((FR+HL, 0))[0]+2, M((0, 240))[1], 'P08', 3, f='LB'); s.text(M((FR+120, 0))[0], M((0, FR+S/2-4))[1], 'P01', 3, 'c', f='LB'); s.text(M((FR+120, 0))[0], M((0, FR+SP+1.5*S-4))[1], 'P03', 3, 'c', f='LB')
    s.balloon(M((FR/2, 300)), (M((FR, 0))[0]+11, M((0, 345))[1]), 'G02'); s.balloon(M((FR+60, FR/2)), (M((FR+60, 0))[0], y0-31), 'G03'); s.balloon(M((FR+355, FR/2)), (M((FR+355, 0))[0], y0-31), 'G04'); s.balloon(M((550, 440)), (M((BL, 0))[0]+24, M((0, 380))[1]), 'G01')
    xs = 315; s.text(306, 279, 'Section across the legs, 1:2', 2.9, f='LB'); k = .5; yb = 238; z = lambda v: yb+v*k; q = lambda v: xs+v*k
    s.sect([([(q(0), z(0)), (q(150), z(0)), (q(150), z(T)), (q(0), z(T))], [])], 0, 0, 1, 45, 1.8); s.sect([([(q(0), z(T)), (q(FR), z(T)), (q(FR), z(2*T)), (q(0), z(2*T))], [])], 0, 0, 1, -45, 1.8); s.sect([([(q(FR), z(T)), (q(FR+S), z(T)), (q(FR+S), z(T+S)), (q(FR), z(T+S))], [])], 0, 0, 1, 20, 1.2)
    s.leader((q(FR+S), z(T+S)), (q(FR+S)+8, z(T+S)+5), 'leg, outer face down', 2.6); s.dim((q(0), z(0)), (q(0), z(T)), 5, f'{T:g}', angle=90, side=-1); s.dim((q(0), z(T)), (q(0), z(2*T)), 5, f'{T:g}', angle=90)
    n = s.para(306, 224, ['One board serves both side frames. Left frame: rear post P01 lies against G03 and G04. Right frame: front leg P04 lies against them. Outer face down in both cases. The rear post sticks out beyond the board.',
        'Glue and screw G02 first. Set G03 and G04 with a square or the 3-4-5 method: 300 along the fence, 400 along G02, diagonal 500.', 'Cover the joint areas with packing tape so that glue does not stick. Mark the lines 0, 280, 430 and 445.',
        'Clamps at the arrows, one per rail, across the frame. Rest the jaw tips on the board, so that the pressure is centred on the 30 mm rail. Always with cauls G08.', f'The clamp at {CLAMP_F:g} runs over the two dummy tenons G11 of the left frame. It needs at least {REACH_MIN:g} mm reach, or the dummies cannot be pulled: see J95-03.', f"Turn the board over for the foot check: draw two parallel lines {(SP+S)/math.cos(TH):.1f} apart. The lower right arrises of the left and right feet stand on them. Check the back for flatness with a straightedge first (0.2 mm), or use a stone or glass worktop."], 101, 2.45, bullet='1')
    rows = [(k_, v['name'], v['qty'], f"{max(a[0] for a in v['poly']):g} x {max(a[1] for a in v['poly']):g}") for k_, v in JP.items()]; s.table(23, 59, ['ID', 'Part', 'Qty', 'Size, 18 mm thick'], rows[:5], [11, 41, 9, 33], al='llcl', rh=5); s.table(122, 59, ['ID', 'Part', 'Qty', 'Size, 18 mm thick'], rows[5:], [11, 41, 9, 33], al='llcl', rh=5); s.end()
    # sheet 2: closing jig
    s = Sheet(D, title='Closing jig  G05, G06', de='Schließlehre', scale='1:2.5', size=f'{SP+2*S:g} x {BASE+TOP:g} x {SP+S+T:g}', mat=PLY, num='J95-02'); sc = .4; P = plate(); x0, y0 = 72, 160; M = lambda q: (x0+(q[0]+S/2)*sc, y0+(q[1]+BASE)*sc)
    s.poly([M(q) for q in P], 'vis', True); ox, oy = P[0]; [s.circle(*M((hx+ox, hy+oy)), hd/2*sc, 'vis') for hx, hy, hd in JP['G05']['holes']]
    for e in SPE: [s.line(M((e+d, -BASE)), M((e+d, 60)), 'hid') for d in (0, T)]; s.line(M((e, 60)), M((e+T, 60)), 'hid')
    for e, f in ((-S/2, 0.), (SP+S/2, H)):   # legs in place
        s.poly([M((e, 235)), M((e, f)), M((e+S, f)), M((e+S, 235))], 'phantom')
    s.text(23, 279, 'G05 plate, 2 pcs, front view with the legs in place (dash-dot)', 2.9, f='LB')
    b = SP+S/2; s.dim(M((-S/2, -BASE)), M((b+S, -BASE)), -28, f'{SP+2*S:g}', angle=0); s.dim(M((-S/2, -BASE)), M((S/2, -BASE)), -7, f'{S:g}', angle=0, side=-1); s.dim(M((S/2, -BASE)), M((b, -BASE)), -7, f'{SP-CLR:g} 0/-0.2', angle=0); s.dim(M((-S/2, -BASE)), M((-S/2, 0)), 8, f'{BASE:g}', angle=90)
    s.dim(M((S/2+.1, TOP)), M((-S/2, 0)), 14+S*sc, f'{TOP:g}', angle=90) if False else None; s.dim(M((-S/2, -BASE)), M((S/2, TOP)), 22, f'{BASE+TOP:g}', angle=90)
    s.dim(M((b+S, 0)), M((b+S, H)), -8, f'{H:.2f}', angle=90, tol='±0.10', ext=True); s.line(M((-S/2, 0)), M((b+S+22, 0)), 'cen'); s.dim(M((b+S, -BASE)), M((b+S, 0)), -8, f'{BASE:g}', angle=90, ext=False)
    s.text(M((SP/2, 0))[0], M((0, 0))[1]+1.2, 'level of the left feet', 2.4, 'c'); s.leader(M((b+S/2, H)), (M((b+S, 0))[0]+12, M((0, 150))[1]), 'right feet stand here', 2.6); s.leader(M((0, 0)), (M((40, 0))[0], M((0, 160))[1]), 'left feet stand here', 2.6)
    s.dim(M((S/2, TOP)), M((SPE[0]+T/2, 40)), 0, '', ext=False) if False else None
    [s.dim(M((-S/2, -BASE)), M((e+T/2, -BASE)), o, f'{e+T/2+S/2:g}', angle=0) for e, o in ((SPE[0], -14), (SPE[1], -21))]
    # side view
    J = closing(); zc = (SP+S)/2; xs = 300; k = .25; s.text(xs, 279, 'Side view from the right, 1:4', 2.9, f='LB'); s.view(sol(J), (1, 0, 0), (0, 0, -1), xs+(zc+T/2)*k, y0, k, True, 'cj', org=(0, -BASE)); s.dim((xs, y0), (xs+(2*zc+T)*k, y0), -14, f'{SP+S+T:g}', angle=0); s.dim((xs+T*k, y0), (xs+2*zc*k, y0), -7, f'{SP+S-T:g} = G06', angle=0); s.dim((xs, y0), (xs+T*k, y0), -7, f'{T:g}', angle=0, side=-1); s.dim((xs+(2*zc+T)*k, y0), (xs+(2*zc+T)*k, y0+120*k), -7, '120', angle=90)
    s.para(23, 126, ['The jig stands on the bench with its lower edges. The chair stands in it upright, all legs plumb. Its own weight and light taps push all four feet onto the ears.', f"Clear span {SP-CLR:g}: the feet cannot move together or apart where no rail holds them. The {H:.2f} step gives the {cp.THETA:.1f}° lean. The two plates must have the same step: cut them as one stack, then compare them with a feeler gauge.",
        'Screw the plates to the spacers with 4 x 50 countersunk screws, two per joint, plus glue. The two lower edges must stand flat on a flat bench: shim or plane until nothing rocks (0.2 mm).',
        'If the step is too small, glue veneer or card under one ear pair. If it is too large, sand the ears. Measure with a caliper from the lower ear over a straightedge.', 'Tape the ears and the upper 60 mm of the body. Lift the chair straight up out of the jig when the glue has set. Checked in CAD: no contact with any rail on the way out.'], 186, 2.6, bullet='1')
    # picture of the chair in the jig
    n_, r_ = _iso(); allp = [ex.solid(w) for k_, w in chair.items() if not k_.startswith('H01')]; k = .088; a = s.view(allp+sol(J), n_, r_, 335, 69, k, key='cjpic'); s.text(268, 118, 'chair in the jig, upright', 2.6, 'l', f='LI'); s.end()
    # sheet 3: cauls, gauge, dummy tenons, foot check
    s = Sheet(D, title='Cauls, angle gauge, dummy tenons  G07 to G11', de='Zulagen, Winkellehre, Dummyzapfen', scale='1:2.5, 1:4', size='see views', mat=PLY, num='J95-03'); k = .4; x, y = 40, 222
    s.text(23, 279, f'G07 long caul, 2 pcs', 2.9, f='LB'); s.rect(x, y, x+LC[0]*k, y+LC[1]*k); s.dim((x, y), (x+LC[0]*k, y), -8, f'{LC[0]:g}', angle=0); s.dim((x, y), (x, y+LC[1]*k), 8, f'{LC[1]:g}', angle=90); xe = x+LC[0]*k+14; s.rect(xe, y, xe+T*k, y+LC[1]*k); s.rect(xe+T*k, y, xe+(T+CORK)*k, y+LC[1]*k, fill=.75); s.leader((xe+(T+CORK)*k, y+30), (xe+15, y+36), f'{CORK:g} mm cork', 2.6)
    yc = y+(HL-S/2-405)*k; xm = x+LC[0]*k/2
    for zz in (-(SP+S)/2, 0, (SP+S)/2): xx = xm+zz*k; yy_ = yc if zz else y+55*k; s.circle(xx, yy_, 4, 'phantom'); s.line((xx-5.5, yy_), (xx+5.5, yy_), 'cen'); s.line((xx, yy_-5.5), (xx, yy_+5.5), 'cen')
    s.dim((xm, y+55*k), (xm+(SP+S)/2*k, yc), 14.5, f'{(SP+S)/2:g}', angle=0); s.dim((xm-(SP+S)/2*k, yc), (xm, y+55*k), 25, f'{(SP+S)/2:g}', angle=0) if False else None
    s.dim((xm+(SP+S)/2*k-14, y), (xm+(SP+S)/2*k-14, yc), 0, f'{HL-S/2-405:g}', angle=90, ext=False, side=1); s.text(x+3, y+LC[1]*k-6, 'circles = clamp points', 2.4); s.text(x+3, y+LC[1]*k-10.5, 'lower edge of both cauls 405 above the left feet', 2.4)
    s.text(258, 279, 'G08 small caul, 6 pcs', 2.9, f='LB'); s.rect(275, 246, 275+CAUL[0]*k, 246+CAUL[1]*k); s.dim((275, 246), (275+CAUL[0]*k, 246), -7, f'{CAUL[0]:g}', angle=0); s.dim((275, 246), (275, 246+CAUL[1]*k), 7, f'{CAUL[1]:g}', angle=90); s.rect(325, 246, 325+T*k, 246+CAUL[1]*k); s.rect(325+T*k, 246, 325+(T+CORK)*k, 246+CAUL[1]*k, fill=.75)
    gx, gy = 45, 78; k = .35; G = JP['G09']['poly']; s.text(23, 204, 'G09 angle gauge with foot G10', 2.9, f='LB'); s.poly([(gx+a*k, gy+b*k) for a, b in G], 'vis', True); s.dim((gx, gy), (gx+GB*k, gy), -8, f'{GB:g}', angle=0); s.dim((gx+G[3][0]*k, gy+GH*k), (gx, gy), -12, f'{GH:g}', angle=90) if False else s.dim((gx+GB*k, gy), (gx+GB*k, gy+GH*k), -8, f'{GH:g}', angle=90)
    s.dim((gx, gy+GH*k), (gx+G[3][0]*k, gy+GH*k), 7, f'{G[3][0]:.1f}', angle=0); s.line((gx, gy+3), (gx, gy+GH*k+3), 'cen'); s.angle((gx, gy), 90, 90-cp.THETA, 62, f'{cp.THETA:.1f}°', 2.8, tpos=(gx+13, gy+58)); s.line((gx, gy+T*k), (gx+GB*k, gy+T*k), 'hid')
    gx2 = gx+GB*k+24; s.rect(gx2, gy, gx2+T*k, gy+GH*k); s.rect(gx2+T*k, gy, gx2+60*k, gy+T*k); s.dim((gx2, gy), (gx2+60*k, gy), -8, '60', angle=0)
    # gauge in use
    ux, uy = 185, 84; k = .25; s.text(170, 204, 'Checking the lean', 2.9, f='LB'); s.line((ux-22, uy), (ux+66, uy), 'vis'); ct_, st_ = math.cos(TH), math.sin(TH); E = lambda e, f: (ux+(e*ct_+f*st_)*k, uy+((S*st_)-e*st_+f*ct_)*k)
    s.poly([E(0, 445), E(0, 0), E(S, 0), E(S, 445)], 'vis'); c = E(S, 0); s.poly([(c[0]+a*k, uy+b*k) for a, b in G], 'vis', True); s.leader((c[0]+17, uy+50), (c[0]+30, uy+56), 'gauge on the', 2.4); [s.text(c[0]+31, uy+52.6-4*n_, q_, 2.4) for n_, q_ in enumerate(('floor, sloping', 'edge on the right', 'face of the leg.', 'Light gap at the', 'top below', '0.5 mm = 0.1°'))]
    # dummy tenons
    s.text(258, 232, 'G11 twin dummy tenons, from an ash offcut 30 x 30, waxed (1:1)', 2.9, f='LB'); k = 1.
    for n, (i, d) in enumerate(DUM.items()):
        x, y = 284+n*72, 197; g_ = GD_GRIP; s.line((x+g_, y), (x+g_, y+S)); s.line((x, y), (x+g_, y)); s.line((x, y+S), (x+g_, y+S)); ed = [0]
        for c in d['c']: s.poly([(x, y+c-d['T']/2), (x-d['L'], y+c-d['T']/2), (x-d['L'], y+c+d['T']/2), (x, y+c+d['T']/2)]); ed += [c-d['T']/2, c+d['T']/2]
        ed.append(S); [s.line((x, y+a_), (x, y+b_)) for a_, b_ in zip(ed[::2], ed[1::2])]; s.text(x+11, y+S/2+2, i, 2.6, 'c', f='LB'); s.text(x+11, y+S/2-2.5, f"for {d['rail']}", 2.3, 'c'); s.text(x+11, y+1.2, 'outer', 2., 'c')
        s.dim((x-d['L'], y), (x, y), -5, f"{d['L']:g}", h=2.3, angle=0, side=-1 if d['L'] < 12 else 0); s.dim((x, y), (x+g_, y), -5, f'{g_:g}', h=2.3, angle=0)
    s.table(258, 187, ['Goes into the mortises of', 'in', 'Tongues T x H x L', 'Centres from the outer face'], [(f"{d['rail']} ({i})", d['post'], d['size'], f"{d['c'][0]:g} and {d['c'][1]:g}") for i, d in DUM.items()], [38, 12, 44, 42], al='lccc', rh=4.8, h=2.2)
    s.para(258, 168.5, [f'Each tongue is {GD_T:g} mm thinner than its mortise, long edges chamfered. Two loose strips per joint also work. Push them in before stage 1 is clamped.', f'The clamp at {CLAMP_F:g} runs over both dummies. It needs at least {REACH_MIN:g} mm reach (parallel clamps with {REACH:g} mm). Then pull the dummies straight up after about 30 minutes, with the clamp on.', f'With a {REACH_SHORT:g} mm clamp they cannot come out. Then: after 45 minutes take off that one clamp, pull the dummies, clamp again.'], 144, 2.4, bullet='1')
    s.text(258, 139, 'Stage 2: clamps, all along the rails from left to right', 2.9, f='LB'); s.para(258, 133.5, ['Lower clamps: two on the outer clamp points of G07, in line with P05 and P06. They close the four seat level joints.', 'Middle clamp on G07: light, only until the seat faces close. The left seat rail P08 and the right one P09 are 65 mm apart in height, G07 covers both.', 'Top clamp: in line with P07, with two G08. The caul on P02 sits 65 mm below the post end.', 'No clamp at the feet: the closing jig holds them.', f'Force: {1.2*S*S/1000:.1f} kN per joint is enough (1.2 N/mm² on the 30 x 30 joint). That is a firm hand turn on a bar clamp, not full force. Stop when the shoulder is closed and small glue beads show all round.'], 144, 2.4, bullet='1')
    # stage 1: section along the clamp at the seat rail, dummies in place and pulled
    k = .3; bx, bz = 52, 16; Q = lambda y, z: (bx+y*k, bz+z*k); s.text(23, 62.5, f'Stage 1: the clamp over the dummy tenons, section at {CLAMP_F:g}, 3:10', 2.9, f='LB'); y1, y2 = FR, FR+S+SP
    rc = lambda a, b, c, d, st='vis', fill=None: s.rect(*Q(a, c), *Q(b, d), st, fill=fill); rc(0, BW, 0, T); rc(y1+S, y2, T, T+S); [s.sect([([Q(a, T), Q(a+S, T), Q(a+S, T+S), Q(a, T+S)], [])], 0, 0, 1, 45, 1.6) for a in (y1, y2)]; [rc(a, a+T+CORK, T, T+S, 'thin') for a in (y1-T-CORK, y2+S)]
    zb = T+REACH; rc(y1-T-CORK-34, y2+S+T+CORK+34, zb, zb+14, 'vis', .88); [rc(a, a+12, T, zb, 'vis', .88) for a in (y1-T-CORK-12, y2+S+T+CORK)]
    for i, a, sd in (('J03', y1, 1), ('J01', y2, -1)):
        d = DUM[i]; z0 = T+S; rc(a, a+S, z0, z0+GD_GRIP, 'vis', 1); rc(a, a+S, z0+d['L'], z0+d['L']+GD_GRIP, 'phantom'); e = Q(a+(S if sd > 0 else 0), z0+GD_GRIP/2); s.leader(e, (e[0]+sd*9, e[1]+2.5), f"{i}: needs {reach_needed(i):g} to come out", 2.3, True, al='l' if sd > 0 else 'r')
    xd = Q(BW, 0)[0]; s.dim((xd, Q(0, T)[1]), (xd, Q(0, zb)[1]), -9, f'{REACH:g}', angle=90, tol=f'(min. {REACH_MIN:g})'); s.text(Q(BW/2, 0)[0], Q(0, zb+3.5)[1], 'clamp bar', 2.3, 'c'); s.text(Q(BW/2, 0)[0], Q(0, T+S/2-4)[1], 'P08', 2.4, 'c', f='LB'); s.text(Q(BW/2, 0)[0], Q(0, T/2-4)[1], 'G01', 2.4, 'c', f='LB'); [s.text(Q(a+S/2, 0)[0], Q(0, T+S/2-4)[1], t_, 2.2, 'c', f='LB', bg=True) for a, t_ in ((y1, 'P01'), (y2, 'P03'))]; s.end()
    # sheet 4: cutting layout
    s = Sheet(D, title='Cutting layout and cut list', de='Zuschnittplan', scale='1:5.5', size='2 x 1000 x 500', mat=PLY, num='J95-04'); k = 1/5.5
    for i, sh in enumerate(NEST):
        ox, oy = 28+i*194, 178; s.text(ox, oy+SHEET[1]*k+4, f'Sheet {i+1}: {SHEET[0]:g} x {SHEET[1]:g} x 18', 2.9, f='LB'); s.rect(ox, oy, ox+SHEET[0]*k, oy+SHEET[1]*k, 'thin'); s.dim((ox, oy), (ox+SHEET[0]*k, oy), -7, f'{SHEET[0]:g}', angle=0)
        for kk, x, y, r in sh: Q = [(ox+a*k, oy+b*k) for a, b in nested(kk, x, y, r)]; s.poly(Q, 'vis', True); c = Polygon(Q).representative_point(); s.text(c.x, c.y-1, kk, 2.2 if kk in ('G08', 'G04') else 2.6, 'c', f='LB')
    s.table(23, 162, ['ID', 'Part', 'Benennung', 'Qty', 'Size, mm', 'Tolerance'], [(k_, v['name'], v['de'], v['qty'], f"{max(a[0] for a in v['poly']):g} x {max(a[1] for a in v['poly']):g} x 18", v['tol']) for k_, v in JP.items()]+[('G11', 'Twin dummy tenons', 'Dummyzapfen, doppelt', 2, f'30 x 30 x {GD_GRIP:g} + tongues', 'ash offcut, waxed, sheet J95-03')], [12, 44, 52, 10, 40, 112], al='lllcll', rh=5.2)
    s.para(300, 160, [f'Net area {area:.2f} m² in two pieces of {SHEET[0]:g} x {SHEET[1]:g} (1.0 m²). Smallest distance between parts {KERF:g} mm.', 'Only the edges with a tolerance need care: the ears and the body of G05, the front edges of G02, G03 and G04, the sloping edge of G09. A panel saw does the rest.', 'G05, the notches: CNC, or a table saw with a sled, both plates as one stack. Finish the inner corners with a hand saw.', 'Also needed: cork sheet 3 mm, about 0.12 m²; 8 screws 4 x 50 (G05 to G06) and 9 screws 4 x 30 (G02, G03, G04, G10); packing tape; wood glue.'], 104, 2.6, bullet='1'); s.end()
    return D.save()
def _uni(v):
    from drawings_lib import _unique
    return _unique(v)
def _iso():
    n = (.62, .42, 1.); l = math.sqrt(sum(a*a for a in n)); n = tuple(a/l for a in n); r = (n[2], 0, -n[0]); l = math.hypot(*r[::2]); return n, tuple(a/l for a in r)
def cutlist(area):
    rows = [dict(id=k, part=v['name'], teil=v['de'], qty=v['qty'], length_mm=round(max(a[0] for a in v['poly']), 2), width_mm=round(max(a[1] for a in v['poly']), 2), thickness_mm=T, material='birch plywood', shape='rectangle' if len(v['poly']) == 4 and k != 'G09' else 'see DXF', tolerance=v['tol'], purpose=v['use'], dxf=f'jigs/dxf/{k}.dxf') for k, v in JP.items()]
    for i, d in DUM.items(): rows.append(dict(id='G11', part=f'Twin dummy tenon for {i}', teil='Doppel-Dummyzapfen', qty=1, length_mm=GD_GRIP+d['L'], width_mm=S, thickness_mm=S, material='ash offcut 30 x 30, waxed', shape=f"two tongues {d['size'][4:]}, centres {d['c'][0]:g} and {d['c'][1]:g} from the outer face, long edges chamfered", tolerance='loose fit', purpose=f"keeps glue out of the open mortises for {d['rail']} in {d['post']} during stage 1; can be pulled under a clamp with at least {REACH_MIN:g} mm reach, not under a {REACH_SHORT:g} mm clamp", dxf=''))
    rows.append(dict(id='-', part='Cork sheet', teil='Korkplatte', qty=1, length_mm=500, width_mm=250, thickness_mm=CORK, material='cork', shape='cut to the cauls', tolerance='', purpose='face of all cauls', dxf=''))
    with open(f'{OUT}/cut_list.csv', 'w', newline='', encoding='utf-8-sig') as fh: w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    wb = Workbook(); ws = wb.active; ws.title = 'Jig cut list'; hd = ['ID', 'Part', 'Teil', 'Qty', 'Length, mm', 'Width, mm', 'Thickness, mm', 'Material', 'Shape', 'Tolerance', 'Purpose', 'DXF file']; ws.append(hd)
    for r in rows: ws.append(list(r.values()))
    for c in ws[1]: c.font = Font(name='Arial', size=9, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='2F3640'); c.alignment = Alignment(wrap_text=True, vertical='center')
    for r in ws.iter_rows(min_row=2):
        for c in r: c.font = Font(name='Arial', size=9); c.alignment = Alignment(wrap_text=not isinstance(c.value, (int, float)), vertical='top')
    for c, w in zip('ABCDEFGHIJKL', (6, 24, 28, 6, 10, 10, 11, 18, 22, 40, 50, 22)): ws.column_dimensions[c].width = w
    n = len(rows)+3; ws.cell(n, 1, f'Net plywood area {area:.3f} m². Order two pieces {SHEET[0]:g} x {SHEET[1]:g} x 18 mm (1.0 m²).').font = Font(name='Arial', size=9, italic=True)
    ws.freeze_panes = 'C2'; ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 8; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True; wb.save(f'{OUT}/cut_list.xlsx')
def main():
    os.makedirs(OUT, exist_ok=True); chair = cc.build(); area = check_nest(); r1 = step(); print(f'jig_assembly.step: {len(r1)} bodies written and read back'); res = verify(chair); [print('  ', k, v) for k, v in res.items()]; d = dxfs(); print(len(d), 'jig DXF files written and read back'); cutlist(area); print(f'net plywood area {area:.3f} m2')
    pr = drawings(chair, area); print('drawings: 4 sheets, layout check:', len(pr), 'overlaps'); [print('  ', p) for p in pr]
    json.dump(dict(theta_deg=cp.THETA, fit_with_chair=res, step=r1, dxf=d, plywood_net_m2=round(area, 3), layout_overlaps=pr), open(f'{OUT}/jig_verification.json', 'w'), indent=1)
if __name__ == '__main__': main()
