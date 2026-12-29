"""Workshop drawings of the chair: one PDF, A3 landscape, first-angle projection. All geometry comes from the CAD solids and the CNC table.
Run:  python src/drawings.py            writes drawings/chair_drawings.pdf and drawings/marking_template_A3.pdf"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
import chair_params as cp, chair_cad as cc, export_cad as ex, cnc_tables as ct, drawings_dxf as dx, bom
from drawings_lib import *
MAT = 'ash (US white or Eur.)'; BaseSheet = Sheet
def Sheet(doc, **tb): tb.setdefault('mat', MAT); return BaseSheet(doc, **tb)
ROOT = ex.ROOT; S = cp.S; DV = cp.derived(); STEP_MM = DV['h']; T = ct.TOL
g2 = lambda v, n=2: f'{v:.{n}f}'.rstrip('0').rstrip('.')
FACE_DE = dict(left='links', right='rechts', front='vorne', rear='hinten', top='oben', bottom='unten')
OPP = dict(left='right', right='left', front='rear', rear='front', top='bottom', bottom='top')
PARTS = cc.build(None, True, False)      # sharp arrises: cleaner lines. The 1 mm round is a note
LOCAL = {p: ex.local_shape(p, parts=PARTS) for p in ex.PARTS+['H01']}
FRAME = {k: ex.solid(w) for k, w in PARTS.items()}
WORLD = {k: v.moved(cc.frame_to_cad()) for k, v in FRAME.items()}
F = {p: ct.features(p) for p in ex.PARTS+['H01']}; fl = lambda r, k: float(r[k]) if r[k] != '' else 0.
ALT_NO = ct.SEAT_SHEET[ex.ALT][4:]      # '14E': sheet of the seat version that the main files do not show
SECT = lambda i: 'DEFGHJ'[i]       # not A, B, C: those are the datum faces
LEFT_RIGHT = 'to the right as seen from the front, which is the LEFT of the person sitting on it'
def chain(s, edges, y, scale, texts, vertical=False, h=2.4, bg=False):
    """chain dimension through several edges, all on one line. horizontal: y = dimension line; vertical: y = x of the dimension line"""
    for (a, b), t in zip(zip(edges, edges[1:]), texts):
        P, Q = ((a, y), (b, y)) if not vertical else ((y, a), (y, b)); s.dim(P, Q, 0, t, h=h, angle=0 if not vertical else 90, ext=False, bg=bg)
def cuts_note(M):
    ws = sorted({r['width'] for r in M}, reverse=True); f5 = [r['pair'] for r in M if r['width'] == 5 and r['feature'].endswith('a')]
    return f"Mortise cutters: {' and '.join(f'{w:g} mm' for w in ws)} upcut spiral{' (5 mm for '+', '.join(f5)+')' if len(ws) > 1 else ''}, cutting length at least {ct.CLEN:g}. Ramp in, depth steps of at most half the cutter diameter, lift out after each step to clear the chips. Cut both mortises of a pair in one set-up: centre distance {T['pair']}."

def notes_member(s, y, pid, extra=(), ytab=46.):
    d = ex.datum(pid); post = pid <= 'P04'
    N = [f"A = {d['faceY0']} face, B = {d['faceZ0']} face: reference faces (the outer faces of the chair). C = {'foot end' if post else d['endX0']+' shoulder'}: X = 0. Mark A and B on the wood before the first cut and run them against the fence and the table.",
         "Cut the mortises first, then fit the tenons to them." if not post else "Straight grain, no knots within 40 mm of a mortise, slope of grain 1:20 or better.",
         f"Round the free arrises R{cp.ARRIS:g} before painting. Stop at every joint line: it stays sharp and closed."]
    N += list(extra); h = 2.4
    def height(t, w):      # height of a wrapped paragraph
        n = 1; cur = ''
        for wd in t.split():
            if s.tw((cur+' '+wd).strip(), h) <= w-3.6: cur = (cur+' '+wd).strip()
            else: n += 1; cur = wd
        return n*h*1.65+h*.35
    k = 0; q = y
    while k < len(N) and q-height(N[k], 198)+h*1.3 > ytab+1.5: q -= height(N[k], 198); k += 1      # fill the left column first, the title block limits the right one
    s.para(23, y, N[:k], 198, h, bullet='1'); s.para(233, y, N[k:], 172, h, bullet='1', start=k+1)

def post_sheet(doc, pid):
    R = F[pid]; d = ex.datum(pid); L = d['L']; sc = .4 if L > 600 else .5; fy, fz = OPP[d['faceY0']], OPP[d['faceZ0']]
    s = Sheet(doc, title=f'{pid}  {ex.NAME_EN[pid]}', de=ex.NAME_DE[pid], part=pid, scale=f"1:{1/sc:g}  (sections 2:1)", size=f'{S:g} x {S:g} x {L:g}'); x0 = 48 if L > 600 else 62; yM, yB = (220, 251) if L > 600 else (217, 246)
    M = [r for r in R if r['type'] == 'MORTISE']; sh = LOCAL[pid]
    s.view([sh], (0, 1, 0), (1, 0, 0), x0, yM, sc, True, pid); s.view([sh], (0, 0, 1), (1, 0, 0), x0, yB, sc, True, pid)          # main: Z=0 edge at yM ; above: Y=0 edge at yB
    xe = x0+L*sc+22; s.view([sh], (-1, 0, 0), (0, 1, 0), xe, yM, sc, False, pid); s.text(xe+S*sc/2, yM+3, 'foot end', 2.4, 'c')
    s.text(x0+24, yM+4, f"{fy} face ({FACE_DE[fy]}), main view", 2.6, f='LB'); s.text(x0+L*sc+6, yB+S*sc-3, f"{fz} face", 2.6, f='LB'); s.text(x0+L*sc+6, yB+S*sc-7.2, f"({FACE_DE[fz]})", 2.6, f='LB'); s.text(x0+L*sc+6, yB+S*sc-11.4, 'seen from below', 2.4); s.text(x0+L*sc+6, yB+S*sc-15.2, '(first angle: above)', 2.4)
    s.datum((x0+16, yM), (0, 1), 'B'); s.datum((x0+16, yB), (0, -1), 'A'); s.datum((x0, yM-S*sc/2), (-1, 0), 'C')
    s.grain((x0+L*sc*.5-26, yM-S*sc/2), (x0+L*sc*.5+2, yM-S*sc/2)) if not any(abs(fl(r, 'X')*sc-(L*sc*.5-12)) < 22 for r in M if abs(r['dir_Y']) > .5) else s.grain((x0+22, yM-S*sc/2), (x0+50, yM-S*sc/2))
    PR = ct.pairs(M); on = lambda ax: sorted((p for p in PR if abs(p[0]['dir_'+ax]) > .5), key=lambda p: p[0]['X'])
    a = on('Y'); s.run(x0, yM-S*sc, [p[0]['X'] for p in a]+[L], yM-S*sc-9, sc, [f"{g2(p[0]['X'])}  {p[0]['pair']}" for p in a]+[f"{L:g} {T['post_len']}"])
    b = on('Z'); s.run(x0, yB+S*sc, [p[0]['X'] for p in b]+[L], yB+S*sc+4, sc, [f"{g2(p[0]['X'])}  {p[0]['pair']}" for p in b]+[f'{L:g}'], down=False)
    for p in a+b: # centre marks
        for r in p: v = (x0+r['X']*sc, yM-r['Z']*sc) if p in a else (x0+r['X']*sc, yB+r['Y']*sc); s.line((v[0]-7, v[1]), (v[0]+7, v[1]), 'cen', False)
        s.line((v[0], (yM-S*sc if p in a else yB)+2), (v[0], (yM if p in a else yB+S*sc)-2), 'cen', False)
    stations = sorted({r['X'] for r in M}); n = len(stations); pitch = 93; xs0 = 40 if n == 4 else 60; y1 = 156; k2 = 2.
    for i, X in enumerate(stations):
        q = SECT(i); xx = x0+X*sc; s.line((xx, yM+4.5), (xx, yM+1), 'sec'); s.line((xx, yM-S*sc-1), (xx, yM-S*sc-3.2), 'sec'); s.arrow((xx+4, yM+3.6), (1, 0), 2.4); s.line((xx, yM+3.6), (xx+3, yM+3.6), 'dim'); s.text(xx+1, yM+5.2, q, 2.8, 'l', f='LB')
        ox = xs0+i*pitch; s.text(ox+30, y1+13, f'{q}-{q}   X = {g2(X)}   2:1', 3, 'c', f='LB'); s.sect(section(sh, (X, 0, 0), (-1, 0, 0), (0, 1, 0)), ox, y1, k2)
        s.datum((ox, y1-50), (-1, 0), 'A'); s.datum((ox+8, y1), (0, 1), 'B')
        for ra, rb in PR:
            if ra['X'] != X: continue
            w, dp, ax = ra['width'], ra['depth'], ct.across(ra); c1, c2 = ra[ax], rb[ax]; nm = f"{ra['pair']} {ra['joint']}"; ed = [0, c1-w/2, c1+w/2, c2-w/2, c2+w/2, S]; tx = [g2(q_-p_) for p_, q_ in zip(ed, ed[1:])]
            if ax == 'Y':    # opens at the bottom of the section
                yb = y1-S*k2; [s.line((ox+e*k2, yb-1), (ox+e*k2, yb-(15.7 if e == 0 else 8.2)), 'dim') for e in ed]; chain(s, [ox+e*k2 for e in ed], yb-7, k2, tx)
                s.dim((ox, yb), (ox+c1*k2, yb), -14.5, g2(c1), h=2.4, angle=0, ext=False); s.dim((ox+c1*k2, yb), (ox+c2*k2, yb), -14.5, f"{g2(c2-c1)} {T['pair']}", h=2.4, angle=0, ext=False); [(s.line((ox+c*k2, yb-2), (ox+c*k2, yb+dp*k2+3), 'cen', False), s.line((ox+c*k2, yb-8.5), (ox+c*k2, yb-15.7), 'dim')) for c in (c1, c2)]
                s.dim((ox+(c1-w/2)*k2, yb), (ox+(c1-w/2)*k2, yb+dp*k2), (c1-w/2)*k2+11, g2(dp), h=2.5, angle=90); s.text(ox+S*k2+2, yb-6.2, nm, 2.5, 'l', f='LB')
                [s.text(ox+c*k2, yb+dp*k2*.42-1.2, t_, 2.5, 'c', f='LB', bg=True) for c, t_ in ((c1, 'a'), (c2, 'b'))]
            else:                        # opens on the right, across along -Z
                xr = ox+S*k2; [s.line((xr+1, y1-e*k2), (xr+(15.7 if e == 0 else 8.2), y1-e*k2), 'dim') for e in ed]; chain(s, [y1-e*k2 for e in ed], xr+7, k2, tx, True)
                s.dim((xr, y1-c1*k2), (xr, y1), -14.5, g2(c1), h=2.4, angle=90, ext=False); s.dim((xr, y1-c2*k2), (xr, y1-c1*k2), -14.5, f"{g2(c2-c1)} {T['pair']}", h=2.4, angle=90, ext=False); [(s.line((xr-dp*k2-3, y1-c*k2), (xr+2, y1-c*k2), 'cen', False), s.line((xr+8.5, y1-c*k2), (xr+15.7, y1-c*k2), 'dim')) for c in (c1, c2)]
                s.dim((xr-dp*k2, y1-(c1-w/2)*k2), (xr, y1-(c1-w/2)*k2), (c1-w/2)*k2+6, g2(dp), h=2.5, angle=0); s.text(xr+2, y1+3.4, nm, 2.5, 'l', f='LB')
                [s.text(xr-dp*k2*.42, y1-c*k2-1.2, t_, 2.5, 'c', f='LB', bg=True) for c, t_ in ((c1, 'a'), (c2, 'b'))]
    rows = [[p['pair']+' a, b', p['joint'], p['joint_type'], p['face'].replace(' face', ''), g2(p['X']), f"{ct.across(p)} {g2(p[ct.across(p)])} / {g2(q_[ct.across(p)])}", f"{g2(p['centre_distance'])} {T['pair']}", f"{g2(p['long'])} {T['m_l']}", f"{g2(p['width'])} {T['m_w']}", f"{g2(p['depth'])} {T['m_d']}", f"{p['width']:g} mm", p['mates_with'][:-1]] for p, q_ in PR]
    yt_top = 13+4.4*len(rows)+8.6; s.table(23, yt_top, ['No.', 'Joint', 'Type', 'Face', f"X centre\n{T['m_pos']}", f"Centres a / b\n{T['m_face']}", 'Centre\ndistance', 'Long\n(along X)', 'Width of\neach mortise', 'Depth', 'Cutter', 'Takes'], rows, [15, 10, 9, 11, 16, 21, 18, 17, 22, 19, 12, 14], rh=4.4, hh=8.6, h=2.2)
    ex_ = []
    if any('open leg end' in r['note'] for r in M): ex_.append(f"Open leg end: only {S-cp.JOINT_TYPES['B']['LO']-cp.JOINT_TYPES['B']['TH']:.0f} mm of wood stays above the {cp.JOINT_TYPES['B']['TH']:g} mm high mortises. Leave the blank 20 to 30 mm too long at the top, cut the mortise, then cut to length.")
    ex_.insert(0, cuts_note(M)); sp = [p for p, _ in PR if p['op'] == 25]
    for p in sp: l = next(q_ for q_, _ in PR if q_['op'] == 20 and abs(q_['X']-p['X']) < 1); ex_.append(f"{l['pair']} and {p['pair']} meet inside this post: the short pair {p['pair']} ends where the long pair {l['pair']} runs past, with no wood between them. Cut {l['pair']} first, then {p['pair']}. {l['pair']} sits {cp.JOINT_TYPES[l['joint_type']]['OFF']:g} mm off centre, towards the outer face.".replace('this post', 'this post' if pid <= 'P02' else 'this leg'))
    if pid == 'P02': ex_.append('Both ends are visible. Finish the top end like the foot, with R1 arrises.')
    notes_member(s, 71.5, pid, ex_, yt_top); s.end()

def rail_sheet(doc, pid):
    both = pid == 'P10'; R = F[pid]; d = ex.datum(pid); L = d['L']; sc = .5; sh = LOCAL[pid]; ten = [r for r in R if r['type'] == 'TENON']; sl = sorted((r for r in R if r['type'] == 'SLOT'), key=lambda r: r['X']); fy, fz = OPP[d['faceY0']], OPP[d['faceZ0']]
    PT = {q[0]['pair']: q for q in ct.pairs(ten)}; t1, t2 = PT['T1'][0], PT['T2'][0]; tot = L+t1['depth']+t2['depth']
    s = Sheet(doc, title='P10, P11  Low stretchers, left and right' if both else f'{pid}  {ex.NAME_EN[pid]}', de='Stege unten links und rechts, baugleich' if both else ex.NAME_DE[pid], part='P10 + P11' if both else pid, qty='2 (identical)' if both else '1', scale='1:2  (details 2:1)', size=f'{S:g} x {S:g} x {tot:g}')
    x0 = 105; yM = 221; yB = 255
    s.view([sh], (0, 1, 0), (1, 0, 0), x0, yM, sc, True, pid); s.view([sh], (0, 0, 1), (1, 0, 0), x0, yB, sc, True, pid)
    xl = x0+(L+t2['depth'])*sc+42; s.view([sh], (-1, 0, 0), (0, 1, 0), xl, yM, sc, False, pid); s.text(xl+7.5, yM+4, 'from the left', 2.4, 'c')
    xr = x0-t1['depth']*sc-50; s.view([sh], (1, 0, 0), (0, -1, 0), xr+S*sc, yM, sc, False, pid); s.text(xr+7.5, yM+4, 'from the right', 2.4, 'c')
    s.text(x0+L*sc, yM+7.5, f"{fy} face ({FACE_DE[fy]}), main view: top face up" , 2.6, 'r', f='LB'); s.text(x0, yB+S*sc+4, f"{fz} face ({FACE_DE[fz]}), seen from below: first angle, so it stands above", 2.6, f='LB')
    s.datum((x0+16, yM), (0, 1), 'B'); s.datum((x0+16, yB), (0, -1), 'A'); s.leader((x0, yM-1.5), (x0-9, yM+8), 'C: X = 0', al='r'); s.grain((x0+L*sc*.5-(14 if not sl else 40), yM-S*sc/2+(0 if not sl else -4.2)), (x0+L*sc*.5+(14 if not sl else -12), yM-S*sc/2+(0 if not sl else -4.2)))
    yb = yM-S*sc
    if sl: s.run(x0, yb, [r['X'] for r in sl], yb-8, sc, [f"{g2(r['X'])}  {r['feature']}" for r in sl], zero=False)
    yd = 8 if not sl else 28.5; s.dim((x0, yb), (x0+L*sc, yb), -yd, f'{L:g}', tol=T['shoulder']+', shoulder to shoulder', angle=0); s.dim((x0-t1['depth']*sc, yb+4), (x0, yb), -yd-0., g2(t1['depth']), angle=0, side=-1); s.dim((x0+L*sc, yb), (x0+(L+t2['depth'])*sc, yb+4), -yd, g2(t2['depth']), angle=0, side=1); s.dim((x0-t1['depth']*sc, yb), (x0+(L+t2['depth'])*sc, yb), -yd-8, f'({tot:g})', angle=0)
    for r in sl: v = (x0+r['X']*sc, yM-r['Z']*sc); s.line((v[0], v[1]-3), (v[0], v[1]+3), 'cen', False); s.line((v[0]-9, v[1]), (v[0]+9, v[1]), 'cen', False)
    # details at 2:1
    k2 = 2.; y1 = 151
    cells = [('plan', t1), ('end', t1), ('end', t2), ('plan', t2)] if not sl else [('end', t1), ('slot', sl[1]), ('slot', sl[0]), ('end', t2)]
    for i, (kind, r) in enumerate(cells):
        ox = 40+i*95; left = r['dir_X'] < 0; sgn = 1 if left else -1
        if kind == 'end':
            # seen from outside along X: left end has Y to the right, right end has Y to the left
            Y = lambda y: ox+(y if left else S-y)*k2; yb2 = y1-S*k2; s.rect(ox, yb2, ox+S*k2, y1); q = PT[r['pair']]; w, lg = r['width'], r['long']; z = y1-r['Z']*k2; rr = w/2*k2; h2 = lg/2*k2-rr; C = [t_['Y'] for t_ in q]
            for t_, c in zip('ab', C):
                c = Y(c); P = [(c+rr*math.cos(a), z+h2+rr*math.sin(a)) for a in [math.pi*j/24 for j in range(25)]]+[(c+rr*math.cos(a), z-h2+rr*math.sin(a)) for a in [math.pi+math.pi*j/24 for j in range(25)]]; s.hatch(P, (), 45, 1.8); s.poly(P, 'sec', True); s.text(c, z-1.2, t_, 2.5, 'c', f='LB', bg=True)
                s.line((c, yb2-8.5), (c, yb2-15.7), 'dim')
            s.text(ox+30, y1+13, f"{r['pair']} a and b, end view   2:1", 3, 'c', f='LB'); s.datum((ox if left else ox+60, y1-52), (-sgn, 0), 'A'); s.datum((ox+8, y1), (0, 1), 'B'); xd = ox+60 if left else ox
            ed = [0, C[0]-w/2, C[0]+w/2, C[1]-w/2, C[1]+w/2, S]; pe = sorted((Y(e), e) for e in ed); chain(s, [x_ for x_, _ in pe], yb2-7, k2, [g2(abs(n_[1]-m_[1])) for m_, n_ in zip(pe, pe[1:])], h=2.2)
            [s.line((x_, yb2-1), (x_, yb2-(15.7 if e_ == 0 else 8.2)), 'dim') for x_, e_ in pe]
            u1, u2 = sorted((Y(C[0]), Y(C[1]))); s.dim((u1, yb2), (u2, yb2), -14.5, f"{g2(r['centre_distance'])} {T['pair']}", h=2.4, angle=0, ext=False); u1, u2 = sorted((Y(0), Y(C[0]))); s.dim((u1, yb2), (u2, yb2), -14.5, f"{g2(C[0])} {T['t_off']}", h=2.4, angle=0, ext=False)
            e = 1 if left else -1; cn = Y(C[1]); s.dim((cn, z-h2-rr), (cn, z+h2+rr), -e*(abs(xd-cn)+8), f'{g2(lg)} {T["t_w"]}', h=2.5, angle=90); s.dim((xd, z+h2+rr), (xd, y1), -e*8, g2(r['Z']-lg/2), h=2.5, angle=90, side=1)
        if kind == 'plan':
            # seen from below, outer face A at the lower edge: both tenons and the slot between them
            Lc = 14.; dp, w, ch = r['depth'], r['width'], .8; q = PT[r['pair']]; yb2 = y1-S*k2; bx = ox+(dp*k2 if left else 0)-6 if left else ox+4; X = (lambda x: bx+x*k2) if left else (lambda x: bx+Lc*k2-x*k2); Yv = lambda y: yb2+y*k2
            s.line((X(0), y1), (X(Lc), y1)); s.line((X(0), yb2), (X(Lc), yb2)); s.poly([(X(Lc), y1+1.5), (X(Lc), y1-26), (X(Lc)+1.6, y1-28), (X(Lc)-1.6, y1-32), (X(Lc), y1-34), (X(Lc), yb2-1.5)], 'dim'); cuts = [0]
            for t_, k_ in zip('ab', q):
                u, v = Yv(k_['Y']-w/2), Yv(k_['Y']+w/2); s.poly([(X(0), u), (X(-dp+ch), u), (X(-dp), u+ch*k2), (X(-dp), v-ch*k2), (X(-dp+ch), v), (X(0), v)]); s.text((X(-dp)+X(0))/2, (u+v)/2-1.2, f'{t_}   {g2(w)}', 2.4, 'c'); cuts += [k_['Y']-w/2, k_['Y']+w/2]
            cuts.append(S); [s.line((X(0), Yv(a)), (X(0), Yv(b))) for a, b in zip(cuts[::2], cuts[1::2])]; mid = (q[0]['Y']+q[1]['Y'])/2
            s.text((X(-dp)+X(0))/2, Yv(mid)-1.2, f"slot {g2(r['between'])}", 2.4, 'c'); [s.text((X(-dp)+X(0))/2, Yv(cuts[1])-5.2-3.7*i, q_, 2.3, 'c') for i, q_ in enumerate(('tips 0.8 x 45°',) if dp > 15 else ('tips', '0.8 x 45°'))]; s.text((X(0)+X(-dp)+2*X(Lc))/4, y1+13, f"{r['pair']}, seen from below   2:1", 3, 'c', f='LB')
            a, b = sorted((X(-dp), X(0))); s.dim((a, Yv(cuts[1])), (b, Yv(0)), -(Yv(cuts[1])-yb2)-7, f'{g2(dp)} {T["t_l"]}', h=2.5, angle=0); s.datum(((X(0)+X(Lc))/2, yb2), (0, -1), 'A')
            s.text((X(0)+X(Lc))/2, y1-S*k2/2+14, 'shoulder', 2.3, 'c'); s.text((X(0)+X(Lc))/2, y1-S*k2/2+10.4, 'square', 2.3, 'c'); s.text((X(0)+X(Lc))/2, y1-S*k2/2+6.8, '0.05 / 30', 2.3, 'c')
        if kind == 'slot':
            X_ = r['X']; s.sect(section(sh, (X_, 0, 0), (-1, 0, 0), (0, 1, 0)), ox, y1, k2); lab = 'glued slot' if 'glued' in r['note'] else 'dry slots'; nm = r['feature'] if 'glued' in r['note'] else f"{sl[0]['feature']}, {sl[2]['feature']}"; s.text(ox+30, y1+13, f"{nm}, {lab}   2:1", 3, 'c', f='LB'); s.datum((ox, y1-50), (-1, 0), 'A'); s.datum((ox+8, y1), (0, 1), 'B')
            xr2 = ox+60; c = r['Z']; w = r['width']; s.dim((xr2, y1), (xr2, y1-c*k2), -7.5, g2(c), h=2.5, angle=90); s.dim((xr2, y1-(c-w/2)*k2), (xr2, y1-(c+w/2)*k2), -14.5, g2(w), h=2.5, angle=90); s.dim((xr2-r['depth']*k2, y1-(c-w/2)*k2), (xr2, y1-(c-w/2)*k2), (c-w/2)*k2+6, g2(r['depth']), h=2.5, angle=0); s.text(ox+30, y1-S*k2-6, f"{g2(r['long'])} long (along X), ends R{r['corner_R']:g}", 2.5, 'c')
    rows = [[r['pair']+' a, b', r['joint'], r['joint_type'], f"X {g2(r['X'])}", f"{g2(r['Y'])} / {g2(q[1]['Y'])}", g2(r['Z']), f"{g2(r['centre_distance'])} {T['pair']}", f"{g2(r['long'])} {T['t_w']}", f"{g2(r['width'])} {T['t_t']}", g2(r['between']), f"{g2(r['depth'])} {T['t_l']}", r['mates_with'][:-1]] for r, q in ((t1, PT['T1']), (t2, PT['T2']))]
    rows += [[r['feature'], r['joint'], '', f"X {g2(r['X'])}", g2(r['Y']), g2(r['Z']), '', f"{g2(r['long'])} +0.20/0", f"{g2(r['width'])} {T['slot_w']}", '', f"{g2(r['depth'])} {T['m_d']}", r['mates_with']] for r in sl]
    s.table(23, 13+4.4*len(rows)+8.6, ['No.', 'Joint', 'Type', 'Starts at', f"Y centres\n{T['t_off']}", 'Z\ncentre', 'Centre\ndistance', 'Height' if not sl else 'Height (T)\nlength (S)', 'Thickness\nof each' if not sl else 'Thickness\nwidth (S)', 'Slot\nbetween', 'Length' if not sl else 'Length (T)\ndepth (S)', 'Goes into'], rows, [15, 10, 9, 14, 17, 11, 19, 20, 22, 14, 19, 18], rh=4.4, hh=8.6, h=2.2)
    e = [f"Two tenons side by side at each end. Cut both and the slot in one set-up, the slot from the end of the rail (flat bottom): centre distance {T['pair']}, each tenon {cp.FIT_T:.2f} thinner than its mortise. Ends of the height rounded, or a chamfer of {' or '.join(f'{c:g}' for c in sorted({ct.tenon_chamfer(t1['width']), ct.tenon_chamfer(t2['width'])}, reverse=True))} x 45°."]
    for r in (t1, t2):
        if abs(r['wall_outer']-r['wall_inner']) > .1: e.append(f"The pair {r['pair']} ({g2(r['width'])} mm thick) sits {cp.JOINT_TYPES[r['joint_type']]['OFF']:g} mm off centre towards the outer face A, so that the short tenons of the neighbour fit beside it.")
        if r['depth'] < 20: e.append(f"{r['pair']} is a short pair ({g2(r['depth'])}): it stops in front of the crossing tenons inside {r['mates_with'].split()[0]}.")
    if sl: e.append('Slots with 28 mm length stay dry: the seat moves in them. The 22 mm slot in the middle is glued.')
    if both: e.append('Two identical pieces. The table shows P10 (left). For P11 (right): T1 = J13 into P02 M4, T2 = J14 into P04 M3.')
    notes_member(s, 71.5, pid, e+[f"Cut all seven rails against one stop: their {L:g} mm may differ by no more than 0.10 mm."], 13+4.4*len(rows)+8.6); s.end()

def seat_sheet(doc, form=None):
    """P12, one sheet per version. The slots are given from the middle of the depth, because the depth depends on the wood moisture"""
    form = form or cp.SEAT_FORM; alt = form != cp.SEAT_FORM; wedge = form == 'wedge'; other = next(f for f in ct.SEAT_NAME if f != form); fc = ex.seat_facts(form); sh = ex.local_shape('P12', seat=form, arris=False); R = ct.seat_option() if alt else F['P12']
    P = dx.seat_pts(form); D = cp.SPAN-2*cp.SEAT_GAP; g = ct.seat_angles(form); sc = .5; sl = [r for r in R if r['type'] == 'SLOT']; key = 'P12'+form
    s = Sheet(doc, title='P12  Seat, alternative: even board' if alt and not wedge else f'P12  {ex.SEAT_EN[form]}', de=ex.SEAT_DE[form], part=f"P12, version {'W' if wedge else 'E'}", scale='1:2  (details 2:1)', size=f"{P[2][0]:.1f} x {D:g} x {max(P[2][1], P[3][1]):.1f}", mat='ash, flat sawn', **(dict(label=ct.SEAT_SHEET[form][4:]) if alt else {}))
    s.rect(23, 275.5, 407, 285.2, 'sec', fill=.9); s.text(26, 278.9, ct.SEAT_BOX, 3.5, f='LB'); s.text(157, 281.6, f"This sheet: {ct.SEAT_NAME[form]}. The other one: {ct.SEAT_NAME[other]}, sheet {ct.SEAT_SHEET[other]}. Only P12 differs. All other parts, also the slots in P08 and P09, are the same.", 2.35); s.text(157, 277.5, f"FRAMA's 3D file shows the wedge, FRAMA's product photo an even board. Front edge: {ct.photo()[0]:.1f} mm in the photo, {ct.photo()[1]:.1f} mm at the same place in the 3D file.", 2.4)
    x0, yF = 42, 246; ym = D*sc/2; s.view([sh], (0, -1, 0), (1, 0, 0), x0, yF, sc, True, key); yT = yF-32-D*sc; s.view([sh], (0, 0, 1), (1, 0, 0), x0, yT+ym, sc, True, key)
    left = sh if wedge else sh.intersect(cq.Workplane('XY').box(200, 500, 100).translate((100, 0, 0)).val())      # even board: the left half looks the same from this side and avoids a fault of the hidden-line routine
    xL = x0+P[2][0]*sc+18+D*sc; xm = xL-ym; s.view([left], (-1, 0, 0), (0, -1, 0), xm, yF, sc, False, key); s.text(xm, yF+24, 'left end, seen from the left (first angle: right of the front view)', 2.6, 'c', f='LB')
    s.text(x0+60, yF+22, 'front view, along the seat depth', 2.6, 'c', f='LB'); s.text(x0+4, yT+D*sc+3, 'view from above', 2.6, f='LB'); s.text(x0+P[2][0]*sc-4, yT+4, 'front edge', 2.4, 'r'); s.text(x0+P[2][0]*sc-4, yT+D*sc-6, 'rear edge', 2.4, 'r')
    q = lambda p: (x0+p[0]*sc, yF+p[1]*sc); s.dim(q(P[0]), q(P[1]), -7, f'{P[1][0]:.2f}', angle=0); s.dim((x0, yF), (x0+P[2][0]*sc, yF+P[2][1]*sc), -14, f'({P[2][0]:.1f})', angle=0); s.dim((x0, yF), q(P[3]), 9, f'{P[3][1]:.2f}', angle=90); s.dim((x0+P[2][0]*sc, yF), q(P[2]), -9, f'{P[2][1]:.2f}', angle=90)
    XY = lambda y: xm-y*sc; s.dim((XY(D/2), yF), (XY(-D/2), yF), -13, f'{D:g} painted, bare wood by the table', angle=0)
    sll = sorted([r for r in sl if r['face'] == 'left end'], key=lambda r: r['Y']); [s.dim((XY(max(r['Y'], 0)), yF), (XY(min(r['Y'], 0)), yF), -5.5, g2(abs(r['Y'])), angle=0) for r in sll if r['Y']]; [s.text(XY(r['Y']), yF+18.2, f"{r['feature']}, {r['feature'][0]}{int(r['feature'][1:])+3}", 2.4, 'c') for r in sll]
    s.line((xm, yF+17.4), (xm, yF-1), 'cen', False); s.text(xm, yF-18, 'middle of the depth, Y = 0: measure the slots from here', 2.4, 'c')
    s.dim((x0, yT), (x0, yT+D*sc), 9, f'{D:g} painted, bare wood by the table', angle=90); s.grain((x0+P[2][0]*sc*.3, yT+D*sc*.35), (x0+P[2][0]*sc*.7, yT+D*sc*.35), 'grain runs left to right / Faser quer')
    for i in (1, 2): yy = yT+D*sc*i/3+5*(i-1.5); s.line((x0+P[3][0]*sc, yy), (x0+P[2][0]*sc, yy), 'phantom', False)
    s.text(x0+P[2][0]*sc*.5, yT+D*sc*.62, '2 or 3 wide flat-sawn boards, arched figure on top', 2.5, 'c'); s.line((x0-3, yT+ym), (x0+P[2][0]*sc+3, yT+ym), 'cen', False); s.text(x0+P[2][0]*sc*.5, yT+ym+1.4, 'middle of the depth, Y = 0', 2.4, 'c')
    # end details 2:1, true section through the slots
    k2 = 2.; full = section(sh, (0, 0, 0), (0, -1, 0), (1, 0, 0)); yD = 141
    for k, (nm, xa, xb, ox) in enumerate((('left end', -2, 38, 229), ('right end', P[2][0]-38, P[2][0]+2, 321))):
        crop = box(xa, -5, xb, 40); r = next(q for q in sl if q['face'] == nm); M = lambda p: (ox+(p[0]-xa)*k2, yD+p[1]*k2)
        for o, hs in full:
            c = Polygon(o, hs).buffer(0).intersection(crop); pts = list(c.exterior.coords); s.hatch([M(p) for p in pts], (), 45, 2.4); xc = xb if k == 0 else xa
            for a, b in zip(pts, pts[1:]): cutedge = abs(a[0]-xc) < 1e-6 and abs(b[0]-xc) < 1e-6; s.line(M(a), M(b), 'dim' if cutedge else 'sec')
        s.text(ox+38, yD+76.5, f"{nm}, section   2:1", 3, 'c', f='LB'); c = (r['X'], r['Z']); u = (r['dir_X'], r['dir_Z']); top = P[3] if k == 0 else P[2]; bot = P[0] if k == 0 else P[1]
        A = M((c[0]-u[0]*6, c[1]-u[1]*6)); B = M((c[0]+u[0]*(r['depth']+1), c[1]+u[1]*(r['depth']+1))); s.line(A, B, 'cen', False)
        # angles
        if k == 0:
            s.angle(M(bot), g['bottom_left'], 90, 70, f"{90-g['bottom_left']:.2f}°", tpos=(M(bot)[0]+15.5, M(bot)[1]+68), ext=(0, 1)); s.dim(M(top), M(c), 6.5, f"{cp.DOM_DOWN:g}", h=2.5, bg=True); s.text(M(bot)[0]+4, M(bot)[1]-5, f"inside angles: bottom {g['bottom_left']:.2f}°, top {g['top_left']:.2f}°", 2.5)
        else:
            s.text(M((xa, 0))[0], M(bot)[1]-5, f"inside angles: bottom {g['bottom_right']:.2f}°, top {g['top_right']:.2f}°", 2.5); s.dim(M(top), M(c), -6.5, f"{cp.DOM_DOWN:g}", h=2.5, bg=True)
        w = r['width']/2; v = (-u[1], u[0]); e = (c[0]+u[0]*r['depth'], c[1]+u[1]*r['depth']); sg = -1 if k == 0 else 1
        s.dim(M((e[0]+v[0]*w, e[1]+v[1]*w)), M((e[0]-v[0]*w, e[1]-v[1]*w)), 7, g2(r['width']), h=2.5, bg=True)
        s.dim(M(c), M(e), (12.5 if k == 0 else -12.5)*-1, g2(r['depth']), h=2.5, bg=True)
    y = 129.5; s.text(226, y, 'Saw and planer settings (measured on the CAD solid)', 2.8, f='LB'); rise = math.tan(math.radians(g['taper']))
    y = s.para(226, y-4.6, [f"Ends: blade tilt {g['blade_tilt']:.2f}° from vertical, bottom face down on the table. Both ends lean the same way and are parallel, {cp.SPAN:g} mm nominal, measured square. Do not turn the seat round between the cuts, use the other side of the blade.",
        ct.SEAT_LEN+' A longer seat holds the shoulders of the rails open.',
        f"Top: taper {g['taper']:.3f}° to the bottom, {rise*100:.2f} mm per 100 mm. Planer sled: shim the thin (left) end up by {rise*400:.1f} mm over a 400 mm blank, then plane to {P[2][1]:.2f} at the right-hand upper arris." if wedge else f"Thickness: plane both faces parallel, {fc['height_mm']:.2f} all over. The seat then lies flush with both side rails at the top and at the bottom.",
        f"Slots: square to the end faces, not parallel to the top or bottom. Centre {cp.DOM_DOWN:g} mm below the top arris, measured on the end face. The thinnest wood beside a slot is {fc['least_wood_beside_a_slot_mm']:.1f} mm.",
        f"Boards: flat sawn (Fladerschnitt), 2 or 3 wide pieces, arched figure on the top face. No strip panel.",
        f"Depth {D:g} is the painted size. Measure the moisture on the day of cutting and cut the BARE wood to the table, the same amount off the front and the rear. Slots: always 0 and 115 mm from the MIDDLE. Gap after painting: table value ±0.4, front and rear equal within 0.4.",
        f"Round the four arrises along X with R0.8 before any paint. Keep the arrises at the two ends sharp: the top arris lies flush with the inner top arris of the side rails."], 180, 2.3, bullet='1')
    s.table(226, y, ['Wood moisture on the day of cutting']+[f'{m} %' for m in bom.MCS], [[f'{w}: cut to (gap after painting), mm']+[f'{c:.1f}  ({q:.1f})' for q, _, c in (bom.seat_row(m, w) for m in bom.MCS)] for w, _ in bom.WOODS], [84]+[19]*5, al='lccccc', rh=4.3, h=2.3)
    rows = [[r['feature'], r['face'], g2(r['X'], 2), g2(r['Y']), g2(r['Z'], 2), f"{g2(r['long'])} x {g2(r['width'])} x {g2(r['depth'])}"] for r in sl]
    s.table(23, 13+4.1*6+5, ['Slot', 'Face', 'X', 'Y', 'Z', 'long x wide x deep'], rows, [12, 20, 18, 16, 16, 34], rh=4.1, hh=5, h=2.3); s.para(145, 41, ['X, Y, Z = centre of the slot on the end face. X = 0: lower left arris. Y = 0: middle of the depth, + to the rear. Z = 0: bottom.', f'Angles ±0.10°, thickness ±0.15.', f"Mass about {fc['mass_g_at_690']/1000:.2f} kg at 690 kg/m³.", f"STEP: {'cad/options/'+ex.ALT_FILE if alt else 'cad/parts/P12'}.step"], 80, 2.3); s.end()

# ---------- general sheets ----------
def ga_sheet(doc):
    sh = [v for k, v in WORLD.items()]; bb = [f([getattr(v.BoundingBox(1e-4), a) for v in sh]) for a, f in (('xmin', min), ('xmax', max), ('ymin', min), ('ymax', max), ('zmin', min), ('zmax', max))]; sc = .2
    s = Sheet(doc, title='General assembly', de='Gesamtansicht, aufrecht stehend', scale='1:5', size=f'{bb[1]-bb[0]:.0f} x {bb[3]-bb[2]:.0f} x {bb[5]:.0f}', mat='ash, RAL 3020 red'); x0, y0 = 52-bb[0]*sc, 124
    s.view(sh, (0, -1, 0), (1, 0, 0), x0, y0, sc, key='W'); yT = 66; s.view(sh, (0, 0, 1), (1, 0, 0), x0, yT, sc, key='W'); xL = 245; s.view(sh, (-1, 0, 0), (0, -1, 0), xL, y0, sc, key='W')
    P = lambda e, f, z=200: (lambda w: (x0+w[0]*sc, y0+w[1]*sc))(cp.to_world((e, f, z))); s.line((x0+bb[0]*sc-14, y0), (x0+bb[1]*sc+18, y0), 'thin', False); s.line((xL-48, y0), (xL+48, y0), 'thin', False)
    s.text(x0+bb[1]*sc+6, y0+150, 'front view', 2.8, f='LB'); s.text(x0+bb[1]*sc+6, y0+145.5, 'Vorderansicht', 2.8); s.text(xL+6, y0+150, 'seen from the left', 2.8, f='LB'); s.text(xL+6, y0+145.5, 'von links', 2.8); s.text(x0+bb[0]*sc, yT-46, 'seen from above / von oben', 2.8, f='LB'); s.text(x0+bb[0]*sc-3, yT-39, 'front', 2.5, 'r')
    s.dim((x0+bb[0]*sc, y0), (x0+bb[1]*sc, y0+bb[5]*sc-1.5), -12, f'{bb[1]-bb[0]:.1f}', angle=0); a, b = P(-S/2, 0), P(cp.SPAN+S*1.5, STEP_MM); s.dim(a, b, -6, f"{(b[0]-a[0])/sc:.1f}", angle=0)
    s.dim((x0+bb[0]*sc, y0), P(-S/2, cp.H_POST), 14, f'{bb[5]:.1f}', angle=90)      # highest corner: upper left arris of P01
    sl, srr = P(S/2, cp.H_LEG), P(S/2+cp.SPAN, cp.H_LEG+STEP_MM); s.dim((sl[0], y0), sl, 0, f'{(sl[1]-y0)/sc:.1f}', angle=90, ext=False, side=0); s.dim((x0+bb[1]*sc+2, y0), (srr[0], srr[1]), -9, f'{(srr[1]-y0)/sc:.1f}', angle=90)
    v = P(S/2, 0); a1 = 90-cp.THETA; s.line(P(-S/2, 0), (P(-S/2, 0)[0], y0+64), 'cen', False); s.angle(P(-S/2, 0), a1, 90, 60, f'{cp.THETA:.1f}°', tpos=(P(-S/2, 0)[0]-11, y0+60.6)); pass
    s.dim((xL-200*sc, y0), (xL+200*sc, y0), -6, '400', angle=0); s.dim((xL-200*sc, y0), (xL-170*sc, y0), -13, '30', angle=0, side=-1); s.dim((xL-170*sc, y0), (xL+170*sc, y0), -13, '340', angle=0)
    st = cp.to_world((0, cp.STR_C-15, 0))[1]; s.dim((xL+170*sc, y0), (xL+170*sc, y0+st*sc), 10, f'{st:.0f}', angle=90); s.text(xL-50, y0+3, 'rear', 2.5, 'r'); s.text(xL+42, y0-4, 'front', 2.5)
    s.dim((x0+bb[1]*sc, yT-200*sc), (x0+bb[1]*sc, yT+200*sc), -10, '400', angle=90)
    # picture
    iso = [v for v in WORLD.values()]; n = (.62, -.95, .55); r = cq.Vector(0, 0, 1).cross(cq.Vector(*n)).normalized().toTuple(); v, _ = hlr(iso, n, r, key='W'); us = [p for q in v for p in q]; cx = (min(p[0] for p in us)+max(p[0] for p in us))/2; cy = min(p[1] for p in us); s.view(iso, n, r, 350, 150, .135, key='W', org=(cx, cy)); s.text(350, 141, 'picture, not to scale', 2.5, 'c', f='LI')
    rows = [('Overall width x depth x height', f'{bb[1]-bb[0]:.0f} x 400 x {bb[5]:.0f} mm'), ('Lean, sideways, to the right seen from the front', f'{cp.THETA:.2f}°'), ('Seat height at the left / right inner edge', f'{(sl[1]-y0)/sc:.1f} / {(srr[1]-y0)/sc:.1f} mm'), ('Seat top slopes up to the right, against the floor', f"{DV['seat_top_vs_floor_deg']:.2f}°"), ('Right-hand joints sit lower on their legs by', f'{STEP_MM:.2f} mm'), ('Members / all square', '30 x 30 mm, every frame joint 90°'), ('Mass, ash at 690 kg/m³', f"{sum(v.Volume() for v in WORLD.values())*.69e-6:.1f} kg"), ('Finish, open pores, satin', bom.RED), ('Seat, drawn here', f"{cp.SEAT_FORM}; two versions, see 14 and {ALT_NO}")]
    s.table(180, 101, ['Main data', 'Value'], rows, [78, 58], al='ll', rh=4.8); s.para(322, 99, ['Left and right are always as seen from the FRONT.', 'Each foot is cut square to its leg, so it stands on its lower right-hand arris. That is part of the design. Do not cut the feet level.', f'By calculation the chair fails the sideways stability test of EN 1022 on its lean side: {LEFT_RIGHT}. Read the prototype protocol (docs/testing) before anyone sits on it.'], 84, 2.5, bullet='1'); s.end()

def frame_sheet(doc):
    s = Sheet(doc, title='Frame seen square to the legs, joint list', de='Rahmen ohne Neigung gezeichnet, Verbindungsliste', scale='1:5', size='all angles 90°'); sc = .2; sh = list(FRAME.values()); x0, y0 = 62, 82
    s.view(sh, (0, 0, 1), (1, 0, 0), x0, y0, sc, key='F'); q = lambda e, f: (x0+e*sc, y0+f*sc); h = STEP_MM
    s.text(q(-15, 0)[0], y0+181, 'front view, turned upright by the lean angle', 2.8, f='LB'); s.dim(q(15, 0), q(355, 0), -8, '340', angle=0, ext=True); s.dim(q(-15, 0), q(385, 0), -15, '400', angle=0)
    s.dim(q(385, 0), q(385, h), -10, f'{h:.2f}', angle=90); s.line(q(-15, 0), q(420, 0), 'thin', False)
    s.dim(q(-15, 0), q(-15, 445), 8, '445', angle=90); s.dim(q(-15, 0), q(-15, 800), 15, '800', angle=90); s.dim(q(385, h), q(385, 445+h), -10, '445', angle=90); s.dim(q(385, h), q(385, 800+h), -17, '800', angle=90); s.dim(q(355, 800), q(385, 800+h), -40, f'{h:.2f}', angle=90) if False else None
    for t, e, f in (('P01', 0, 600), ('P02', 370, 600), ('P03', 0, 180), ('P04', 370, 200), ('P05', 260, 430), ('P07', 185, 785)): s.text(*q(e, f-7), t, 2.5, 'c', f='LB', bg=True)
    s.text(*q(150, 462), 'P12', 2.5, 'c', f='LB', bg=True)
    # side frames, inner faces
    for k, (ids, n, r, xx, nm) in enumerate(((('P01', 'P03', 'P08', 'P10'), (1, 0, 0), (0, 0, -1), 224, 'left side frame, inner face'), (('P02', 'P04', 'P09', 'P11'), (-1, 0, 0), (0, 0, 1), 342, 'right side frame, inner face'))):
        off = h if k else 0; yy = y0-off*sc; s.view([FRAME[i] for i in ids], n, r, xx, yy, sc, key=f'S{k}'); s.text(xx, y0+166, nm, 2.8, 'c', f='LB'); u = (lambda z, f: (xx-z*sc, yy+(f+off)*sc)) if k == 0 else (lambda z, f: (xx+z*sc, yy+(f+off)*sc))
        z0 = -200 if k else 200; post = 200 if k == 0 else -200
        lo = 1 if k == 0 else -1
        s.dim(u(200*lo, 0), u(200*lo, cp.STR_C), 6, f'{cp.STR_C:g}', angle=90); s.dim(u(200*lo, 0), u(200*lo, 430), 12, '430', angle=90); s.dim(u(200*lo, 0), u(-200*lo, 0), -8, '400', angle=0); s.dim(u(170*lo, 0), u(-170*lo, 0), -15, '340', angle=0)
        for t, z, f in ((ids[0], -185, 640), (ids[1], 185, 150), (ids[2], 58, 430), (ids[3], 0, 280)): s.text(*u(z, f-7), t, 2.5, 'c', f='LB', bg=True)
        for j in cp.joints():
            if j['post'] in ids: b = j['mortises'][0]; f = sum(b[1])/2-off; p = u(-185 if j['post'] in ('P01', 'P02') else 185, f); inn = -1 if (p[0] > xx) else 1; upw = j['id'] in ('J01', 'J03', 'J09', 'J10'); q2 = (p[0]+inn*8, p[1]+(6 if upw else -8)); s.leader(p, q2, j['id'], 2.3, True)
    hd = ['Joint', 'Rail in post', 'Type', '2 tenons\nT x H x L', '2 mortises\nW x H x D', 'Centre\ndist.', 'Pair\noff.']; rr = [[q['joint'], f"{q['rail']} {q['rail_end']} in {q['post']} {q['mortise']}"+(' *' if q['wood_above_mm'] != '' else ''), q['joint_type'], f"{g2(q['tenon_thickness'])} x {g2(q['tenon_height'])} x {g2(q['tenon_length'])}", f"{g2(q['mortise_width'])} x {g2(q['mortise_height'])} x {g2(q['mortise_depth'])}", g2(q['centre_distance']), g2(cp.JOINT_TYPES[q['joint_type']]['OFF']) if cp.JOINT_TYPES[q['joint_type']]['OFF'] else '-'] for q in ct.joint_table()]
    for i in (0, 1): s.table(23+i*103, 59.5, hd, rr[7*i:7*i+7], [9, 27.5, 8, 22, 18, 10, 7.5], rh=4.4, hh=7.4, h=2.1)
    s.text(23, 18.3, f"Every joint is a twin: two thin tenons side by side. Sizes are for each tenon and each mortise. Centre distance {T['pair']}. See sheet 18.", 2.2)
    s.text(23, 14.4, '* open leg end: 7 mm of wood above the mortises. Pair off. = distance of the pair from the centre of the rail, towards the outer face.', 2.2); s.end()

def exploded_sheet(doc):
    s = Sheet(doc, title='Exploded view and parts list', de='Explosionsdarstellung und Stückliste', scale='none', size='see list'); E = {}; gap = 95
    for k, v in FRAME.items():
        e = f = z = 0
        if k in ('P01', 'P03', 'P08', 'P10'): e = -185
        if k in ('P02', 'P04', 'P09', 'P11'): e = 185
        if k in ('P01', 'P02'): z = -gap
        if k in ('P03', 'P04'): z = gap
        if k == 'P05': z = 0; f = -0
        if k.startswith('H01'): e = -95 if int(k[-1]) <= 3 else 95
        E[k] = v.translate(cq.Vector(e, f, z)).moved(cc.frame_to_cad())
    n = (.55, -.95, .5); r = cq.Vector(0, 0, 1).cross(cq.Vector(*n)).normalized(); N = cq.Vector(*n).normalized(); u = N.cross(r); sc = .19; v, _ = hlr(list(E.values()), n, r.toTuple(), key='E'); pts = [p for q in v for p in q]; ox = (min(p[0] for p in pts)+max(p[0] for p in pts))/2; oy = min(p[1] for p in pts); X0, Y0 = 134, 44
    M = s.view(list(E.values()), n, r.toTuple(), X0, Y0, sc, key='E', org=(ox, oy)); pr = lambda p: M((p.dot(r), p.dot(u)))
    B = dict(P01=(.72, (-24, 6)), P02=(.75, (16, 8)), P03=(.3, (15, -9)), P04=(.3, (20, -10)), P05=(.5, (4, -17)), P06=(.985, (13, 7)), P07=(.5, (2, 15)), P08=(.5, (-16, 16)), P09=(.42, (2, 16)), P10=(.25, (3, -17)), P11=(.5, (10, -12)), P12=(.5, (-6, 40)), H01_D1=(.5, (0, 0)))
    for k, (t, o) in B.items():
        if k.startswith('H01'): continue
        bb = FRAME[k]; m = cp.members().get(k); 
        if m: b = m['box']; ax = 'efz'.index(m['axis']); c = [sum(q)/2 for q in b]; c[ax] = b[ax][0]+t*(b[ax][1]-b[ax][0])
        else: c = [185, 460+15, 40]
        d = (E[k].Center()-WORLD[k].Center()); w = cp.to_world(c); p = pr(cq.Vector(w[0], -w[2], w[1])+d); s.balloon(p, (p[0]+o[0], p[1]+o[1]), k)
    c = E['H01_D1'].Center(); p = pr(c); s.balloon(p, (p[0]+13, p[1]+14), 'H01')
    rows = []
    for p in ex.PARTS+['H01']:
        if p == 'P11': continue
        L = ex.datum(p)['L']; R = F[p]; tl = [q[0]['depth'] for q in sorted(ct.pairs(R), key=lambda q: q[0]['pair']) if q[0]['type'] == 'TENON']; sz = '8 x 22 x 40' if p == 'H01' else f"30 x 30 x {L:g}" if p <= 'P04' else f"30 x 30 x {L:g} + {tl[0]:g} + {tl[1]:g}" if p < 'P12' else f'see sheets 14 and {ALT_NO}'
        rows.append(['P10, P11' if p == 'P10' else p, 'Low stretchers, left and right' if p == 'P10' else 'Seat, two versions' if p == 'P12' else ex.NAME_EN[p], 'Stege unten' if p == 'P10' else 'Sitz, zwei Ausführungen' if p == 'P12' else ex.NAME_DE[p], {'P10': 2, 'H01': 6}.get(p, 1), 'beech' if p == 'H01' else 'ash', sz])
    s.table(252, 280, ['Part', 'Name', 'Benennung', 'Qty', 'Wood', 'Size, mm'], rows, [16, 43, 36, 8, 11, 41], al='cllccl', rh=5.2, h=2.25); s.text(252, 203.5, 'Rails: length between the shoulders + tenon length at each end. Two tenons at each end.', 2.4)
    s.para(252, 194, ['Stage 1: glue the left side frame (P01, P03, P08, P10) and the right side frame (P02, P04, P09, P11) flat on the board.', 'Stage 2: after curing, lay the left frame down, inner face up. Put in P05, P06, P07 and the seat with its loose tenons. Lower the right frame onto them, all along one direction. Clamp in the closing jig.', 'Dry fit everything before any glue.'], 152, 2.6, bullet='1'); s.end()

def crop_section(s, ids, o, n, r, win, x, y, sc, label=None, wood=None, src=None):
    """section through several parts, cropped to the window win=(u0,u1,v0,v1) in section coordinates. (x, y) = sheet position of the window's lower left corner"""
    src = src or FRAME; W_ = box(win[0], win[2], win[1], win[3]); M = lambda p: (x+(p[0]-win[0])*sc, y+(p[1]-win[2])*sc)
    for i, k in enumerate(ids):
        for ou, hs in section(src[k], o, n, r):
            c = Polygon(ou, hs).buffer(0).intersection(W_)
            for q in (c.geoms if hasattr(c, 'geoms') else [c]):
                if q.is_empty or q.geom_type != 'Polygon' or q.area < .01: continue
                ang, sp = (wood or {}).get(k, (45 if i % 2 == 0 else -45, 2.6)); s.hatch([M(p) for p in q.exterior.coords], [[M(p) for p in h.coords] for h in q.interiors], ang, sp)
                for ring in [q.exterior]+list(q.interiors):
                    C = list(ring.coords)
                    for a, b in zip(C, C[1:]):
                        on = any(abs(a[j]-w) < 1e-6 and abs(b[j]-w) < 1e-6 for j, w in ((0, win[0]), (0, win[1]), (1, win[2]), (1, win[3]))); s.line(M(a), M(b), 'phantom' if on else 'sec')
    if label: s.text(x, y+(win[3]-win[2])*sc+5, label, 2.9, f='LB')
    return M
def pair_dims(s, M, j, at, rail=True, vertical=False, c_at=None, h=2.3):
    """dimensions of a pair inside a hatched rail: chain wall / mortise / rib / mortise / wall and centre distance. at, c_at = positions along the rail (section coordinates)"""
    t = cp.JOINT_TYPES[j['type']]; i = 2 if j['dir'] == 'e' else 0; ed = sorted({cp.members()[j['rail']]['box'][i][0], cp.members()[j['rail']]['box'][i][1], *[v for b in j['mortises'] for v in b[i]]}); sg = -1 if i == 2 else 1; ed = sorted(sg*v for v in ed); mid = sorted(sg*sum(b[i])/2 for b in j['mortises'])
    P = (lambda v, w: M((w, v))) if vertical else (lambda v, w: M((v, w))); k = 1 if vertical else 0
    chain(s, [P(v, at)[k] for v in ed], P(0, at)[1-k], 1, [g2(b_-a_) for a_, b_ in zip(ed, ed[1:])], vertical, h, True); s.dim(P(mid[0], c_at), P(mid[1], c_at), 0, f"{g2(mid[1]-mid[0])} {T['pair']}", h=h, angle=90 if vertical else 0, ext=False, bg=True)
def joints_sheet(doc):
    s = Sheet(doc, title='Joint details 1: three-way corners on the left', de='Eckverbindungen links, Doppelzapfen im Schnitt', scale='2:1', size='see part sheets'); k = 2.; J = {j['id']: j for j in cp.joints()}; wd = dict(P03=(45, 2.6), P01=(45, 2.6), P05=(-45, 2.), P06=(-45, 2.), P08=(20, 2.), P07=(-45, 2.)); JT = {q['joint']: q for q in ct.joint_table()}
    f1 = sum(J['J01']['mortises'][0][1])/2; z1 = sum(J['J01']['tenons'][0][2])/2; f3 = sum(J['J03']['mortises'][0][1])/2
    # plan at front left: look down (n=+f), r=+e -> u = n x r = f x e = -z : front is at the bottom
    M = crop_section(s, ['P03', 'P05', 'P08'], (0, f1, 0), (0, 1, 0), (1, 0, 0), (-18, 45, -203, -140), 48, 148, k, f'1  Front left corner seen from above, cut at {f1:g} mm', wd)
    t = J['J01']; a, b = t['tenons'][0][0]; s.dim(M((a, -200)), M((b, -200)), -7, f'{b-a:g}', h=2.5, angle=0); s.dim(M((t['mortises'][0][0][0], -200)), M((b, -200)), -14, f"{t['mdepth']:g} mortise", h=2.5, angle=0)
    q = JT['J01']; w = q['mortise_width']; ca, cb = q['a_from_outer_face'], q['b_from_outer_face']; ed = [0, ca-w/2, ca+w/2, cb-w/2, cb+w/2, S]; xl = M((-15, 0))[0]; [s.line((xl-1, M((0, -200+e))[1]), (xl-(8.2 if e else 15.7), M((0, -200+e))[1]), 'dim') for e in ed]; chain(s, [M((0, -200+e))[1] for e in ed], xl-7, k, [g2(b_-a_) for a_, b_ in zip(ed, ed[1:])], True)
    [s.line((xl-11.2, M((0, -200+c))[1]), (xl-15.7, M((0, -200+c))[1]), 'dim') for c in (ca, cb)]; s.dim((xl-14.5, M((0, -200))[1]), (xl-14.5, M((0, -200+ca))[1]), 0, g2(ca), h=2.4, angle=90, ext=False); s.dim((xl-14.5, M((0, -200+ca))[1]), (xl-14.5, M((0, -200+cb))[1]), 0, f"{g2(cb-ca)} {T['pair']}", h=2.4, angle=90, ext=False)
    pair_dims(s, M, J['J08'], -160, c_at=-153)
    for tx, p, q_ in (('P05, pair 23 long, J01', (30, -190), (50, -178)), ('P08, pair 9 long, J08', (9, -144), (22, -148)), ('P03', (12, -174), (24, -163))): s.leader(M(p), M(q_), tx, 2.6, True)
    # elevation at front left: n=+z, r=+e, u=f, cut through tenon a of P05
    M = crop_section(s, ['P03', 'P05', 'P08'], (0, 0, z1), (0, 0, 1), (1, 0, 0), (-18, 45, 395, 448), 240, 166, k, f'2  Same corner from the front, cut through tenon a, {g2(200-z1)} mm behind the front face', wd); m = t['mortises'][0]
    s.dim(M((-15, m[1][1])), M((-15, 445)), 8, f"{445-m[1][1]:g}", h=2.5, angle=90, side=-1); s.dim(M((-15, m[1][0])), M((-15, m[1][1])), 15, f"{t['TH']:g} mortise", h=2.5, angle=90); s.dim(M((45, 415)), M((45, 445)), -8, '30', h=2.5, angle=90); a = t['tenons'][0][1]; s.dim(M((45, a[0]+.1)), M((45, a[1]-.1)), -16, f"{t['TH']-cp.FIT_H:g} tenon", h=2.5, angle=90)
    s.leader(M((11, 441.5)), M((22, 408)), f"{445-m[1][1]:g} mm of wood above: weak while it is cut", 2.6, True); s.leader(M((m[0][0]+.4, 420)), M((22, 402)), '1 mm glue pocket', 2.6)
    # rear left at seat level, plan
    M = crop_section(s, ['P01', 'P06', 'P08'], (0, f3, 0), (0, 1, 0), (1, 0, 0), (-18, 45, 140, 203), 48, 18, 1.75, f'3  Rear left post seen from above, cut at {f3:g} mm (1.75:1)', wd)
    t = J['J07']; a, b = t['tenons'][0][2]; s.dim(M((-15, -b)), M((-15, -a)), 9, f'{b-a:g}', h=2.5, angle=90); pair_dims(s, M, J['J07'], 160, c_at=153); pair_dims(s, M, J['J03'], 26, vertical=True, c_at=34)
    for tx, p, q_ in (('P06, pair 9 long, J03', (41, 186), (53, 178)), ('P08, pair 23 long, J07', (9, 144), (22, 147)), ('P01', (12, 173), (24, 160))): s.leader(M(p), M(q_), tx, 2.6, True)
    A, C, K = (cp.JOINT_TYPES[x] for x in ('A', 'CA', 'KA'))
    s.para(236, 152, [f"In both left-hand corners two rails meet inside one post. The rail with the higher load gets the long pair: two tenons {C['T']-cp.FIT_T:.1f} mm thick and {C['L']:g} long, moved {C['OFF']:g} mm towards the outer face (P05 in P03, P08 in P01). Its neighbour gets a short pair, {K['T']-cp.FIT_T:.1f} mm thick and {K['L']:g} long, centred. It stops in front of the long pair.",
        'The short mortises open into the long ones. There is no wood between them, and that is intended. Cut the long pair first, then the short pair.',
        'Glue-up order: the side frame first. Push a waxed twin dummy tenon (G11) into the open pair of mortises for P05 or P06 while the side frame is clamped and pull it out later (clamp reach: sheet J95-03), or clean out the squeezed-out glue before it sets. Otherwise the second stage will not close.',
        f"Tenon thickness: {A['T']-cp.FIT_T:.2f} in {A['T']:.2f} and {C['T']-cp.FIT_T:.2f} in {C['T']:.2f}, total clearance 0.05 to 0.15 mm for each tenon. The centre distance of a pair must be right within {T['pair'].strip('±')} mm, or one tenon jams and the other has no glue contact. Only this measured clearance decides. The dry pair goes in by hand without force; light resistance is good. If it slides out by itself, measure it.",
        f'Tenon height: {cp.FIT_H:.2f} mm smaller than the mortise, up to 0.40 mm at the tolerance limits. This play lets the jig, not the mortise, set the height of the feet.',
        'Shoulders: glued and tight all round. A 0.10 mm feeler gauge must not go in.'], 168, 2.5, bullet='1'); s.end()
def joints2_sheet(doc):
    s = Sheet(doc, title='Joint details 2: open leg ends, seat connection', de='Offene Beinenden, Sitzbefestigung', scale='2:1', size='see part sheets'); k = 2.; J = {j['id']: j for j in cp.joints()}; h = STEP_MM; wd = {**{f'P{i:02d}': (45, 2.6) for i in range(1, 5)}, **{f'P{i:02d}': (-45, 2.) for i in range(5, 12)}, 'P12': (20, 3.), **{f'H01_D{i}': (90, 1.2) for i in range(1, 7)}}
    ca = lambda j, i: sum(J[j]['tenons'][0][i])/2
    t = J['J05']; M = crop_section(s, ['P01', 'P07'], (0, 0, ca('J05', 2)), (0, 0, 1), (1, 0, 0), (-18, 40, 755, 803), 48, 178, k, '1  Top left corner, P07 in P01, through tenon a', wd); m = t['mortises'][0]; s.dim(M((-15, m[1][1])), M((-15, 800)), 8, f"{800-m[1][1]:g}", h=2.5, angle=90, side=-1); s.dim(M((-15, m[1][0])), M((-15, m[1][1])), 15, f"{t['TH']:g}", h=2.5, angle=90); a = t['tenons'][0][0]; s.dim(M((a[0], 755)), M((a[1], 755)), -6, f"{t['length']:g}", h=2.5, angle=0)
    M = crop_section(s, ['P04', 'P05'], (0, 0, ca('J02', 2)), (0, 0, 1), (1, 0, 0), (330, 388, 400, 448+h), 186, 160, 1.0, '2  Front right leg (1:1): P05 enters lower than P09', wd); s.dim(M((385, 445)), M((385, 445+h)), -8, f'{h:.2f}', h=2.5, angle=90); s.dim(M((385, 415)), M((385, 445)), -8, '30', h=2.5, angle=90)
    M = crop_section(s, ['P04', 'P09'], (ca('J10', 0), 0, 0), (-1, 0, 0), (0, 0, 1), (130, 203, 445+h-45, 448+h), 268, 180, k*.9, '3  Same leg, side view, P09 in P04, tenon a (1.8:1)', wd); t = J['J10']; m = t['mortises'][0]; s.dim(M((200, m[1][1])), M((200, 445+h)), -7, f"{445+h-m[1][1]:g}", h=2.5, angle=90, side=1); a = t['tenons'][0][2]; s.dim(M((a[0], 445+h-45)), M((a[1], 445+h-45)), -6, f"{t['length']:g}", h=2.5, angle=0)
    d = cp.dominos(); y = 58; q = d[1]; M = crop_section(s, ['P08', 'P12', 'H01_D2'], (0, 0, 0), (0, 0, 1), (1, 0, 0), (-18, 50, 408, 458), 48, y, k, '4  Seat at the left side rail, through the middle tenon', wd)
    s.dim(M((15-cp.DOM_RAIL, q['f']-4)), M((15, q['f']-4)), -2*(q['f']-4-408)-5, f'{cp.DOM_RAIL:g}', h=2.5, angle=0); s.dim(M((15, q['f']-4)), M((15+cp.DOM_SEAT, q['f']-4)), -2*(q['f']-4-408)-5, f'{cp.DOM_SEAT:g}', h=2.5, angle=0); s.dim(M((-15, 445)), M((-15, q['f'])), -9, f'{cp.DOM_DOWN:g}', h=2.5, angle=90) if False else s.dim(M((-15, q['f'])), M((-15, 445)), 8, f'{cp.DOM_DOWN:g}', h=2.5, angle=90)
    s.leader(M((15, 445)), M((8, 455)), 'flush', 2.6, al='r'); s.leader(M((15, 420)), M((18, 398.6)), 'glue the end face only over the middle 70 mm', 2.5, al='l')
    q = d[4]; M = crop_section(s, ['P09', 'P12', 'H01_D5'], (0, 0, 0), (0, 0, 1), (1, 0, 0), (322, 388, 467, 513), 200, y, k, '5  Seat at the right side rail', wd); s.dim(M((385, q['f'])), M((385, 445+h)), -8, f'{cp.DOM_DOWN:g}', h=2.5, angle=90)
    q = d[0]; f0 = q['f']; M = crop_section(s, ['P08', 'P12', 'H01_D1'], (0, f0, 0), (0, 1, 0), (1, 0, 0), (-18, 44, 88, 142), 336, 57, 1., '6  Rear tenon from above (1:1)', wd); sl = cp.DOM_W+cp.DOM_SLOT_EXTRA; s.dim(M((-15, 115-sl/2)), M((-15, 115+sl/2)), 6, f'{sl:g}', h=2.5, angle=90); s.dim(M((44, 115-11)), M((44, 115+11)), -5, f'{cp.DOM_W:g}', h=2.5, angle=90)
    s.para(23, 35, ['Six beech loose tenons 8 x 22 x 40 (H01): 15 mm in the side rail, 25 mm in the seat. Middle pair (D2, D5): glue on both sides.', 'Outer four (D1, D3, D4, D6): glue them in the seat only. They stay DRY in the 28 mm rail slots, so the seat can move 3 mm to the front and to the rear. Wax the dry half.', f'Drawn with {ct.SEAT_NAME[cp.SEAT_FORM]}. With {ct.SEAT_NAME[ex.ALT]} (sheet {ct.SEAT_SHEET[ex.ALT]}) the loose tenons and the slots in the rails are the same.'], 200, 2.45, bullet='1'); s.end()

def types_sheet(doc):
    """all six joint types of the twin tenon, each as a true section across the joint and as a view of the mortise face"""
    s = Sheet(doc, title='Twin tenons: the six joint types', de='Doppelzapfen nebeneinander, alle sechs Typen', scale='1.75:1  (faces 1.5:1)', size='see part sheets'); J = cp.joints(); JT = ct.joint_table(); k = 1.75; kf = 1.5; MB = cp.members()
    wd = {**{f'P{i:02d}': (45, 2.6) for i in range(1, 5)}, **{f'P{i:02d}': (-45, 2.) for i in range(5, 12)}, 'P08': (20, 2.)}
    TT = dict(A='A   normal joint', B='B   open leg end', CA='CA   shared corner, long pair', CB='CB   shared corner, long pair, open leg end', KA='KA   shared corner, short pair', KB='KB   shared corner, short pair, open leg end')
    for n, (typ, nm) in enumerate(TT.items()):
        js = [q for q in JT if q['joint_type'] == typ]; j = next(q for q in J if q['type'] == typ); q = js[0]; x0 = 46+(n % 2)*194; y0 = 220-(n//2)*77; post, rail = MB[j['post']]['box'], MB[j['rail']]['box']; nb = [i['rail'] for i in J if i['post'] == j['post'] and i is not j and abs(sum(MB[i['rail']]['box'][1])-sum(rail[1])) < 1]
        r = (-j['side'], 0, 0) if j['dir'] == 'e' else (0, 0, -j['side']); i = 2 if j['dir'] == 'e' else 0; inn = sum(j['mortises'][1][i])/2-sum(j['mortises'][0][i])/2; want = [0, 0, 0]; want[i] = 1 if inn > 0 else -1; up = cq.Vector(0, 1, 0).cross(cq.Vector(*r)); sg = 1 if up.dot(cq.Vector(*want)) > 0 else -1      # outer face at the bottom
        o = [sum(post[0])/2, sum(j['mortises'][0][1])/2, sum(post[2])/2]; M = crop_section(s, [j['post'], j['rail']]+nb, o, (0, sg, 0), r, (-15.6, 40, -15.6, 15.6), x0-.6*k, y0-.6*k, k, None, wd)
        s.text(x0-17, y0+30*k+7.5, nm, 3, f='LB'); s.text(x0+86, y0+30*k+7.5, ('joints ' if len(js) > 1 else 'joint ')+' '.join(v['joint'] for v in js), 2.4)
        w = q['mortise_width']; a_, b_ = q['a_from_outer_face'], q['b_from_outer_face']; ed = [0, a_-w/2, a_+w/2, b_-w/2, b_+w/2, S]; Y = lambda v: y0+v*k; [s.line((x0-1, Y(e)), (x0-(8.2 if e else 15.7), Y(e)), 'dim') for e in ed]; chain(s, [Y(e) for e in ed], x0-7, k, [g2(d-c) for c, d in zip(ed, ed[1:])], True, 2.3)
        [s.line((x0-11, Y(c)), (x0-15.7, Y(c)), 'dim') for c in (a_, b_)]; s.dim((x0-14.5, Y(0)), (x0-14.5, Y(a_)), 0, g2(a_), h=2.3, angle=90, ext=False); s.dim((x0-14.5, Y(a_)), (x0-14.5, Y(b_)), 0, f"{g2(b_-a_)} {T['pair']}", h=2.1, angle=90, ext=False)
        xs = x0+30*k; s.dim((xs-q['tenon_length']*k, y0), (xs, y0), -5.5, f"{g2(q['tenon_length'])}", h=2.4, angle=0); s.dim((xs-q['mortise_depth']*k, y0), (xs, y0), -11.5, g2(q['mortise_depth']), h=2.4, angle=0, tol='mortise' if q['mortise_depth'] > 12 else '')
        s.text(xs+3, y0-4.6, f"tenons {g2(q['tenon_thickness'])} thick, slot {g2(q['slot_between_tenons'])}", 2.4); s.text(xs+3, y0-8.6, f"height {g2(q['tenon_height'])}, cutter {w:g} mm", 2.4)
        # face of the post, seen from the rail side, outer face on the left
        fx = x0+55*k+12; top = q['wood_above_mm'] != ''; fy = y0+30*k-(S+(0 if top else 4))*kf; lo = cp.JOINT_TYPES[typ]['LO']; TH_ = q['mortise_height']; yb = fy-4*kf
        if top: s.poly([(fx, yb), (fx, fy+S*kf), (fx+S*kf, fy+S*kf), (fx+S*kf, yb)], 'vis')
        else: s.line((fx, yb), (fx, fy+(S+4)*kf)); s.line((fx+S*kf, yb), (fx+S*kf, fy+(S+4)*kf)); s.line((fx-1.5, fy+(S+4)*kf), (fx+S*kf+1.5, fy+(S+4)*kf), 'phantom')
        s.line((fx-1.5, yb), (fx+S*kf+1.5, yb), 'phantom'); [s.line((fx-2, fy+e*kf), (fx+S*kf+2, fy+e*kf), 'hid') for e in ((0,) if top else (0, S))]
        for c, tx in ((a_, 'a'), (b_, 'b')):
            rr = w/2*kf; h2 = TH_/2*kf-rr; cx, cy = fx+c*kf, fy+(lo+TH_/2)*kf; P = [(cx+rr*math.cos(v), cy+h2+rr*math.sin(v)) for v in [math.pi*z/20 for z in range(21)]]+[(cx+rr*math.cos(v), cy-h2+rr*math.sin(v)) for v in [math.pi+math.pi*z/20 for z in range(21)]]; s.poly(P, 'vis', True); s.text(cx, cy-1.1, tx, 2.4, 'c', f='LB')
        xr = fx+S*kf; s.dim((xr, fy+lo*kf), (xr, fy+(lo+TH_)*kf), -7, g2(TH_), h=2.4, angle=90); s.dim((xr, fy), (xr, fy+lo*kf), -7, g2(lo), h=2.4, angle=90, side=-1); s.dim((xr, fy+(lo+TH_)*kf), (xr, fy+S*kf), -7, g2(S-lo-TH_), h=2.4, angle=90, side=1)
        s.text(fx-3, fy+S*kf/2, 'outer face', 2.2, 'c', 90)
    s.para(23, 43, [f'Two thin tenons instead of one thick one: about twice the glued cheek area in the same 30 mm section. Do not replace them by one tenon or by dowels.', f"Each tenon has {cp.FIT_T:.2f} mm total clearance in thickness and {cp.FIT_H:.2f} in height. Centre distance {T['pair']} on both sides.",
        f'Cutters: 6 mm, and 5 mm for CA and CB, upcut spiral, cutting length at least {ct.CLEN:g}. Ramp in, depth steps of at most 3 mm (6 mm cutter) or 2.5 mm (5 mm cutter), clear the chips after each step.', ct.SLOT_RULE,
        'Fallback without CNC, types A and B only, weaker, not calculated in detail: two loose tenons 6 x 40 side by side, same centre distance.'], 198, 2.2, bullet='1'); s.end()

def test_sheet(doc):
    """test pieces for the sample joints, slices of the real parts"""
    s = Sheet(doc, title='Test pieces 1: sample joints J01 and J09', de='Probestücke 1: Probeverbindungen J01 und J09', scale='1:2', qty='3 of each', size='see table'); E = {k: v for k, v in ex.TEST.items() if k <= 'TP5'}; sh = {k: ex.test_piece(k) for k in E}; sc = .5
    R = {k: ct.test_rows(k) for k in E}; f0 = lambda k: next(p for p in ct.pairs(R[k]))
    def bar(k, x0, y, faces, top=None):
        L = next(r['long'] for r in R[k] if r['type'] == 'BLANK')
        for n, (nv, lab) in enumerate(faces):
            yy = y+n*(S*sc+9); s.view([sh[k]], nv, (1, 0, 0), x0, yy, sc, True); s.text(x0+(26 if L > 100 else 12), yy+(1.6 if nv[2] < 0 or nv[1] < 0 else S*sc+1.6 if nv[2] > 0 else 1.6), lab, 2.3)
        return L
    # leg pieces
    s.text(23, 279, 'TP1   leg piece for J01, slice of P03 with the open end', 2.9, f='LB'); x0 = 40; y = 240; L = bar('TP1', x0, y, [((0, 1, 0), 'right face: long pair for TP2')]); s.view([sh['TP1']], (0, 0, 1), (1, 0, 0), x0, y+12, sc, True); s.text(x0+26, y+12+S*sc+1.6, 'rear face: short pair for the stub TP3', 2.3)
    m = [q for q in ct.pairs(R['TP1'])]; X = m[0][0]['X']; s.dim((x0, y-S*sc), (x0+X*sc, y-S*sc), -6, g2(X), angle=0); s.dim((x0, y-S*sc), (x0+L*sc, y-S*sc), -12.5, f'{L:g}', angle=0); s.dim((x0+X*sc, y-S*sc), (x0+L*sc, y-S*sc), -6, g2(L-X), angle=0, side=1)
    s.text(x0+L*sc+8, y-6, 'cuts: sheet 6, section E-E', 2.4)
    s.text(23, 199, 'TP4   post piece for J09, slice of P01 round the stretcher joint', 2.9, f='LB'); y = 188; L = bar('TP4', x0, y, [((0, 1, 0), 'front face: pair of type A in the middle')]); X = f0('TP4')[0]['X']; s.dim((x0, y-S*sc), (x0+X*sc, y-S*sc), -6, g2(X), angle=0); s.dim((x0, y-S*sc), (x0+L*sc, y-S*sc), -12.5, f'{L:g}', angle=0); s.text(x0+L*sc+8, y-6, 'cuts: sheet 4, section D-D', 2.4)
    s.text(23, 147, 'TP2   rail piece for J01, slice of P05 with the tenons T2', 2.9, f='LB'); y = 121; L = bar('TP2', x0, y, []); s.view([sh['TP2']], (0, 0, 1), (1, 0, 0), x0, y, sc, True); t = f0('TP2')[0]; s.dim((x0, y), (x0+L*sc, y), -6, f'{L:g}', angle=0); s.dim((x0+L*sc, y+4), (x0+(L+t['depth'])*sc, y+4), -10, g2(t['depth']), angle=0, side=1); s.text(x0+3, y+S*sc+1.6, 'seen from below, outer face at the lower edge; cuts: sheet 8, T2', 2.3)
    s.text(23, 101, 'TP5   rail piece for J09, slice of P11 with the tenons T1', 2.9, f='LB'); y = 75; L = bar('TP5', x0+11.5, y, []); s.view([sh['TP5']], (0, 0, 1), (1, 0, 0), x0+11.5, y, sc, True); t = f0('TP5')[0]; s.dim((x0+11.5, y), (x0+11.5+L*sc, y), -6, f'{L:g}', angle=0); s.dim((x0+11.5-t['depth']*sc, y+4), (x0+11.5, y+4), -10, g2(t['depth']), angle=0, side=-1); s.text(x0+14.5, y+S*sc+1.6, 'seen from below; cuts: sheet 13, T1', 2.3)
    s.text(23, 57, 'TP3   stub, slice of P08 with the tenons T1', 2.9, f='LB'); y = 35; xx = x0+4.5; s.view([sh['TP3']], (0, 0, 1), (1, 0, 0), xx, y, sc, True); t = f0('TP3')[0]; s.dim((xx, y), (xx+20, y), -6, '40', angle=0); s.dim((xx-t['depth']*sc, y+4), (xx, y+4), -10, g2(t['depth']), angle=0, side=-1); s.text(xx+26, y+5, 'seen from below; cuts: sheet 11, T1. Any ash offcut 30 x 30 will do.', 2.3)
    # pictures of the glued samples
    fr = lambda k: sh[k].moved(cq.Location((max(E[k]['x'][0], 0), 0, 0))).moved(ex.loc_local_to_frame(E[k]['part'])); up = cc.frame_to_cad(0.0001)
    def pic(ids, mv, x, y, sc_, n, tx):
        S_ = [(fr(k).translate(cq.Vector(*mv[k])) if k in mv else fr(k)).moved(cq.Location(cq.Plane(origin=(0, 0, 0), xDir=(1, 0, 0), normal=(0, -1, 0)))) for k in ids]; r = cq.Vector(0, 0, 1).cross(cq.Vector(*n)).normalized(); v, _ = hlr(S_, n, r.toTuple()); pts = [p for q in v for p in q]; ox = (min(p[0] for p in pts)+max(p[0] for p in pts))/2; oy = min(p[1] for p in pts); s.view(S_, n, r.toTuple(), x, y, sc_, org=(ox, oy)); return S_, r, cq.Vector(*n).normalized().cross(r), (ox, oy)
    s.text(258, 279, 'Glued sample J01: TP1 + TP3 first, then TP2', 2.9, f='LB'); pic(['TP1', 'TP2', 'TP3'], {}, 326, 206, .24, (.55, -.95, .5), '')
    s.text(258, 196, 'Glued sample J09: TP4 + TP5', 2.9, f='LB')
    p4 = cp.members()['P01']['box']; pic(['TP4', 'TP5'], {'TP5': (-(cp.SPAN+S), -DV['h'], 0)}, 326, 130, .24, (.95, -.55, .5), '')
    rows = [[k, t_['name'], t_['de'], str(t_['qty']), {'TP1': '30 x 30 x 200', 'TP2': '30 x 30 x 337 + 23', 'TP3': '30 x 30 x 40 + 9', 'TP4': '30 x 30 x 200', 'TP5': '30 x 30 x 337 + 23'}[k], t_['part']] for k, t_ in E.items()]
    s.table(258, 122, ['ID', 'Piece', 'Benennung', 'Qty', 'Size, mm', 'Slice of'], rows, [10, 30, 38, 9, 36, 20], al='cllclc', rh=4.8, h=2.25)
    s.para(258, 87, ['Nine sample joints in all: three J01, three J09 and three J03. The pieces for J03 and the test set-up are on sheet 20.', 'J01 as in the chair: push the waxed dummy tenon G11 for J01 into TP1, glue TP3, pull the dummy, glue TP2 a day later. In the vice the open leg end of TP1 points up.', 'Same boards, cutters, set-up, fit and glue as for the chair, or the test says nothing. Tolerances as on the part sheets.', 'The bucket hangs 300 from the shoulder. How to test and the limits: prototype protocol (docs/testing), part 2.', 'STEP files: cad/test_pieces. CNC rows: cnc/test_pieces.csv.'], 146, 2.4, bullet='1'); s.end()

def test2_sheet(doc):
    """test pieces for J03, the weakest corner: short pair of P06 into P01, with the long pair of P08 glued into the same place of the post"""
    s = Sheet(doc, title='Test pieces 2: sample joint J03', de='Probestücke 2: Probeverbindung J03', scale='1:2', qty='3 of each', size='see table'); ids = ('TP6', 'TP7', 'TP8'); sh = {k: ex.test_piece(k) for k in ids}; sc = .5; R = {k: ct.test_rows(k) for k in ids}; PR = {k: ct.pairs(R[k]) for k in ids}; LB = {k: next(r['long'] for r in R[k] if r['type'] == 'BLANK') for k in ids}; x0 = 40
    s.text(23, 279, 'TP6   post piece for J03, slice of P01 at the seat rails', 2.9, f='LB'); y = 240; X = PR['TP6'][0][0]['X']
    for yy, n, lab in ((y, (0, 1, 0), 'front face: long pair for the stub TP8'), (y+12, (0, 0, 1), 'right face: short pair for TP7')): s.view([sh['TP6']], n, (1, 0, 0), x0, yy, sc, True); s.text(x0+4, yy+(S*sc if yy > y else 0)+1.6, lab, 2.3)
    s.dim((x0, y-S*sc), (x0+X*sc, y-S*sc), -6, g2(X), angle=0); s.dim((x0, y-S*sc), (x0+LB['TP6']*sc, y-S*sc), -12.5, f"{LB['TP6']:g}", angle=0); s.text(x0+LB['TP6']*sc+8, y-6, 'cuts: sheet 4, section E-E', 2.4)
    s.text(23, 199, 'TP7   rail piece for J03, slice of P06 with the tenons T1', 2.9, f='LB'); y = 173; t = PR['TP7'][0][0]; xx = x0+t['depth']*sc; s.view([sh['TP7']], (0, 0, 1), (1, 0, 0), xx, y, sc, True); s.dim((xx, y), (xx+LB['TP7']*sc, y), -6, f"{LB['TP7']:g}", angle=0); s.dim((x0, y+4), (xx, y+4), -10, g2(t['depth']), angle=0, side=-1); s.text(xx+3, y+S*sc+1.6, 'seen from below, outer face at the lower edge; cuts: sheet 9, T1. The free end is a plain bar', 2.3)
    s.text(23, 152, 'TP8   stub, slice of P08 with the tenons T2', 2.9, f='LB'); y = 126; t = PR['TP8'][0][0]; s.view([sh['TP8']], (0, 0, 1), (1, 0, 0), x0, y, sc, True); s.dim((x0, y), (x0+LB['TP8']*sc, y), -6, f"{LB['TP8']:g}", angle=0); s.dim((x0+LB['TP8']*sc, y+4), (x0+(LB['TP8']+t['depth'])*sc, y+4), -10, g2(t['depth']), angle=0, side=1); s.text(x0+LB['TP8']*sc+22, y+5, 'seen from below, outer face at the lower edge; cuts: sheet 11, T2', 2.3)
    # the glued sample in the vice, front view 1:4 (frame coordinates, post upright)
    G = {k: ex.sample_in_frame(k) for k in ids}; k4 = .25; f0 = ex.TEST['TP6']['x'][0]; yv = 38; xv = 84; q = lambda e, f: (xv+e*k4, yv+(f-f0)*k4); s.text(23, 100, 'Test set-up, seen from the front, 1:4', 2.9, f='LB'); s.view(list(G.values()), (0, 0, 1), (1, 0, 0), xv, yv-f0*k4, k4)
    for sg in (-1, 1): e = sg*S/2; a, b = q(e, f0+4), q(e+sg*26, f0+60); s.rect(min(a[0], b[0]), a[1], max(a[0], b[0]), b[1], 'thin', fill=.85)
    s.leader(q(-S/2-20, f0+40), (q(-S/2-20, 0)[0]-6, yv+31), 'vice', 2.4, al='r'); xb = S/2+300; s.arrow(q(xb, 382), (0, -1), 3.4); s.line(q(xb, 415), q(xb, 384), 'vis'); s.text(q(xb, 0)[0]+3, q(0, 392)[1], 'bucket hangs here, the rail end drops', 2.4); s.dim(q(S/2, 445), q(xb, 445), 8, '300 from the shoulder', angle=0); s.leader(q(0, 430), (q(0, 0)[0]-14, q(0, 470)[1]), 'TP8 points at you', 2.4, True, al='r')
    # picture
    s.text(258, 279, 'Glued sample J03: TP6 + TP8 first, then TP7', 2.9, f='LB'); up = cq.Location(cq.Plane(origin=(0, 0, 0), xDir=(1, 0, 0), normal=(0, -1, 0))); S_ = [v.moved(up) for v in G.values()]; n = (.55, -.95, .5); r = cq.Vector(0, 0, 1).cross(cq.Vector(*n)).normalized(); v, _ = hlr(S_, n, r.toTuple()); pts = [p for q_ in v for p in q_]; s.view(S_, n, r.toTuple(), 326, 206, .24, org=((min(p[0] for p in pts)+max(p[0] for p in pts))/2, min(p[1] for p in pts)))
    s.table(258, 194, ['ID', 'Piece', 'Benennung', 'Qty', 'Size, mm', 'Slice of'], [[k, ex.TEST[k]['name'], ex.TEST[k]['de'], str(ex.TEST[k]['qty']), f"30 x 30 x {LB[k]:g}"+(f" + {g2(PR[k][0][0]['depth'])}" if k != 'TP6' else ''), ex.TEST[k]['part']] for k in ids], [10, 30, 38, 9, 36, 20], al='cllclc', rh=4.8, h=2.25)
    s.para(258, 167, ['J03 is the weakest corner of the chair: the tenons are only 9 mm long, because the long tenons of J07 run past behind them. TP8 belongs in the sample: its mortises weaken the post.', 'Section through this corner: sheet 15, detail 3.', 'Gluing, as in the chair: wax the short dummy tenon G11 for J03 and push it into the mortises for TP7. Glue TP8 into TP6 and clamp. Pull the dummy, see sheet J95-03. Glue TP7 a day later. Coat all sides of the tenons, also the rounded edges.',
        ct.SLOT_RULE, 'Same boards, cutters, set-up, fit, glue and hands as for the chair, or the test says nothing. Tolerances as on the part sheets. No paint.', 'Three samples. How to test and the limits: prototype protocol (docs/testing), part 2.', 'STEP files: cad/test_pieces. CNC rows: cnc/test_pieces.csv.'], 146, 2.4, bullet='1'); s.end()

def tol_sheet(doc):
    s = Sheet(doc, title='Tolerances, grain, surface', de='Toleranzen, Faserrichtung, Oberfläche', scale='none', size='all parts', mat='see text')
    rows = [('Everything not listed', 'ISO 2768-m', 'non-functional sizes'), ('Section of all 11 members', f"30.00 {T['section']}, {T['section_match']}", 'faces stay flush without sanding through'), ('Posts and legs, length', T['post_len'], 'the foot end is the datum; a length error shows only at the top'), ('Rails, shoulder to shoulder', f"340.00 {T['shoulder']}; {T['shoulder_match']}", 'keeps both side frames parallel and all shoulders closed'), ('Shoulders and foot ends, squareness', T['square'], 'closed joint line; the shoulder carries half of the joint moment'),
            ('Mortise, position along the leg', T['m_pos']+' from the foot end', 'the play in tenon height takes this up'), ('Pair, distance from the reference face', T['m_face'], 'flush faces'), ('Centre distance of a pair', f"12.00 or 9.00 {T['pair']}", 'mortises and tenons; if not, one tenon jams'), ('Mortise width, each', f"6.00 or 5.00 {T['m_w']}", 'load-bearing fit'), ('Tenon thickness, each', f"5.90 or 4.90 {T['t_t']}", 'clearance 0.05 to 0.15 for each tenon, PVAc needs a thin glue line'), ('Mortise length / tenon height', f"26.00 or 20.00 {T['m_l']}  /  25.80 or 19.80 {T['t_w']}", '0.20 to 0.40 play: the jigs set the height of the feet'), ('Mortise depth / tenon length', f"{T['m_d']}  /  {T['t_l']}", 'the tenon never touches the bottom'),
            ('Seat, length between the end faces', 'measured shoulder length of P05, P06, minus 0 to 0.20', 'paint included; a longer seat holds the shoulders open'), ('Gap in front of and behind the seat', 'table value ±0.4, both equal within 0.4', 'after painting; the table is at the lower left'), ('Seat, end faces and taper', T['seat_ang'], '0.10° = 0.06 mm over the 35 mm face'), ('Foot step left to right', f"{STEP_MM:.2f} {T['step']}", 'set by the closing jig; 0.15 mm changes the lean by 0.02°'), ('Foot plane, assembled', f"rocking gap 0 to {T['foot']}", 'feeler gauge on a flat surface; correct by sanding, see the guide'), ('Diagonals of the side frames', 'equal within 0.5', 'foot to the 445 mm mark on the other leg, nominal 598.4')]
    s.text(23, 279, 'Tolerance scheme for hand assembly', 3.4, f='LB'); yb = s.table(23, 276, ['Feature', 'Limit, mm', 'Reason'], rows, [64, 86, 102], al='lll', rh=5.1, h=2.4)
    s.para(23, yb-6, ['Principle: tight where the joint carries load (tenon thickness, shoulders), loose where position matters (tenon height, mortise depth). The board and the closing jig then set the geometry, not the sum of small errors in the mortises.',
        'Fit test: cut one pair of test mortises and one pair of test tenons from the same wood and measure them. Only the measured clearance decides: 0.05 to 0.15 mm for each tenon. By hand the dry pair goes in without force; light resistance is good. If it slides out by itself, measure it. Then set the tenon machine and cut the series.'], 238, 2.6, bullet='1')
    x = 283; s.text(x, 279, 'Finish and marking', 3.4, f='LB'); y = s.para(x, 272, ['Reference faces: outer face A and second face B as listed on each sheet. Mark every part with its ID in pencil on a tenon or inside a mortise, never on a visible face.',
        'Sanding: P150 to P180 with the grain, raise the grain and take it off, P320 between the coats. Do not sand mortise cheeks, tenons or shoulders.', 'Edges: free arrises R1, feet and upper ends R1, but sharp at every joint line. The seat front and rear arrises R0.8.', f"Finish: {bom.RED}, sprayed opaque with open pores: do not fill the grain, its texture stays visible. Satin, about 30 degrees gloss, one thin clear satin coat. Test on offcuts of the same boards. Alternative: {bom.BLACK_LINE}.",
        'Before gluing, first round the edges that end up in the seat gaps and sand. Then paint only what is hidden later: the front and rear edge of the seat with a strip of about 5 mm round the arris, the two seat ends (one thin coat, middle 70 mm bare) and the inner faces of P05 and P06.', 'The seat top and the underside stay masked. After gluing they get the same coats as the bars. So all visible faces look the same and the pores stay open. One film covers all joint lines.', 'In the seat gaps: at most three thin colour coats, no clear coat.', f'Mask tenons, shoulders, mortises, seat slots, glue faces and the 28 mm slots in P08 and P09. A tenon has only {cp.FIT_T:.2f} mm clearance in total, and three coats build about 0.05 to 0.10 mm on each face (own calculation).',
        'Delivery: if one shop does everything, see docs/manufacturing/shop_brief.pdf. For assembly at home: parts raw, sanded P150, unassembled, wrapped, with the test pieces.'], 121, 2.4, bullet='1')
    # seat glue-up sketch: flat-sawn boards, heart side up, so the ring arcs are centred above the board
    x, y0 = 286, 122; s.text(283, y0+34, 'Seat glue-up, end view of the boards', 2.9, f='LB'); xx = x; D = cp.SPAN-2*cp.SEAT_GAP
    for i, w in enumerate((40, 38, 40)):
        s.rect(xx, y0+6, xx+w, y0+24, 'vis'); cx, cy = xx+w/2+(i-1)*1.5, y0+24+9
        for j in range(4, 16):
            rr = j*2.6; arc = LineString([(cx+rr*math.cos(t), cy+rr*math.sin(t)) for t in [math.pi+math.pi*q/60 for q in range(61)]]).intersection(box(xx, y0+6, xx+w, y0+24))
            for q in (arc.geoms if hasattr(arc, 'geoms') else [arc]):
                if q.geom_type == 'LineString' and q.length > .5: s.poly(list(q.coords), 'hatch')
        xx += w
    s.text(x+59, y0+26, 'top face: the best arched figure up (heart side drawn up)', 2.4, 'c'); s.dim((x, y0+6), (xx, y0+6), -6, f'about 355 wide before trimming to {D:g}, 2 or 3 boards', h=2.4, angle=0); s.text(x+59, y0-6.5, 'grain runs into the page: left to right in the chair', 2.4, 'c')
    s.text(283, 104, 'Seat movement across the grain', 2.9, f='LB'); s.para(283, 98.5, [f"Flat-sawn boards move across the grain for each 1 % of wood moisture: European ash {cp.MOVE['European ash'][0]*100:.2f} % ({cp.MOVE['European ash'][0]*D:.1f} mm over {D:g} mm), American white ash {cp.MOVE['American white ash'][0]*100:.2f} % ({cp.MOVE['American white ash'][0]*D:.1f} mm). In dry winter air (35 % humidity) each gap opens to about {bom.gap_dry('European ash'):.1f} mm (European) or {bom.gap_dry('American white ash'):.1f} mm (American). In damp air (60 %) it closes to about {cp.GAP_MIN:g} mm. Never fill the gap and never glue the outer four tenons into the rails."], 121, 2.5)
    s.text(23, 132, 'Blanks to order', 3.4, f='LB'); rows = [('Rear posts P01, P02', 2, '35 x 35 x 830', '30 x 30 x 800', 'leave 30 mm at the top until the mortise is cut'), ('Front legs P03, P04', 2, '35 x 35 x 475', '30 x 30 x 445', 'same'), ('Rails P05 to P11', 7, '35 x 35 x 400', '30 x 30 x '+' or '.join(f'{v:g}' for v in sorted({cp.SPAN+sum(j['length'] for j in cp.joints() if j['rail'] == r_) for r_ in cp.JOINT_TABLE}, reverse=True)), 'over the tenons'), ('Seat P12', 1, '400 x 355 x 40', f'352 x {D:g} x 34.8 or 29.5', f'grain along the 400; see sheets 14 and {ALT_NO}')]
    s.table(23, 128, ['Part', 'Qty', 'Rough size, mm', 'Finished, mm', 'Note'], rows, [42, 10, 42, 46, 82], al='lcccl', rh=5.1, h=2.45); s.para(23, 95, ['Choose straight-grained pieces for P01 to P05 first. All pieces for one chair from the same board if possible, so that weight and movement are even.', 'Rest the wood for at least a week in the room where the chair will be glued.', 'Growth rings of the legs: any direction, but put the plainer, flat-sawn faces to the front where you have the choice only if they match across P03, P04 and P05.'][:2], 220, 2.6, bullet='1')
    s.text(23, 74, 'Seat depth: cut the bare wood by kind of ash and moisture', 3.4, f='LB'); yb = s.table(23, 70.5, ['Wood moisture on the day of cutting']+[f'{m} %' for m in bom.MCS], [r_ for w, _ in bom.WOODS for q in [[bom.seat_row(m, w) for m in bom.MCS]] for r_ in ([f'{w}: cut the bare wood to, mm']+[f'{v[2]:.1f}' for v in q], [f'{w}: gap front and rear after painting, mm']+[f'{v[0]:.1f}' for v in q])], [90]+[21]*5, al='lccccc', rh=5.1, h=2.4)
    s.para(23, yb-5.5, [f'Measure the moisture on the day of cutting, in three places on each board. US hardwood is usually at 6 to 8 %, wood dried in Europe at 8 to 9 %.', f'The drawn depth {D:g} mm is the painted size for European ash at 9 % or American white ash at 8 %. Paint on the seat edge and on the rail takes about {bom.PAINT_GAP[0]:g} to {bom.PAINT_GAP[1]:g} mm of each gap, so the bare wood is cut {bom.CUT_LESS:g} mm shallower. This holds for at most three thin coats.'], 200, 2.6, bullet='1'); s.end()

def template_page(doc, option=False):
    s = Sheet(doc, frame=False); K = dict(CUT='sec', MORTISE='vis', TENON='vis', HIDDEN='hid', DIM='dim')
    for kind, a in dx.template_items(option):
        if kind == 'rect': s.poly([(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])], K[a[4]], True)
        elif kind == 'slot':
            cx, cy, lg, w, lay = a[:5]; r = w/2; h = lg/2-r; P = [(h+r*math.cos(t), r*math.sin(t)) for t in [-math.pi/2+math.pi*i/20 for i in range(21)]]; P += [(-x, -y) for x, y in P]; P = [(cx-y, cy+x) if len(a) > 5 and a[5] else (cx+x, cy+y) for x, y in P]; s.poly(P, K[lay], True)
        elif kind == 'poly': s.poly(a[0], K[a[1]], True)
        elif kind == 'line': s.line(a[0], a[1], K[a[2]])
        elif kind == 'text': s.text(a[1], a[2], a[0], a[3]*.93, a[4], a[5] if len(a) > 5 else 0)
    s.end()
SHEETS = [ga_sheet, frame_sheet, exploded_sheet]+[lambda d, p=p: post_sheet(d, p) for p in ('P01', 'P02', 'P03', 'P04')]+[lambda d, p=p: rail_sheet(d, p) for p in ('P05', 'P06', 'P07', 'P08', 'P09', 'P10')]+[seat_sheet, lambda d: seat_sheet(d, ex.ALT), joints_sheet, joints2_sheet, tol_sheet, types_sheet, test_sheet, test2_sheet]; EXTRA = 1      # the sheet of the other seat version follows sheet 14 and does not count
def main(only=None):
    os.makedirs(f'{ROOT}/drawings', exist_ok=True); p = f'{ROOT}/drawings/chair_drawings.pdf'; d = Doc(p, '9.5° chair, workshop drawings', 'A3 landscape, first-angle projection, mm'); d.total = len(SHEETS)-EXTRA
    for i, f in enumerate(SHEETS):
        if only and i+1 not in only: d.n += i != 14; continue      # only = positions in the PDF; position 15 is sheet 14E
        f(d)
    pr = d.save(); q = Doc(f'{ROOT}/drawings/marking_template_A3.pdf', 'Marking template 1:1, A3', 'print at 100 %'); template_page(q); template_page(q, True); pr += ['template '+x for x in q.save()]
    print(f'{len(SHEETS)} sheets (1 to {len(SHEETS)-EXTRA} and {ct.SEAT_SHEET[ex.ALT]}) -> drawings/chair_drawings.pdf, 2 pages -> drawings/marking_template_A3.pdf'); print(f'layout check: {len(pr)} overlaps'); [print('  ', x) for x in pr]; return pr
if __name__ == '__main__': main([int(a) for a in sys.argv[1:]] or None)
