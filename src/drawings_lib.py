"""Small drafting library: hidden-line views from the CAD solids (OpenCascade HLR), true sections, ISO style dimensions, title block, overlap check.
All sheet coordinates are millimetres, origin at the lower left corner of an A3 landscape sheet."""
import os, sys, math, datetime, functools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cadquery as cq
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from shapely.geometry import Polygon, LineString, MultiLineString, box
from shapely import affinity
def _font_paths():
    lin = '/usr/share/fonts/truetype/liberation/LiberationSans-'
    if os.path.exists(lin+'Regular.ttf'):
        return dict(L=lin+'Regular.ttf', LB=lin+'Bold.ttf', LI=lin+'Italic.ttf', LBI=lin+'BoldItalic.ttf')
    mac = '/System/Library/Fonts/Supplemental/Arial'
    if os.path.exists(mac+'.ttf'):
        return dict(L=mac+'.ttf', LB=mac+' Bold.ttf', LI=mac+' Italic.ttf', LBI=mac+' Bold Italic.ttf')
    raise FileNotFoundError('Neither LiberationSans nor macOS Arial TTF fonts found')
_FP = _font_paths()
for n in ('L', 'LB', 'LI'): pdfmetrics.registerFont(TTFont(n, _FP[n]))
MM = 72/25.4; W, H = 420., 297.
LT = dict(vis=(.45, None), sec=(.6, None), hid=(.2, (2.2, 1.1)), cen=(.15, (7, 1.2, 1, 1.2)), dim=(.15, None), thin=(.2, None), hatch=(.12, None), cut=(.35, (9, 1.5, 1.5, 1.5)), frame=(.6, None), phantom=(.18, (6, 1.2, 1, 1.2, 1, 1.2)))
unit = lambda a, b: (lambda d: ((b[0]-a[0])/d, (b[1]-a[1])/d))(math.dist(a, b) or 1)

# ---------- projection ----------
def _poly(e, tol=.02):
    if e.geomType() == 'LINE': return [e.startPoint().toTuple()[:2], e.endPoint().toTuple()[:2]]
    n = max(8, int(e.Length()/1.5)+2) if e.Length() < 200 else 120; return [p.toTuple()[:2] for p in e.positions([i/n for i in range(n+1)])]
_cache = {}
def hlr(shapes, n, r, hidden=False, key=None):
    """hidden-line projection. n = direction towards the viewer, r = direction that points right on paper. returns (visible, hidden) polylines in model mm"""
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
    from OCP.BRepLib import BRepLib
    if key is not None and (key, tuple(n), tuple(r)) in _cache: return _cache[(key, tuple(n), tuple(r))]
    a = HLRBRep_Algo(); [a.Add(s.wrapped) for s in shapes]; a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n), gp_Dir(*r)))); a.Update(); a.Hide(); q = HLRBRep_HLRToShape(a); out = []
    for names in (('VCompound', 'OutLineVCompound'), ('HCompound', 'OutLineHCompound')):
        L = []
        for m in names:
            c = getattr(q, m)()
            if c is not None and not c.IsNull(): BRepLib.BuildCurves3d_s(c); L += [_poly(e) for e in cq.Shape.cast(c).Edges() if e.Length() > .02]
        out.append(L)
    if key is not None: _cache[(key, tuple(n), tuple(r))] = out
    return out
def section(solid, o, n, r, size=2000):
    """cut face(s) of a solid with the plane (o, n). returns list of (outer, [holes]) polygons in the plane, coordinates along r and n x r measured from o"""
    pl = cq.Plane(origin=tuple(o), xDir=tuple(r), normal=tuple(n)); f = cq.Workplane(pl).rect(size, size).extrude(1).faces(cq.selectors.DirectionMinMaxSelector(cq.Vector(*n), False)).val()
    c = solid.intersect(f); out = []
    for q in c.Faces():
        W_ = lambda w: [pl.toLocalCoords(p).toTuple()[:2] for p in _wire(w)]
        out.append((W_(q.outerWire()), [W_(w) for w in q.innerWires()]))
    return out
def _wire(w):
    P = []
    for e in _ordered(w): P += e
    return P
def _ordered(w):
    from OCP.BRepTools import BRepTools_WireExplorer
    x = BRepTools_WireExplorer(w.wrapped); out = []
    while x.More():
        e = cq.Edge(x.Current()); n = 1 if e.geomType() == 'LINE' else 14; pts = [e.positionAt(i/n) for i in range(n+1)]; from_v = cq.Vertex(x.CurrentVertex()).toTuple()
        if (pts[0]-cq.Vector(*from_v)).Length > (pts[-1]-cq.Vector(*from_v)).Length: pts = pts[::-1]
        out.append(pts[:-1]); x.Next()
    return out

def _unique(P, minus=None):
    """merge overlapping and duplicate segments; hidden lines that lie under visible ones are dropped"""
    from shapely.ops import unary_union, linemerge
    L = [LineString([(round(x, 3), round(y, 3)) for x, y in p]) for p in P if len(p) > 1]; L = [q for q in L if q.length > .02]
    if not L: return []
    g = unary_union(L)
    if minus:
        M = [LineString(p) for p in minus if len(p) > 1]; g = g.difference(unary_union(M).buffer(.05)) if M else g
    if g.is_empty: return []
    g = linemerge(g) if g.geom_type == 'MultiLineString' else g; g = [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'LineString' and q.length > .08]
    return [list(q.simplify(.004).coords) for q in g]
# ---------- sheet ----------
class Doc:
    def __init__(s, path, title, subject=''):
        s.c = canvas.Canvas(path, pagesize=(W*MM, H*MM), pageCompression=1); s.c.setTitle(title); s.c.setSubject(subject); s.c.setAuthor('generated from src/'); s.path = path; s.n = 0; s.problems = []; s.total = 0
    def save(s): s.c.save(); return s.problems
class Sheet:
    def __init__(s, doc, **tb):
        s.d = doc; s.c = doc.c; lab = tb.get('label'); doc.n += 0 if lab else 1; s.T = []; s.L = []; s.tb = tb; s.no = lab or doc.n;      # label: extra sheet that does not count, e.g. '14E'
        s.c.saveState(); s.c.scale(MM, MM); s.quiet = False
        if tb.get('frame', True): s.frame(); s.c.bookmarkPage(f'p{s.no}'); s.c.addOutlineEntry(f"{s.number()}  {tb.get('title', '')}", f'p{s.no}', 0)
    # -- primitives --
    def style(s, k):
        w, d = LT[k]; s.c.setLineWidth(w); s.c.setDash(*( (list(d), 0) if d else ([], 0))); s.c.setLineCap(1 if not d else 0); s.c.setLineJoin(1); s.c.setStrokeGray(0)
    def line(s, a, b, k='vis', reg=True):
        s.style(k); s.c.line(a[0], a[1], b[0], b[1]); (s.L.append((a, b, k)) if reg else None)
    def poly(s, P, k='vis', close=False, reg=True, fill=None):
        s.style(k); p = s.c.beginPath(); p.moveTo(*P[0]); [p.lineTo(*q) for q in P[1:]]; (p.close() if close else None)
        if fill is not None: s.c.setFillGray(fill)
        s.c.drawPath(p, stroke=1, fill=1 if fill is not None else 0); s.c.setFillGray(0)
        if reg: Q = list(P)+([P[0]] if close else []); s.L += [(a, b, k) for a, b in zip(Q, Q[1:])]
    def rect(s, x0, y0, x1, y1, k='vis', fill=None): s.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], k, True, fill=fill)
    def circle(s, x, y, r, k='vis', fill=None):
        s.style(k); (s.c.setFillGray(fill) if fill is not None else None); s.c.circle(x, y, r, stroke=1, fill=1 if fill is not None else 0); s.c.setFillGray(0)
    def tw(s, t, h=2.8, f='L'): return pdfmetrics.stringWidth(t, f, h*1.38)
    def text(s, x, y, t, h=2.8, al='l', rot=0, f='L', reg=True, bg=False):
        """h = height of capital letters in mm. (x, y) = baseline start / centre / end"""
        t = str(t); w = s.tw(t, h, f); dx = dict(l=0, c=-w/2, r=-w)[al]
        b = affinity.translate(affinity.rotate(box(dx, -.22*h if any(ch in t for ch in 'gjpqyQ,;()ß§') else 0, dx+w, h*1.02), rot, origin=(0, 0)), x, y)
        if bg: s.c.setFillGray(1); q = b.buffer(.5).bounds; s.c.rect(q[0], q[1], q[2]-q[0], q[3]-q[1], stroke=0, fill=1); s.c.setFillGray(0)
        s.c.saveState(); s.c.translate(x, y); s.c.rotate(rot); s.c.setFont(f, h*1.38); s.c.drawString(dx, 0, t); s.c.restoreState(); (s.T.append((b, t, bg)) if reg else None); return w
    def para(s, x, y, t, w, h=2.6, lead=1.65, f='L', bullet=None, start=1):
        """wrapped text, returns the y below it"""
        for i, par in enumerate(t if isinstance(t, (list, tuple)) else [t]):
            words = par.split(); cur = ''; first = True; ind = 0 if bullet is None else 3.6
            if bullet == '1': s.text(x, y, f'{i+start}', h, f='LB')
            elif bullet: s.text(x, y, bullet, h)
            for wd in words+[None]:
                if wd is not None and s.tw((cur+' '+wd).strip(), h, f) <= w-ind: cur = (cur+' '+wd).strip(); continue
                s.text(x+ind, y, cur, h, f=f); y -= h*lead; cur = wd or ''
            y -= h*.35 if len(t) > 1 and not isinstance(t, str) else 0
        return y
    def arrow(s, p, d, size=2.4, k='dim'):
        """filled arrow head with its tip at p, pointing along d"""
        n = (-d[1], d[0]); a = size; b = size*.17; c = s.c.beginPath(); c.moveTo(*p); c.lineTo(p[0]-d[0]*a+n[0]*b, p[1]-d[1]*a+n[1]*b); c.lineTo(p[0]-d[0]*a-n[0]*b, p[1]-d[1]*a-n[1]*b); c.close(); s.c.setFillGray(0); s.c.setDash([], 0); s.c.drawPath(c, stroke=0, fill=1)
    # -- dimensions --
    def dim(s, a, b, off, text=None, scale=1., tol='', h=2.6, side=0, ext=True, gap=1., angle=None, dec=2, pre='', reg_ext=True, bg=False):
        """aligned dimension between sheet points a and b. off = signed distance of the dimension line to the left of a->b. angle fixes the direction (0 or 90 for projected sizes)"""
        d = unit(a, b) if angle is None else (math.cos(math.radians(angle)), math.sin(math.radians(angle))); n = (-d[1], d[0])
        pa = (a[0]+n[0]*off, a[1]+n[1]*off); t = (b[0]-pa[0])*d[0]+(b[1]-pa[1])*d[1]; pb = (pa[0]+d[0]*t, pa[1]+d[1]*t)
        if t < 0: d = (-d[0], -d[1])
        ln = abs(t); val = ln/scale; txt = pre+(text if text is not None else f'{val:.{dec}f}'.rstrip('0').rstrip('.') if dec else f'{val:.0f}')+(f' {tol}' if tol else '')
        for p, q in ((a, pa), (b, pb)):
            L = math.dist(p, q)
            if ext and L > gap: u = unit(p, q); s.line((p[0]+u[0]*gap, p[1]+u[1]*gap), (q[0]+u[0]*1.2, q[1]+u[1]*1.2), 'dim', reg_ext)
        w = s.tw(txt, h); inside = ln > 6.; fits = w < ln-.8 and ln > 3.
        if inside: s.line(pa, pb, 'dim'); s.arrow(pa, (-d[0], -d[1])); s.arrow(pb, d)
        else: s.line((pa[0]-d[0]*4.5, pa[1]-d[1]*4.5), (pb[0]+d[0]*4.5, pb[1]+d[1]*4.5), 'dim'); s.arrow(pa, d); s.arrow(pb, (-d[0], -d[1]))
        ang = math.degrees(math.atan2(d[1], d[0])); ang = ang if -89.9 < ang <= 90.1 else ang-180 if ang > 0 else ang+180
        up = (-math.sin(math.radians(ang)), math.cos(math.radians(ang))); g = .9
        if fits and side == 0: m = ((pa[0]+pb[0])/2+up[0]*g, (pa[1]+pb[1])/2+up[1]*g); s.text(m[0], m[1], txt, h, 'c', ang, bg=bg)
        else:
            sd = side or 1; e, dd = (pb, d) if sd > 0 else (pa, (-d[0], -d[1])); o = 5.2 if not inside else 1.; tail = (e[0]+dd[0]*(o+w+1), e[1]+dd[1]*(o+w+1)); s.line(e, tail, 'dim'); st = (e[0]+dd[0]*(o+w/2+.3)+up[0]*g, e[1]+dd[1]*(o+w/2+.3)+up[1]*g); s.text(st[0], st[1], txt, h, 'c', ang, bg=bg)
        return txt
    def run(s, x0, y, xs, yd, scale, labels=None, h=2.6, down=True, minsep=4.2, zero=True):
        """running (ordinate) dimensions along X from a common origin, text turned by 90 degrees"""
        sg = -1 if down else 1; s.circle(x0, yd, .8, 'dim'); X = [x0+v*scale for v in xs]; s.line((x0, yd), (X[-1], yd), 'dim'); pos = list(X)
        for i in range(1, len(pos)): pos[i] = max(pos[i], pos[i-1]+minsep)
        s.line((x0, y+sg), (x0, yd+sg*1), 'dim'); (s.text(x0+h/2, yd+sg*2.4, '0', h, 'r' if down else 'l', 90) if zero else None)
        for i, (v, x) in enumerate(zip(xs, X)): s.line((x, y+sg), (x, yd+sg*.8), 'dim'); s.arrow((x, yd), (1, 0)); (s.line((x, yd+sg*.8), (pos[i], yd+sg*2.), 'dim') if pos[i] != x else None); s.text(pos[i]+h/2, yd+sg*2.4, (labels[i] if labels else f'{v:.2f}'.rstrip('0').rstrip('.')), h, 'r' if down else 'l', 90)
    def leader(s, p, q, t, h=2.6, dot=False, al=None, lines=None, f='L'):
        """leader from the feature p to the text at q (horizontal shoulder)"""
        t = lines or [t]; w = max(s.tw(x, h, f) for x in t); right = q[0] >= p[0] if al is None else al == 'l'; s.line(p, q, 'dim'); e = (q[0]+(w+1.5 if right else -w-1.5), q[1]); s.line(q, e, 'dim')
        if dot: s.circle(p[0], p[1], .5, 'dim', 0)
        else: s.arrow(p, unit(q, p))
        for i, x in enumerate(t): s.text(q[0]+(1 if right else -1), q[1]+.9 if i == 0 else q[1]-i*h*1.55+.0, x, h, 'l' if right else 'r', f=f)
    def angle(s, v, a0, a1, r, t, h=2.8, tpos=None, ext=None):
        """angular dimension with vertex v from a0 to a1 (degrees, anticlockwise)"""
        P = [(v[0]+r*math.cos(math.radians(a0+(a1-a0)*i/40)), v[1]+r*math.sin(math.radians(a0+(a1-a0)*i/40))) for i in range(41)]; s.poly(P, 'dim')
        if r*math.radians(abs(a1-a0)) > 6: s.arrow(P[0], unit(P[2], P[0])); s.arrow(P[-1], unit(P[-3], P[-1]))
        else:
            for p, a, sg in ((P[0], a0, -1), (P[-1], a1, 1)): tt = (-math.sin(math.radians(a))*sg, math.cos(math.radians(a))*sg); q = (p[0]+tt[0]*5, p[1]+tt[1]*5); s.line(p, q, 'dim'); s.arrow(p, (-tt[0], -tt[1]))
        for a, e in zip((a0, a1), ext or (0, 0)):
            if e: s.line((v[0]+e*math.cos(math.radians(a)), v[1]+e*math.sin(math.radians(a))), (v[0]+(r+1.5)*math.cos(math.radians(a)), v[1]+(r+1.5)*math.sin(math.radians(a))), 'dim')
        m = tpos or (v[0]+(r+1.5)*math.cos(math.radians((a0+a1)/2)), v[1]+(r+1.5)*math.sin(math.radians((a0+a1)/2))); s.text(m[0], m[1], t, h, 'c' if tpos is None else 'l')
    def balloon(s, p, q, t, r=4.2):
        u = unit(q, p); s.line((q[0]+u[0]*r, q[1]+u[1]*r), p, 'dim'); s.circle(p[0], p[1], .55, 'dim', 0); s.circle(q[0], q[1], r, 'thin', 1); s.text(q[0], q[1]-1.2, t, 2.5, 'c', f='LB')
    def datum(s, p, d, t):
        """ISO 5459 datum triangle at p on a face, box in direction d"""
        n = (-d[1], d[0]); c = s.c.beginPath(); c.moveTo(p[0]+n[0]*1.4, p[1]+n[1]*1.4); c.lineTo(p[0]-n[0]*1.4, p[1]-n[1]*1.4); c.lineTo(p[0]+d[0]*2.4, p[1]+d[1]*2.4); c.close(); s.c.setFillGray(0); s.c.drawPath(c, stroke=0, fill=1)
        e = (p[0]+d[0]*5, p[1]+d[1]*5); s.line((p[0]+d[0]*2.4, p[1]+d[1]*2.4), e, 'dim'); m = (e[0]+d[0]*2.3, e[1]+d[1]*2.3); s.rect(m[0]-2.3, m[1]-2.3, m[0]+2.3, m[1]+2.3, 'thin'); s.text(m[0], m[1]-1.35, t, 2.8, 'c', f='LB')
    def grain(s, a, b, t='grain / Faser'):
        s.line(a, b, 'thin'); u = unit(a, b); s.arrow(b, u, 3); s.arrow(a, (-u[0], -u[1]), 3); ang = math.degrees(math.atan2(u[1], u[0])); s.text((a[0]+b[0])/2-u[1]*1., (a[1]+b[1])/2+u[0]*1., t, 2.4, 'c', ang, f='LI')
    def hatch(s, outer, holes=(), ang=45, sp=2.2):
        P = Polygon(outer, holes).buffer(0); c = P.centroid; D = 600; a = math.radians(ang); segs = []
        for i in range(-int(D/sp), int(D/sp)):
            o = (c.x-math.sin(a)*i*sp, c.y+math.cos(a)*i*sp); L = LineString([(o[0]-D*math.cos(a), o[1]-D*math.sin(a)), (o[0]+D*math.cos(a), o[1]+D*math.sin(a))])
            if not L.intersects(P): continue
            g = L.intersection(P); segs += [list(q.coords) for q in (g.geoms if isinstance(g, MultiLineString) or hasattr(g, 'geoms') else [g]) if q.length > .05] if not g.is_empty else []
        for q in segs: s.line(q[0], q[-1], 'hatch')
    def cutmark(s, p, d, t, l=4.):
        """section line end at p, viewing direction d"""
        s.line(p, (p[0]+d[0]*l, p[1]+d[1]*l), 'dim'); s.arrow((p[0]+d[0]*l, p[1]+d[1]*l), d, 2.6); s.text(p[0]+d[0]*(l+1)+(-0. if d[0] == 0 else 0), p[1]+d[1]*(l+1.2)-(2.6 if d[1] < 0 else 0), t, 3.2, 'c', f='LB')
    def view(s, shapes, n, r, x, y, scale, hidden=False, key=None, org=(0, 0), k='vis'):
        """draw a hidden-line view with the model point org (view coordinates) at sheet (x, y). returns the mapping function for view coordinates"""
        v, hd = hlr(shapes, n, r, hidden, key); M = lambda p: (x+(p[0]-org[0])*scale, y+(p[1]-org[1])*scale)
        if hidden: [s.poly([M(p) for p in P], 'hid') for P in _unique(hd, v)]
        [s.poly([M(p) for p in P], k) for P in _unique(v)]; return M
    def sect(s, polys, x, y, scale, ang=45, sp=2.2, org=(0, 0), hatch=True):
        for o, hs in polys:
            M = lambda p: (x+(p[0]-org[0])*scale, y+(p[1]-org[1])*scale); O = [M(p) for p in o]; HS = [[M(p) for p in q] for q in hs]; (s.hatch(O, HS, ang, sp) if hatch else None); s.poly(O, 'sec', True); [s.poly(q, 'sec', True) for q in HS]
    def table(s, x, y, head, rows, widths, h=2.4, rh=4.6, al=None, hh=None):
        """y = top edge. returns the y of the bottom edge"""
        hh = hh or rh; X = [x]; [X.append(X[-1]+w) for w in widths]; n = len(rows); yb = y-hh-n*rh; s.c.setFillGray(.9); s.c.rect(x, y-hh, X[-1]-x, hh, stroke=0, fill=1); s.c.setFillGray(0)
        for i in range(n+2): yy = y if i == 0 else y-hh-(i-1)*rh; s.line((x, yy), (X[-1], yy), 'thin')
        for q in X: s.line((q, y), (q, yb), 'thin')
        for j, t in enumerate(head):
            ls = str(t).split('\n'); [s.text((X[j]+X[j+1])/2, y-hh/2-h/2+(len(ls)-1)*h*.72-i*h*1.44, q, h, 'c', f='LB') for i, q in enumerate(ls)]
        for i, r in enumerate(rows):
            for j, t in enumerate(r):
                if t == '': continue
                a = (al[j] if al else 'c'); tx = dict(l=X[j]+1, c=(X[j]+X[j+1])/2, r=X[j+1]-1)[a]; s.text(tx, y-hh-i*rh-rh/2-h/2, t, h, a)
        return yb
    # -- title block --
    def number(s): return s.tb.get('num') or (f'C95-{s.no}' if isinstance(s.no, str) else f'C95-{s.no:02d}')
    def frame(s):
        s.rect(20, 10, W-10, H-10, 'frame')
        for x in (W/2,): s.line((x, 5), (x, 10), 'thin'); s.line((x, H-10), (x, H-5), 'thin')
        t = s.tb; x0 = W-10-180; y0 = 10; h = 36; s.rect(x0, y0, x0+180, y0+h, 'frame'); L = lambda a, b: s.line(a, b, 'thin'); T = s.text
        L((x0, y0+20), (x0+180, y0+20)); L((x0, y0+10), (x0+180, y0+10)); L((x0+128, y0+10), (x0+128, y0+h))
        for q in (46, 62, 90, 128, 156): L((x0+q, y0), (x0+q, y0+10))
        for q in (45, 90): L((x0+q, y0+10), (x0+q, y0+20))
        cap = lambda x, y, c, v, f='L', h=2.8: (T(x+1, y+6.9, c, 1.8), T(x+1, y+2.2, v, h, f=f))
        T(x0+1.5, y0+32.3, 'title / Benennung', 1.8); T(x0+2, y0+26.6, t.get('title', ''), 4, f='LB'); T(x0+2, y0+21.8, t.get('de', ''), 3)
        T(x0+129, y0+32.3, 'drawing no.', 1.8); T(x0+130, y0+26, s.number(), 4.4, f='LB'); T(x0+130, y0+21.6, f"part {t['part']}" if t.get('part') else '9.5° chair, private copy', 2.6)
        cap(x0, y0+10, 'material / Werkstoff', t.get('mat', 'European ash')); cap(x0+45, y0+10, 'quantity / Anzahl', t.get('qty', '1')); cap(x0+90, y0+10, 'finished size', t.get('size', ''), h=2.5)
        # first-angle symbol: truncated cone, side view left, circles right
        cx, cy = x0+139, y0+15; s.poly([(cx-6, cy-1.5), (cx-6, cy+1.5), (cx, cy+3), (cx, cy-3)], 'thin', True); s.circle(cx+7, cy, 3, 'thin'); s.circle(cx+7, cy, 1.5, 'thin'); s.line((cx-7.5, cy), (cx+1.5, cy), 'cen', False); s.line((cx+3, cy), (cx+11, cy), 'cen', False); s.line((cx+7, cy-4), (cx+7, cy+4), 'cen', False)
        T(x0+152, y0+15.6, 'first angle', 2.2); T(x0+152, y0+12.2, 'ISO 5456-2', 2.2)
        cap(x0, y0, 'scale / Maßstab', t.get('scale', '1:1')); cap(x0+46, y0, 'units', 'mm'); cap(x0+62, y0, 'general tol.', 'ISO 2768-m'); cap(x0+90, y0, 'date / revision', datetime.date.today().isoformat()+'  '+t.get('rev', 'B')); cap(x0+128, y0, 'sheet', f"{s.no} of {s.d.total or '?'}"); cap(x0+156, y0, 'format', 'A3')
    def end(s):
        """overlap check, then close the page"""
        P = []; B = [(b.buffer(-.12), t, bg) for b, t, bg in s.T]; page = box(4, 4, W-4, H-4)
        for i, (a, t, _) in enumerate(B):
            if not page.contains(a): P.append(f'outside the sheet: "{t}"')
            P += [f'text on text: "{t}" / "{u}"' for b, u, _ in B[i+1:] if a.intersects(b)]
        from shapely.strtree import STRtree
        segs = [LineString([a, b]) for a, b, _ in s.L if math.dist(a, b) > 1e-6]; ks = [k for a, b, k in s.L if math.dist(a, b) > 1e-6]
        if segs:
            tr = STRtree(segs)
            for a, t, bg in B:
                if bg: continue
                hit = {ks[i] for i in tr.query(a) if segs[i].intersects(a)}
                if hit: P.append(f'line through text: "{t}" {sorted(hit)}')
        s.d.problems += [f'sheet {s.no}: {p}' for p in P]; s.c.restoreState(); s.c.showPage()
