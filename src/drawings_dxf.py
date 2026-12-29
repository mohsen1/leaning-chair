"""DXF files, full scale 1:1, millimetres, AutoCAD R2010. One file per part with every machined face, plus a 1:1 marking template.
The other seat version is P12_even_board.dxf.
Version 3: every frame joint uses LOOSE TWIN TENONS (H02..H07) in blind twin mortises on BOTH posts and square rail ends;
posts P01..P04 have a 10.0 deg flat-cut floor-parallel foot bevel.
Layers: CUT outline of the finished face, MORTISE, TENON, HIDDEN, DIM, TEXT.  Read back and checked against the CNC table.
Run:  python src/drawings_dxf.py"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment as TA
import chair_params as cp, export_cad as ex, cnc_tables as ct
ROOT = ex.ROOT; OUT = f'{ROOT}/drawings/dxf'
LAYERS = dict(CUT=(7, 'CONTINUOUS', 35), MORTISE=(1, 'CONTINUOUS', 35), TENON=(5, 'CONTINUOUS', 35), HIDDEN=(8, 'DASHED', 18), DIM=(94, 'CONTINUOUS', 18), TEXT=(7, 'CONTINUOUS', 18))


def new():
    d = ezdxf.new('R2010', setup=True, units=4); d.header['$LTSCALE'] = .4; d.header['$MEASUREMENT'] = 1
    for n, (c, lt, w) in LAYERS.items(): l = d.layers.add(n, color=c, linetype=lt); l.dxf.lineweight = w
    s = d.dimstyles.duplicate_entry('EZDXF', 'SHOP'); s.dxf.dimtxt = 3.; s.dxf.dimasz = 2.5; s.dxf.dimexe = 1.; s.dxf.dimexo = 1.; s.dxf.dimgap = .8; s.dxf.dimdec = 2; s.dxf.dimzin = 8; s.dxf.dimscale = 1; s.dxf.dimlfac = 1; s.dxf.dimtad = 1; s.dxf.dimblk = ''; s.dxf.dimtih = 0; s.dxf.dimtoh = 0; s.dxf.dimtxsty = 'OpenSans'
    return d


def rect(m, x0, y0, x1, y1, layer): m.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs=dict(layer=layer))
def slot(m, cx, cy, long, w, layer, vertical=False):
    r = w/2; h = long/2-r; P = [(-h, -r, 0), (h, -r, 1), (h, r, 0), (-h, r, 1)]
    if vertical: P = [(r, -h, 0), (r, h, 1), (-r, h, 0), (-r, -h, 1)]
    m.add_lwpolyline([(cx+x, cy+y, b) for x, y, b in P], format='xyb', close=True, dxfattribs=dict(layer=layer))
def cross(m, x, y, a, b, layer='DIM'): m.add_line((x-a, y), (x+a, y), dxfattribs=dict(layer=layer)); m.add_line((x, y-b), (x, y+b), dxfattribs=dict(layer=layer))
def txt(m, s, x, y, h=3.5, al=TA.LEFT, rot=0): m.add_text(s, height=h, rotation=rot, dxfattribs=dict(layer='TEXT', style='OpenSans')).set_placement((x, y), align=al)
def dimh(m, x0, x1, y, yd, text='<>'): m.add_linear_dim(base=(x0, yd), p1=(x0, y), p2=(x1, y), dimstyle='SHOP', text=text, dxfattribs=dict(layer='DIM')).render()
def dimv(m, y0, y1, x, xd, text='<>'): m.add_linear_dim(base=(xd, y0), p1=(x, y0), p2=(x, y1), angle=90, dimstyle='SHOP', text=text, dxfattribs=dict(layer='DIM')).render()
f = lambda r, k: float(r[k]) if r[k] != '' else 0.


def member(pid, exp):
    """first-angle layout: main view = face at Y=30 (v = -Z); face at Z=30 (seen from below, v = Y) goes ABOVE it; end views on opposite sides.
    Posts show 10.0 deg flat-cut foot bevel on the view perpendicular to frame +e. Rails show blind twin end mortises on both end views."""
    R = ct.features(pid); d = new(); m = d.modelspace(); dt = ex.datum(pid); S = cp.S; L = dt['L']; post = pid <= 'P04'
    end_morts = [r for r in R if r['type'] == 'MORTISE' and abs(f(r, 'dir_X')) > .5]
    opp = dict(left='right', right='left', front='rear', rear='front', top='bottom', bottom='top')
    bev = cp.derived()['foot_bevel'] if (post and cp.FLAT_FEET) else 0.0
    e_loc = ex.dir_local((1, 0, 0), pid) if post else (0, 0, 0)
    txt(m, f"{pid}  {ex.NAME_EN[pid]} / {ex.NAME_DE[pid]}   scale 1:1   mm" + ('   (P10 and P11 are identical)' if pid in ('P10', 'P11') else ''), 0, 175, 6)
    views = [('Y', 0., lambda p: (p[0], -p[2]), opp[dt['faceY0']]), ('Z', 100., lambda p: (p[0], p[1]), opp[dt['faceZ0']])]
    for ax, off, prj, fname in views:
        ys = (off-S, off) if ax == 'Y' else (off, off+S)
        # Check if this view shows the 10 deg foot bevel in true profile (bevel varies along Z in Y-view, or along Y in Z-view)
        if bev and ((ax == 'Y' and abs(e_loc[2]) > .5) or (ax == 'Z' and abs(e_loc[1]) > .5)):
            # Foot short edge (x=bev) is on the +e side; long edge (x=0) is on the -e side
            s_bevel = (-e_loc[2] if ax == 'Y' else e_loc[1])   # +1 if +e is at ys[1], -1 if +e is at ys[0]
            x_lo = bev if s_bevel < 0 else 0.0; x_hi = bev if s_bevel > 0 else 0.0
            pts = [(x_lo, ys[0]), (L, ys[0]), (L, ys[1]), (x_hi, ys[1])]
            m.add_lwpolyline(pts, close=True, dxfattribs=dict(layer='CUT'))
            exp.setdefault('CUT', []).append((0., ys[0], L, ys[1]))
        else:
            rect(m, 0, ys[0], L, ys[1], 'CUT'); exp.setdefault('CUT', []).append((0, ys[0], L, ys[1]))
            if bev: m.add_line((bev, ys[0]), (bev, ys[1]), dxfattribs=dict(layer='HIDDEN'))
        txt(m, f"{fname} face, seen from outside. X = 0 at the {'foot datum (long edge)' if post else dt['endX0']+' end'}. " + (f"Upper edge = {dt['faceZ0']} face (Z = 0)" if ax == 'Y' else f"Lower edge = {dt['faceY0']} face (Y = 0)"), 0, ys[1]+26, 3.5); cross(m, 0, off, 6, 6)
        xs = [0]; hid = set(); P = ct.pairs(R)
        for r in R:
            t = r['type']; v = prj((f(r, 'X'), f(r, 'Y'), f(r, 'Z'))); x, y = v[0], v[1]+off; on = t in ('MORTISE', 'SLOT') and abs(f(r, 'dir_'+ax)) > .5
            if on:
                slot(m, x, y, f(r, 'long'), f(r, 'width'), 'MORTISE'); cross(m, x, y, 3, 1.5 if t == 'MORTISE' else 3); exp.setdefault('MORTISE', []).append((x, y, f(r, 'long'), f(r, 'width')))
                if t == 'SLOT': txt(m, f"{r['feature']} {r['joint']}  {f(r,'long'):g} x {f(r,'width'):g}, {f(r,'depth'):g} deep", x, ys[1]+7, 2.5, TA.CENTER); txt(m, f"centre {f(r,'Z' if ax == 'Y' else 'Y'):g} from the {dt['faceZ0' if ax == 'Y' else 'faceY0']} face", x, ys[1]+3, 2.5, TA.CENTER); xs.append(x)
            elif t in ('MORTISE', 'SLOT') and abs(f(r, 'dir_X')) > .5:
                # Rail-end mortises shown as hidden rectangles running inward from X=0 or X=L
                s = f(r, 'dir_X'); dp = f(r, 'depth'); w = f(r, 'long') if ax == 'Y' else f(r, 'width')
                q = (min(x, x+s*dp), y-w/2, max(x, x+s*dp), y+w/2)
                if tuple(round(c, 3) for c in q) not in hid: hid.add(tuple(round(c, 3) for c in q)); rect(m, *q, 'HIDDEN')
            elif t in ('MORTISE', 'SLOT'):
                s = -1 if ax == 'Y' and f(r, 'dir_Z') > 0 or ax == 'Z' and f(r, 'dir_Y') < 0 else 1; q = (x-f(r, 'long')/2, min(y, y+s*f(r, 'depth')), x+f(r, 'long')/2, max(y, y+s*f(r, 'depth')))
                if tuple(round(c, 3) for c in q) not in hid: hid.add(tuple(round(c, 3) for c in q)); rect(m, *q, 'HIDDEN')
        for a, b in P:
            va, vb = (prj((f(r, 'X'), f(r, 'Y'), f(r, 'Z'))) for r in (a, b)); x = va[0]
            if a['type'] == 'MORTISE' and abs(f(a, 'dir_'+ax)) > .5:
                xs.append(x); c = 'Z' if ax == 'Y' else 'Y'; txt(m, f"{a['pair']} {a['joint']}  2 x ({f(a,'long'):g} x {f(a,'width'):g}), {f(a,'depth'):g} deep", x, ys[1]+7, 2.5, TA.CENTER); txt(m, f"centres {f(a,c):g} and {f(b,c):g} from the {dt['faceZ0' if ax == 'Y' else 'faceY0']} face", x, ys[1]+3, 2.5, TA.CENTER)
        yd = ys[0]-10
        for x in sorted(xs[1:]): yd -= 0 if x == sorted(xs[1:])[0] else 7; dimh(m, 0, x, ys[0], yd)
        dimh(m, 0, L, ys[0], yd-(7 if len(xs) > 1 else 0)); dimv(m, ys[0], ys[1], L, L+14)
    # end views: foot end (posts) or both square rail ends with blind twin mortises (rails)
    ends = [(-1, 'foot end (10.0° bevel)' if post else 'left end (X = 0)')] + ([(1, 'right end (X = 340)')] if end_morts else [])
    for k, (s, nm) in enumerate(ends):
        ox = L+110. if k == 0 else -115.; oy = 0.
        rr = lambda p: (ox-s*(p[1]-S/2), oy-p[2])
        rect(m, ox-S/2, oy-S, ox+S/2, oy, 'CUT'); exp['CUT'].append((ox-S/2, oy-S, ox+S/2, oy)); txt(m, nm, ox, oy+4, 3, TA.CENTER)
        for a, b in ct.pairs(end_morts):
            # Left end (s=-1) has mortises entering in +X (dir_X > 0); right end (s=+1) enters in -X (dir_X < 0)
            if f(a, 'dir_X') != -s: continue
            C = [rr((0, f(r, 'Y'), f(r, 'Z'))) for r in (a, b)]; w, lg = f(a, 'width'), f(a, 'long')
            for c in C: slot(m, c[0], c[1], lg, w, 'MORTISE', True); exp.setdefault('MORTISE', []).append((c[0], c[1], w, lg)); m.add_line((c[0], c[1]-lg/2-1.5), (c[0], c[1]+lg/2+1.5), dxfattribs=dict(layer='DIM'))
            l_, r_ = sorted(C); dimh(m, l_[0], r_[0], oy-S, oy-S-8); dimh(m, *((ox-S/2, l_[0]) if s < 0 else (r_[0], ox+S/2)), oy-S, oy-S-16); dimv(m, l_[1]-lg/2, l_[1]+lg/2, ox+S/2, ox+S/2+9)
            txt(m, f"{a['pair']} {a['joint']}: 2 x ({w:g} x {lg:g}), {f(a,'depth'):g} deep, centres {f(a, 'centre_distance'):g} {ct.TOL['pair']}", ox, oy-S-29, 2.5, TA.CENTER)
        txt(m, f"{dt['faceY0']} face (Y = 0) is on the {'left' if s < 0 else 'right'}", ox, oy-S-24, 2.5, TA.CENTER)
    return d


def loose_tenons_dxf(exp):
    """1:1 DXF of the 6 milled ash loose twin tenon profiles (H02..H07)"""
    d = new(); m = d.modelspace(); txt(m, 'H02 to H07  Milled ash loose twin tenons (Version 3)   scale 1:1   mm   grain along length (X)', 0, 120, 5)
    x = 0.
    for pid, lt in ex.LT.items():
        L, H_, T_ = lt['L'], lt['H'], lt['T']
        rect(m, x, 0, x+L, H_, 'TENON'); exp.setdefault('TENON', []).append((x, 0, x+L, H_))
        slot(m, x+L/2, -24, H_, T_, 'TENON', False); exp['TENON'].append((x+L/2-H_/2, -24-T_/2, x+L/2+H_/2, -24+T_/2))
        dimh(m, x, x+L, H_, H_+8); dimv(m, 0, H_, x+L, x+L+8)
        txt(m, f"{pid} (type {lt['type']}, qty {lt['qty']}): {T_:.2f} x {H_:.2f} x {L:g}", x, H_+18, 2.6)
        txt(m, f"R{T_/2:.2f} full-radius edges, 0.8 tip chamfer", x, -36, 2.3)
        x += L + 40.
    return d


def seat_pts(form=None):
    d = cp.derived(seat=form); W = lambda e, g: ex.to_local((e, g, cp.SPAN/2-cp.SEAT_GAP), 'P12', seat=form); e0, e1 = cp.S/2, cp.S/2+cp.SPAN
    return [(p[0], p[2]) for p in (W(e0, d['seat_left'][0]), W(e1, d['seat_right'][0]), W(e1, d['seat_right'][1]), W(e0, d['seat_left'][1]))]


def seat(exp, form=None):
    form = form or cp.SEAT_FORM; R = ct.features('P12') if form == cp.SEAT_FORM else ct.seat_option(); d = new(); m = d.modelspace(); P = seat_pts(form); D = cp.SPAN-2*cp.SEAT_GAP; g = ct.seat_angles(form); mx = P[2][0]
    txt(m, f'P12  {ex.SEAT_EN[form]} / {ex.SEAT_DE[form]}   {ct.SEAT_NAME[form]}   scale 1:1   mm   grain runs left to right (X)', 0, 88, 6); txt(m, ct.SEAT_BOX+f' Drawing {ct.SEAT_SHEET[form]}', 0, 75, 6)
    m.add_lwpolyline(P, close=True, dxfattribs=dict(layer='CUT')); exp['CUT'] = [(min(p[0] for p in P), 0, max(p[0] for p in P), max(p[1] for p in P))]; cross(m, 0, 0, 6, 6)
    txt(m, f"front view, true profile. Corner angles: lower left {g['bottom_left']:.2f}°, lower right {g['bottom_right']:.2f}°, upper left {g['top_left']:.2f}°, upper right {g['top_right']:.2f}°", 0, 58, 3.5)
    dimh(m, P[0][0], P[1][0], 0, -14); dimh(m, 0, P[2][0], 0, -23); dimv(m, 0, P[3][1], 0, -16); dimv(m, 0, P[2][1], P[2][0], P[2][0]+14)
    slots = [r for r in R if r['type'] == 'SLOT']
    for r in slots:
        if f(r, 'Y') == max(f(q, 'Y') for q in slots):
            u = (f(r, 'dir_X'), f(r, 'dir_Z')); v = (-u[1], u[0]); w = f(r, 'width')/2; l = f(r, 'depth'); x, z = f(r, 'X'), f(r, 'Z'); m.add_lwpolyline([(x+v[0]*w, z+v[1]*w), (x+u[0]*l+v[0]*w, z+u[1]*l+v[1]*w), (x+u[0]*l-v[0]*w, z+u[1]*l-v[1]*w), (x-v[0]*w, z-v[1]*w)], close=True, dxfattribs=dict(layer='HIDDEN'))
    oy = -60-D/2; y0, y1 = oy-D/2, oy+D/2; rect(m, P[3][0], y0, P[2][0], y1, 'CUT'); exp['CUT'].append((P[3][0], y0, P[2][0], y1)); txt(m, f'view from above (front edge below). {D:g} = PAINTED depth (14 % MC table on sheet {ct.SEAT_SHEET[form]}). Leave seat ends BARE before assembly', 0, y1+4, 3.5)
    for x in (P[0][0], P[1][0]): m.add_line((x, y0), (x, y1), dxfattribs=dict(layer='HIDDEN'))
    m.add_line((-8, oy), (mx+8, oy), dxfattribs=dict(layer='DIM')); txt(m, 'MIDDLE of the depth, Y = 0: only reference for the slots', mx/2, oy+2, 3.5, TA.CENTER)
    for i, (w, q) in enumerate(ct.seat_depths()): txt(m, f"{w}, cut the bare wood to: "+', '.join(f'{c:.1f} at {k} %' for k, _, _, c in q), mx/2, oy-30-i*6, 3, TA.CENTER)
    for r in slots:
        u = f(r, 'dir_X'); l = f(r, 'depth')*u; rect(m, min(f(r, 'X'), f(r, 'X')+l), oy+f(r, 'Y')-f(r, 'long')/2, max(f(r, 'X'), f(r, 'X')+l), oy+f(r, 'Y')+f(r, 'long')/2, 'HIDDEN')
    dimh(m, P[3][0], P[2][0], y0, y0-12); dimv(m, y0, y1, P[2][0], P[2][0]+16, '<> painted')
    H = [math.dist(P[0], P[3]), math.dist(P[1], P[2])]
    for k, (nm, h) in enumerate(zip(('left end', 'right end'), H)):
        oy2 = y0-70-k*110; s = -1 if k == 0 else 1; X = lambda y: D/2+s*y; c = D/2
        rect(m, 0, oy2-h, D, oy2, 'CUT'); exp['CUT'].append((0, oy2-h, D, oy2)); txt(m, f"{nm}, seen square to the face. Upper edge = top arris. Front edge on {'right' if s < 0 else 'left'}. Measure slots from MIDDLE line", 0, oy2+10, 3.5); m.add_line((c, oy2+1.5), (c, oy2-h-6), dxfattribs=dict(layer='DIM'))
        yd = oy2-h-10
        for r in sorted((q for q in slots if q['face'] == nm), key=lambda q: X(f(q, 'Y'))):
            x = X(f(r, 'Y')); slot(m, x, oy2-cp.DOM_DOWN, f(r, 'long'), f(r, 'width'), 'MORTISE'); exp.setdefault('MORTISE', []).append((x, oy2-cp.DOM_DOWN, f(r, 'long'), f(r, 'width'))); cross(m, x, oy2-cp.DOM_DOWN, 3, 3); txt(m, f"{r['feature']}  {f(r,'long'):g} x {f(r,'width'):g}, {f(r,'depth'):g} deep", x, oy2+3, 2.5, TA.CENTER)
            if abs(x-c) > 1: dimh(m, min(x, c), max(x, c), oy2-h, yd)
        dimh(m, 0, D, oy2-h, yd-8, '<> painted'); dimv(m, oy2-cp.DOM_DOWN, oy2, D, D+9); dimv(m, oy2-h, oy2, D, D+18)
    return d


def template(exp, items=None):
    d = new(); m = d.modelspace(); rect(m, 0, 0, 420, 297, 'HIDDEN')
    for kind, a in items or template_items():
        if kind == 'rect': rect(m, *a)
        elif kind == 'slot': slot(m, *a)
        elif kind == 'poly': m.add_lwpolyline(a[0], close=True, dxfattribs=dict(layer=a[1]))
        elif kind == 'line': m.add_line(a[0], a[1], dxfattribs=dict(layer=a[2]))
        elif kind == 'text': txt(m, a[0], a[1], a[2], a[3], {'l': TA.LEFT, 'c': TA.CENTER, 'r': TA.RIGHT}[a[4]], a[5] if len(a) > 5 else 0)
    return d


def template_items(option=False):
    I = []; T = lambda s, x, y, h=3, al='l', rot=0: I.append(('text', (s, x, y, h, al, rot))); Ln = lambda a, b, l='DIM': I.append(('line', (a, b, l))); form = ex.ALT if option else cp.SEAT_FORM
    T('9.5° chair   1:1 marking template (Version 3: loose twin tenons + flat-cut feet)   print at 100 %, no scaling', 15, 283, 4.6); T('Check both 100 mm bars with a steel rule before use. Paper moves with humidity: use the template to mark and check; CNC tables are the reference.', 15, 277, 2.5)
    for i in range(11): Ln((300+i*10, 284), (300+i*10, 284+(4 if i % 5 == 0 else 2.5)))
    Ln((300, 284), (400, 284)); T('100 mm', 350, 279, 3, 'c')
    for i in range(11): Ln((12, 60+i*10), (12+(4 if i % 5 == 0 else 2.5), 60+i*10))
    Ln((12, 60), (12, 160)); T('100 mm', 10.5, 110, 3, 'c', 90)
    P = seat_pts(form); ox, oy = 25, 222; I.append(('poly', ([(ox+x, oy+y) for x, y in P], 'CUT'))); T(f'P12 seat, {ct.SEAT_NAME[form]}, front view, true profile (cut card template to check bevels)', 40, oy+17.5, 3); T(ct.SEAT_BOX+f" The other version is on {'page 1' if option else 'page 2 of the PDF'}.", 40, oy+11.5, 3); T('left', ox+4, oy+3, 2.6); T('right', ox+P[1][0]-3, oy+3, 2.6, 'r'); T('bottom face, flat', ox+150, oy+2.5, 2.6)
    g = ct.seat_angles(form); T(f"angles: lower left {g['bottom_left']:.2f}°   lower right {g['bottom_right']:.2f}°   upper left {g['top_left']:.2f}°   upper right {g['top_right']:.2f}°", ox, oy-6, 2.8)
    if option: T(f"Use this page only if you have chosen {ct.SEAT_NAME[form]} (sheet {ct.SEAT_SHEET[form]}). Slots, mortises and lean are identical: see page 1.", ox, oy-14, 3); return I
    ox, oy = 25, 172; mid = ox+cp.SPAN/2; I.append(('rect', (ox, oy, ox+cp.SPAN, oy+30, 'CUT'))); T(f"Seat end faces and side rails P08, P09: loose tenon slots. Upper edge = top arris. Strip length {cp.SPAN:g} = rail length.", ox, oy+33.5, 2.8)
    Ln((mid, oy-1.5), (mid, oy+31.5), 'CUT'); T('MIDDLE', mid+2, oy+25, 2.8); T('only reference for seat', mid+2, oy+4, 2.4)
    for q in cp.dominos()[:3]:
        x = mid+q['z']; y = oy+30-cp.DOM_DOWN; I.append(('slot', (x, y, cp.DOM_W, cp.DOM_T, 'MORTISE')))
        if not q['glued']: I.append(('slot', (x, y, cp.DOM_W+cp.DOM_SLOT_EXTRA, cp.DOM_T+cp.DOM_SLIDE_T_CLEAR, 'HIDDEN')))
        (Ln((x, oy-1.5), (x, oy+31.5)) if q['z'] else None); T('glued both sides' if q['glued'] else 'rail slot 30 x 8.3 (dashed), dry', x, oy-5.2, 2.3, 'c')
    Ln((ox-3, oy+30-cp.DOM_DOWN), (ox+cp.SPAN+3, oy+30-cp.DOM_DOWN)); T('Seat: align on MIDDLE of seat depth. Cut bare wood to the 14 % MC table (sheet C95-14). Leave seat ends completely bare before assembly.', ox, oy-10, 2.7, 'l')
    # post mortise faces
    seen = {}
    for p in ('P01', 'P02', 'P03', 'P04'):
        for a, b in ct.pairs(ct.features(p)):
            ax = ct.across(a); left = ax == 'Z'; hand = '' if abs(a['wall_outer']-a['wall_inner']) < .01 else 'L' if left else 'R'; seen.setdefault((-a['long'], a['width'], a[ax], b[ax], hand, 'open leg end' in a['note']), []).append((p, a['pair'], a['joint'], a['depth']))
    x = 32; y0 = 60
    for (lg, w, ca, cb, hand, top), who in sorted(seen.items()):
        lg = -lg; I.append(('rect', (x, y0, x+30, y0+70, 'CUT'))); lo_ = cp.JOINT_TYPES['B' if top else 'A']['LO']; zc = y0+70-(cp.S-lo_-lg)-lg/2 if top else y0+35
        for c in (ca, cb): cx = x+(cp.S-c if hand == 'R' else c); I.append(('slot', (cx, zc, lg, w, 'MORTISE', True))); Ln((cx, y0-3), (cx, y0+73))
        Ln((x-3, zc), (x+33, zc))
        for q in [zc-lg/2-lo_]+([] if top else [zc-lg/2-lo_+cp.S]): Ln((x-2, q), (x+32, q), 'HIDDEN')
        T(f"2 x ({lg:g} x {w:g})", x+15, y0+80, 3, 'c'); T('open leg end' if top else 'along leg', x+15, y0+75.4, 2.4, 'c')
        T(f"centres {ca:g} / {cb:g} from outer", x+15, y0-6.6, 2.2, 'c')
        for i, q in enumerate(who): T(f"{q[0]} {q[1]} {q[2]}, {q[3]:g} deep", x+15, y0-10.6-i*3.4, 2.3, 'c')
        T('outer face', x-1.5 if hand != 'R' else x+33.5, y0+12, 2.4, 'c', 90) if hand else None; x += 60
    T('Post mortise faces (seen from outside, top up). Every joint uses 2 milled ash loose tenons (H02..H07).', 32, y0+87, 2.8)
    # rail end mortise faces
    x0 = 286; seen = {}
    for p in ('P05', 'P06', 'P07', 'P08', 'P09', 'P10', 'P11'):
        for a, b in ct.pairs(ct.features(p)):
            if abs(a['dir_X']) < .5: continue
            hand = '' if abs(a['wall_outer']-a['wall_inner']) < .01 else 'L' if a['dir_X'] > 0 else 'R'
            seen.setdefault((-a['long'], a['width'], a['Y'], b['Y'], a['Z'], hand), []).append(f"{p} {a['pair']}")
    for k, ((lg, w, ca, cb, zz, hand), who) in enumerate(sorted(seen.items(), key=lambda q: (q[0][0], -q[0][1]))):
        x = x0+(k % 2)*48; y = 112-(k//2)*58; I.append(('rect', (x, y, x+30, y+30, 'CUT')))
        for c in (ca, cb): I.append(('slot', (x+(cp.S-c if hand == 'R' else c), y+30-zz, -lg, w, 'MORTISE', True)))
        T(f"2 x ({-lg:g} x {w:g})", x+15, y+32, 2.8, 'c')
        T('outer face', x-1.5 if hand == 'L' else x+33, y+15, 2.3, 'c', 90) if hand else None
        for i in range(0, len(who), 3): T(', '.join(who[i:i+3]), x+15, y-4-i*1.15, 2.3, 'c')
    T('Rail end mortises (27 deep), top up', x0, 60+91.5, 2.8)
    a = math.radians(cp.THETA); bx, by = 388, 58; h = 78; I.append(('poly', ([(bx, by), (bx+12, by), (bx+12+h*math.tan(a), by+h), (bx, by+h)], 'CUT'))); T(f"lean & foot {cp.THETA:.1f}°", bx+7, by+18, 2.8, 'l', 90); T('floor', bx+8, by-4.5, 2.4, 'c'); I.append(('line', ((bx-4, by), (bx+24, by), 'DIM')))
    return I


def verify(path, exp):
    d = ezdxf.readfile(path); a = d.audit(); assert not a.errors, a.errors; m = d.modelspace(); res = dict(file=os.path.relpath(path, ROOT), version=d.dxfversion, units=d.units, entities=len(m), layers=sorted({e.dxf.layer for e in m})); bad = 0; n = 0
    ext = lambda es: (lambda b: (b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y))(bbox.extents(es, fast=False))
    for layer in ('CUT', 'TENON'):
        have = [ext([e]) for e in m.query(f'LWPOLYLINE[layer=="{layer}"]')]
        for w in exp.get(layer, []): n += 1; e = min(max(abs(p-q) for p, q in zip(h, w)) for h in have); bad = max(bad, e)
    have = [ext([e]) for e in m.query('LWPOLYLINE[layer=="MORTISE"]')]
    for x, y, l, w in exp.get('MORTISE', []): n += 1; bad = max(bad, min(max(abs(p-q) for p, q in zip(h, (x-l/2, y-w/2, x+l/2, y+w/2))) for h in have))
    cut_es = list(m.query('LWPOLYLINE[layer=="CUT"]')) or list(m.query('LWPOLYLINE[layer=="TENON"]'))
    b = ext(cut_es); res.update(outlines_checked=n, largest_error_mm=round(bad, 5), cut_extents_mm=[round(v, 3) for v in b], errors=len(a.errors), ok=bad < 2e-3); assert res['ok'], res; return res


def main():
    os.makedirs(OUT, exist_ok=True); out = []
    for pid in ex.PARTS:
        e = {}; d = seat(e) if pid == 'P12' else member(pid, e); p = f'{OUT}/{pid}.dxf'; d.saveas(p); out.append(verify(p, e)); print(out[-1])
    e = {}; d = loose_tenons_dxf(e); p = f'{OUT}/loose_tenons_H02_H07.dxf'; d.saveas(p); out.append(verify(p, e)); print(out[-1])
    e = {}; d = seat(e, ex.ALT); p = f'{OUT}/{ex.ALT_FILE}.dxf'; d.saveas(p); out.append(verify(p, e)); print(out[-1])
    e = {}; d = template(e); p = f'{OUT}/marking_template_A3.dxf'; d.saveas(p); out.append(verify(p, e)); json.dump(out, open(f'{OUT}/dxf_verification.json', 'w'), indent=1); print(len(out), 'DXF files written and read back')


if __name__ == '__main__': main()
