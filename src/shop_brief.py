"""Turnkey shop brief for ONE furniture maker / CNC shop that cuts, mills, tests, glues, paints and delivers the finished chair (Version 3: loose twin tenons + structural epoxy + flat-cut 10 deg feet).
Writes docs/manufacturing/shop_brief.md and docs/manufacturing/shop_brief.pdf (US Letter, dual mm/in).
Run:  python src/shop_brief.py"""
import os, sys, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair_params as cp, chair_cad as cc, export_cad as ex, cnc_tables as ct, bom, drawings_docs as dd
from drawings_lib import hlr, _unique, _poly
import cadquery as cq
from reportlab.pdfgen import canvas
from reportlab.pdfbase.pdfmetrics import registerFontFamily, stringWidth
from reportlab.lib.colors import HexColor, black, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
ROOT = ex.ROOT; OUT = f'{ROOT}/docs/manufacturing'; T = ct.TOL; S = cp.S; JT = cp.JOINT_TYPES; Q = dd.samples(); US, EU = dd.US, dd.EU
g = dd.g; inch = lambda v, n=2: f'{v/25.4:.{n}f}'; mi = lambda v, n=2, d=0: f'{v:.{d}f} mm ({inch(v, n)} in)'
W, De, Ht = dd.BB_ALL; MASS = dd.STA['mass_kg']; STEP = dd.H
_s = dd.DV; _y = lambda e, f: f*math.cos(dd.TH)-e*math.sin(dd.TH)+_s['A'][1]; SL, SR = _y(S/2, _s['seat_left'][1]), _y(S/2+cp.SPAN, _s['seat_right'][1])
SEATW, SEATH = dd.BB.xlen, dd.BB.zlen; SEAT_IN = cp.SPAN-2*cp.SEAT_GAP
r10 = lambda v: 10*math.ceil(v/10-1e-9); BOXI = [r10(v+100) for v in (W, De, Ht)]
by = lambda *k: ' '.join(j['id'] for j in cp.joints() if j['type'] in k); PRE = dd.PRELIM
WAIT = dict(samples=3, glue=3, paint=5); DAYS = sum(WAIT.values())

SIZE = [('Width, seen from the front', W, 1), ('Depth', De, 1), ('Height', Ht, 1), ('Seat height, left edge', SL, 1), ('Seat height, right edge', SR, 1), ('Bars, square', S, 3)]
def tol_in(s):
    return re.sub(r'(\d+\.\d+)', lambda m: f'{float(m.group(1))/25.4:.3f}', s)+' in'
JROWS = [('Joints', 'Loose tenon', 'Tenon T x H x L', 'Mortise H x Dp/Dr', 'Centers', 'Cutter')]
for k, note in (('A', ''), ('B', 'open end'), ('CA', 'left corner'), ('CB', 'left corner, open'), ('KA', 'left corner'), ('KB', 'left corner, open')):
    a = JT[k]; lt = ex.LT[a['part']]
    JROWS.append((by(k)+(f' ({note})' if note else ''), a['part'], f"2 x {lt['T']:.1f} x {lt['H']:.1f} x {lt['L']:g}", f"{a['TH']:g} x {a['D']:g}/{a['DR']:g}", f"{a['PITCH']:g}"+(f", {a['OFF']:g} off" if a['OFF'] else ''), f"{4 if a['T']>=5.5 else 3} mm"))
def seat_rows():
    out = [('Moisture when cut', *[f'{m} %' for m in bom.MCS])]
    for w in (US, EU):
        r = [bom.seat_row(m, w) for m in bom.MCS]; out.append((f'{w}: cut bare wood to', *[f'{v[2]:.1f} mm|{v[2]/25.4:.3f} in' for v in r])); out.append(('gap front/rear, painted', *[f'{v[0]:.1f} mm' for v in r]))
    return out
TOLS = [('Feature, mm', 'mm', 'in'), ('Bars 30.00 square, all 11 within 0.10', T['section'], tol_in(T['section'])), ('Rails 340.00 square ends, all 7 within 0.10', T['shoulder'], tol_in(T['shoulder'])),
        ('Centers of mortise pairs (post and rail)', T['pair'], tol_in(T['pair'])), ('Mortise width 6.00 or 5.00', T['m_w'], tol_in(T['m_w'])), ('Loose tenon thickness 5.80 or 4.80', T['t_t'], tol_in(T['t_t'])), ('Rail ends square over 30 / foot bevel 10.0°', '0.05 / ±0.10°', '0.002 in'),
        ('**Seat length (bare ends) vs measured P05/P06**', T['seat_len'], '0/-0.008 in'), ('Seat gaps vs 14 % MC table in section 5', f'±{dd.GAP}', tol_in(f'±{bom.GAP_TOL:.2f}')), ('Finished chair: lean 10.0°', '±0.2°', ''), ('Finished chair: step left to right 65.24', '±0.5', tol_in('±0.50')), ('Finished chair: rocking under 4th flat foot', f"max. {T['foot']}", 'max. '+tol_in(T['foot'])),
        ('**Mortise positions from foot datum**', '±0.10', '±0.004 in'), ('Posts and legs, length to long edge', '±0.20', '±0.008 in'),
        ('Others: per drawings, else ISO 2768-m', 'medium', 'medium')]
OUT_ = dd.OUTCOMES; NS = dd.nsamples(); IDS = [q['id'] for q in Q]; TWO = [q for q in Q if q['stub']]; join = lambda v: ', '.join(v[:-1])+' and '+v[-1]
def srows(cell): return [('Three samples of each joint', *IDS), (f'**{OUT_[0]}.** Mean at least', *[cell(q['go']) for q in Q]), ('and no single one below', *[cell(q['low']) for q in Q]), (f'**{OUT_[1]}**', *['in between, or one too low']*len(Q)), (f'**{OUT_[2]}.** Mean below', *[cell(q['stop']) for q in Q]), ('Expected by conservative model', *[cell(q['expected']) for q in Q])]
SROWS = srows(lambda Nm: f"{dd.KG(Nm):.1f} kg|{dd.LB(Nm):.0f} lb"); SROWS_MD = srows(lambda Nm: f"{dd.KG(Nm):.1f} kg ({dd.LB(Nm):.0f} lb, {Nm:g} N·m)")
FULL = {q['id']: q['full'] for q in Q if q['full']}
ONOTE = '**'+(dd.SMP.get('outcomes_note') or f"None of this shows that the chair passes the European strength test EN 12520. For that, J09 would need about {FULL.get('J09', 76):g} N·m, J01 about {FULL.get('J01', 45):g} N·m, and J03 about {FULL.get('J03', 31):g} N·m.").replace('N.m', 'N·m')+'** '+'At 300 mm that is '+', '.join(f"{k} {dd.KG(FULL[k]):.0f} kg ({dd.LB(FULL[k]):.0f} lb)" for k in ('J09', 'J01', 'J03') if k in FULL)+'. '+'Expected values lie close to limits, so the middle outcome is possible.'
SW, SE = bom.seat_forms()['W'], bom.seat_forms()['E']; J_IDS = ' and '.join(q['id'] for q in TWO)

SEC = [
 ('The job', [
  ('p', f'Please quote **one finished chair as a turnkey job**: solid ash, CNC milling, 58 milled ash loose tenons, {NS} sample joints that you glue and break, jigs, epoxy assembly, open-pore finishing, packing and insured delivery. If a partner handles finishing, please note that; you remain my sole contact.', ''),
  ('p', 'One private copy of an existing design, not for sale. The design belongs to its owners; please confirm local law allows commercial fabrication of a private copy before accepting.', '')]),
 ('Wood and adhesive', [
  ('b', f'**Solid ash**, kiln-dried, one species throughout: American white ash (6 to 8 % MC) or European ash (8 to 9 % MC). Straight grain (1:20 or better), no knots within 40 mm of any joint.', ''),
  ('b', f'**11 square bars**, 30.00 x 30.00 mm ({inch(S, 3)} in; note 1 3/16 in = 30.16 mm is out of tolerance). Posts {cp.H_POST:g} mm, front legs {cp.H_LEG:g} mm, 7 plain square-ended rails {cp.SPAN:g} mm ({inch(cp.H_POST)}, {inch(cp.H_LEG)}, {inch(cp.SPAN)} in).', ''),
  ('b', f'**Seat P12: two versions, W (wedge) or E (even board).** I confirm which one with the order; please quote E and any extra setup charge for W taper separately. W tapers {SW["thin"]:.1f} to {SW["thick"]:.1f} mm; E is {SE["thick"]:.1f} mm parallel. Both ~{SEATW:.0f} x {SEAT_IN:g} mm, 2 or 3 wide **flat-sawn** boards, arched figure up, grain left to right.', ''),
  ('b', '**Adhesive (Version 3):** slow-set structural toughened epoxy (**West System G/flex 650** or 105/206 + 406 colloidal silica; 45 to 60 min open time, gap-filling, zero water swell or PVAc creep). Plus 6 beech Domino 8 x 40 mm (`H01`) for the seat. Zero screws, metal or filler.', ''),
  ('b', 'Blanks: bars 35 x 35 mm (leave +30 mm top trim on P01, P03, P04 and TP1 until open-end mortises are cut), seat 400 x 355 x 40 mm (8/4 stock).', 'md')]),
 ('Joints: milled ash loose twin tenons (Version 3)', [
  ('p', f'All {len(cp.joints())} frame joints use **blind twin mortises in BOTH post and rail end**, joined by 28 milled straight-grained ash loose twin tenons (`H02` to `H07`) + structural epoxy. No unmachinable end-grain slots. Details: sheets 15, 16, 18.', ''),
  ('fig', '', 'pdf'), ('t', JROWS, ''),
  ('b', f'**Contour-mill with undersize metric carbide spirals:** 4 mm cutter for 6 mm mortises, 3 mm cutter for 5 mm mortises (cutting length >= {ct.CLEN:g} mm; not 1/4 in or 3/16 in). Cut each pair in one clamping set-up.', ''),
  ('b', f"**Epoxy fit:** each loose tenon is {cp.FIT_T:.2f} mm (0.008 in) thinner and {cp.FIT_H:.2f} mm (0.024 in) shorter in height than its mortise (full-radius long edges R2.90/R2.40, no 45° flat chamfers; 0.8 x 45° tip chamfer; 2 mm bottom epoxy pockets). Accept **0.14 to 0.30 mm** total thickness clearance (smooth hand slip-fit, 0.10 feeler enters, 0.35 blocked).", ''),
  ('b', '**No dowels, no single tenon, no screws, no PVAc substitution.** The strength calculation assumes twin loose tenons + structural epoxy.', ''),
  ('b', f"Left corners: short mortises open into long ones (cut long pair first). Top of P01, P03, P04 has {S-JT['B']['LO']-JT['B']['TH']:g} mm cover: cut mortises before final length trim. Drawings use mm, **first-angle projection**.", '')]),
 ('Lean, flat-cut feet and jigs', [
  ('p', f'The chair leans **{cp.THETA:g}°** to the right (front view) because right-hand joints sit {STEP:.2f} mm ({inch(STEP, 3)} in) lower on their posts. Every frame joint is 90°. **Bevel-cut all four foot ends {cp.THETA:g}° parallel to the floor** ({dd.FOOT_FLAT:.1f} x {S:g} mm flat bearing face; removes {dd.FOOT_BEV:.2f} mm wedge on lean side) so the chair bears evenly on hardwood floors and accepts 25 mm square felt pads.', ''),
  ('p', f'**Jigs:** CNC-cut 18 mm birch plywood jigs with 6 mm dowel registration holes (`jig_drawings.pdf`: double-stacked G02 fence, G12 rear overhang support, G05 closing jig with 10° flat-foot seats holding {STEP:.2f} {T["step"]}), or use shop fixtures holding the same geometry.', '')]),
 ('Seat depth (sized for 14 % MC / ~75 % RH)', [
  ('p', f'Cut bare seat depth to the moisture table below (NOT the CAD painted depth {SEAT_IN:g} mm) so >= 0.3 mm remains even in humid summer air (~75 % RH). Paint takes {dd.LESS} per gap. **Leave BOTH seat end faces 100 % BARE before gluing.**', ''),
  ('t', seat_rows(), ''),
  ('p', f'Front/rear gaps equal within {dd.GAP} mm. Record moisture and cut depth. Measure Domino slots from depth centre (0 and ±{abs(cp.DOM_Z[0]):g} mm). Outer 4 rail slots in P08/P09 are 30.0 x 8.30 mm dry-sliding (lightly waxed Dominos); centre slots D2/D5 glued both ends.', '')]),
 ('Tolerances that matter', [('t', TOLS, '')]),
 (f'{NS.capitalize()} sample joints: glue, break, report', [
  ('p', f'Break {NS} sample joints (3 each of {join(IDS)}, pieces {min(ex.TEST)} to {max(ex.TEST)}, plus 30 loose tenons) from the same ash, CNC set-up, epoxy and hands before gluing the chair.', ''),
  ('n', f"Bench-epoxy loose tenons 25 mm into sample rails/stubs first (24 h cure). For {J_IDS}, glue short stubs first using **non-waxed** HDPE or poly-taped G11 plugs in open mortises (NEVER wax epoxy mortises!), pull at gel stage, then glue long rails next day.", ''),
  ('n', f'After {WAIT["samples"]} days full epoxy cure (72 h at 21 °C), clamp leg upright (J01 open end up), hang bucket at 300 mm (11.8 in) with a rigid catch block <= 30 mm below bucket. Add weight slowly to failure. Send all {NS} breaking weights + fracture photos and **wait for my OK before gluing the chair**.', ''),
  ('t', SROWS, 'pdf'), ('t', SROWS_MD, 'md'),
  ('p', ONOTE, '')]),
 ('Assembly and open-pore finishing', [
  ('n', 'Dry-fit all loose tenons and send photos of open mortises/tenons **before** gluing.', ''),
  ('n', f'Ease gap arrises (R{cp.ARRIS:g} rails, R0.8 seat), sand P180, raise grain. Pre-paint **ONLY** front/rear seat edges (+5 mm wrap) and inner faces of P05/P06 (<= {dd.FILM} mm/face). Keep **both seat end faces completely BARE**, and mask all mortises, tenons and outer 30 x 8.3 mm sliding slots.', ''),
  ('n', 'Bench-epoxy loose tenons 25 mm into all 7 rails (24 h). Stage 1: epoxy both side frames flat on G01 (non-waxed HDPE/poly-taped G11 plugs; >= 90 mm throat clamp). Stage 2: close chair in G05 (middle clamp **OVER THE SEAT** across P08/P09, never underneath past stretchers).', ''),
  ('n', f'Clean up epoxy, hand-round free arrises R{cp.ARRIS:g} (sharp at joint lines), keep paper strips in seat gaps, and spray **{bom.RED} open-pore satin** (~30° sheen, no grain filler) + 1 thin clear satin coat over entire chair (or ordered colour). Send 2 painted ash sample boards for approval first + >= 100 ml touch-up paint.', ''),
  ('b', 'Recommended open-pore waterborne lacquers: Target Coatings EM6500 + EM9300 (US), Hesse COOL-COLOR HB 65285 + COOL-TOP HE 65094 (EU), or your shop equivalent meeting local VOC rules. Fit 25 x 25 mm square felt pads under flat-cut feet after curing.', '')]),
 ('Packing, schedule and quote questions', [
  ('b', f'Cure paint fully before packing (120 h at 21 °C for lacquer; never wrap fresh paint in plastic; clean paper/cloth first). Ship upright in box ~{BOXI[0]} x {BOXI[1]} x {BOXI[2]} mm ({inch(BOXI[0], 0)} x {inch(BOXI[1], 0)} x {inch(BOXI[2], 0)} in), insured. Wait times alone total ~{DAYS} days (3 d samples + 3 d glue-ups + 5 d cure).', ''),
  ('n', 'Can you do everything in-house (or name finishing partner)? Which ash and MC? Wide flat-sawn seat boards available?', ''),
  ('n', f"Can you contour-mill 5 and 6 mm blind mortises (27 mm deep) holding {T['pair']} pair pitch, mill full-radius ash loose tenons, and glue with structural toughened epoxy?", ''),
  ('n', f'Itemised quote: wood + machining + 58 loose tenons; {NS} sample breaks; jigs; epoxy assembly; finishing + 2 colour boards; packing/shipping; taxes; Seat E price + any extra setup charge for Seat W taper.', ''),
  ('n', 'Milestone payment (parts + samples first; remainder after samples pass)? Lead time? Any suggested changes (ask first)?', '')]),
 ('Files', [
  ('p', '`chair_drawings.pdf` (1 overview, 4 to 14 parts, 14E seat E, 15 to 18 loose tenons & tolerances, 19 to 20 samples), `marking_template_A3.pdf`, `cad/` (STEP files), `drawings/dxf/`, `cnc/cnc_tables.xlsx`, `jig_drawings.pdf`, `jigs/dxf/`, `assembly_guide.pdf`, `prototype_protocol.pdf`, `receiving_check.pdf`.', '')]),
]
SAFETY = 'By calculation the 10° chair does **not** pass EN 1022 sideways stability on its leaning side (right seen from front = sitter\'s left), even with flat-cut feet. The silhouette is intentional; nobody asks you to certify the chair.'

def markdown():
    cell = lambda v: str(v).replace('|', ' / ')
    def table(rows): return '| '+' | '.join(cell(v) for v in rows[0])+' |\n|'+'---|'*len(rows[0])+'\n'+'\n'.join('| '+' | '.join(cell(v) for v in r)+' |' for r in rows[1:])
    L = ['# Request for a quote: one ash chair, turnkey (Version 3: loose twin tenons + flat feet)', 'One company handles the complete job: ash, CNC milling, loose twin tenons, sample breaks, epoxy assembly, open-pore finishing and delivery. For DIY assembly at home, use `parts_brief.pdf` instead.',
         '**Left and right are always as seen from the front of the chair.**', '## Size and weight', table([('', 'mm', 'in')]+[(n, f'{v:.0f}' if d != 3 else g(v), inch(v, d)) for n, v, d in SIZE]+[('Weight without paint, calculated', f'about {MASS:.1f} kg', f'{MASS/.45359237:.1f} lb')]), '> **Safety note.** '+SAFETY]
    for i, (h, items) in enumerate(SEC, 1):
        L.append(f'## {i}. {h}'); k = 0; buf = []
        def flush():
            if buf: L.append('\n'.join(buf)); buf.clear()
        for kind, tx, where in items:
            if where == 'pdf': continue
            if kind == 'b': buf.append('- '+tx)
            elif kind == 'n': k += 1; buf.append(f'{k}. '+tx)
            else: flush(); L.append(table(tx) if kind == 't' else tx)
        flush()
    return '\n\n'.join(L)+'\n'

PW, PH = 612., 792.; MX = 34.; GAP = 18.; CW = (PW-2*MX-GAP)/2; RED = HexColor('#BE1622'); INK = HexColor('#1B1B1B'); GREY = HexColor('#6A6A6A'); PALE = HexColor('#F1EFEC'); LINE = HexColor('#C9C5BF')
registerFontFamily('L', normal='L', bold='LB', italic='LI', boldItalic='LB')
def fonts(fs):
    global FS, PS, BS, NS_, HS_, TC, TH_
    FS = fs; PS = ParagraphStyle('p', fontName='L', fontSize=fs, leading=fs*1.225, textColor=INK, bulletFontName='L'); BS = ParagraphStyle('b', parent=PS, leftIndent=9, bulletIndent=1.5, bulletFontSize=fs); NS_ = ParagraphStyle('n', parent=PS, leftIndent=11.5, bulletIndent=1, bulletFontName='LB', bulletFontSize=fs)
    HS_ = ParagraphStyle('h', parent=PS, fontName='LB', fontSize=fs*1.23, leading=fs*1.48); TC = ParagraphStyle('tc', parent=PS, fontSize=fs*.88, leading=fs*1.06); TH_ = ParagraphStyle('th', parent=TC, fontName='LB')
fonts(7.75)
rich = lambda t: re.sub(r'`(.+?)`', r'<i>\1</i>', re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t.replace('&', '&amp;').replace('<', '&lt;')))
class Flow:
    def __init__(s, c, cols, w, dry=False): s.c, s.cols, s.w, s.dry, s.k = c, cols, w, dry, 0; s.page, s.x, s.y, s.b = cols[0]; s.top = s.y; s.over = False
    def next(s):
        s.k += 1
        if s.k >= len(s.cols): s.over = True; s.k = len(s.cols)-1; s.y = 1e6; return
        page, s.x, s.y, s.b = s.cols[s.k]; s.top = s.y
        if page != s.page:
            if not s.dry: s.c.showPage(); head(s.c, page, s.cols[-1][0])
            s.page = page
    def items(s, items):
        out = []; k = 0
        for kind, tx, where in items:
            if where == 'md': continue
            if kind == 'n': k += 1
            if kind == 'fig': out.append((joint_figure, joint_figure(None, 0, 0, s.w)+3, 0)); continue
            f, after = {'p': lambda: (Paragraph(rich(tx), PS), 2.2), 'b': lambda: (Paragraph(rich(tx), BS, bulletText='•'), 1.1), 'n': lambda: (Paragraph(rich(tx), NS_, bulletText=f'{k}'), 1.1), 't': lambda: (table(tx, s.w), 3.6), 'safe': lambda: (safety(tx, s.w), 3)}[kind]()
            out.append((f, f.wrap(s.w, 5000)[1], after))
        return out
    def draw(s, f, h, after):
        s.y -= h
        if not s.dry: f(s.c, s.x, s.y+h, s.w) if callable(f) else (f.wrapOn(s.c, s.w, 5000), f.drawOn(s.c, s.x, s.y))
        s.y -= after
    def section(s, i, h, items):
        L = s.items(items); H = Paragraph(f'<font color="#BE1622">{i}</font>&nbsp;&nbsp;{h}', HS_); hh = H.wrap(s.w, 5000)[1]; need = 9.4+hh+L[0][1]+(L[1][1] if len(L) > 1 and L[0][1] < 14 else 0)
        if s.y-need < s.b: s.next()
        s.y -= 0 if s.y == s.top else 5.2
        if not s.dry: s.c.setStrokeColor(LINE); s.c.setLineWidth(.6); s.c.line(s.x, s.y, s.x+s.w, s.y)
        s.y -= 2.4; s.draw(H, hh, 1.8)
        for q, (f, hf, after) in enumerate(L):
            if s.y-hf < s.b-1: s.next()
            s.draw(f, hf, after)
def safety(tx, w):
    t = Table([[Paragraph(rich('**Safety note.** '+tx), PS)]], colWidths=[w]); t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), HexColor('#FBECEC')), ('LINEBEFORE', (0, 0), (0, -1), 2.4, RED), ('LEFTPADDING', (0, 0), (-1, -1), 9), ('RIGHTPADDING', (0, 0), (-1, -1), 5), ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)])); return t
def table(rows, w):
    n = len(rows[0]); share = {7: (.31, .115, .105, .105, .14, .125, .10), 6: (.25, .09, .24, .18, .13, .11), 4: (.49, .17, .17, .17), 3: (.585, .175, .24)}[n]
    fmt = lambda v, st: Paragraph(rich(str(v)).replace('|', '<br/>'), st); t = Table([[fmt(v, TH_ if i == 0 else TC) for j, v in enumerate(r)] for i, r in enumerate(rows)], colWidths=[w*q for q in share])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 2.6), ('RIGHTPADDING', (0, 0), (-1, -1), 2), ('TOPPADDING', (0, 0), (-1, -1), 1.05), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.75), ('BACKGROUND', (0, 0), (-1, 0), PALE), ('LINEBELOW', (0, 0), (-1, -1), .35, LINE), ('LINEABOVE', (0, 0), (-1, 0), .35, LINE)])); return t

def persp(shapes, eye, target):
    from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
    from OCP.HLRAlgo import HLRAlgo_Projector
    from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
    from OCP.BRepLib import BRepLib
    n = cq.Vector(*eye)-cq.Vector(*target); f = n.Length; n = n.normalized(); r = cq.Vector(0, 0, 1).cross(n).normalized()
    a = HLRBRep_Algo(); [a.Add(s.wrapped) for s in shapes]; a.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(*target), gp_Dir(*n.toTuple()), gp_Dir(*r.toTuple())), f)); a.Update(); a.Hide(); q = HLRBRep_HLRToShape(a); L = []
    for m in ('VCompound', 'OutLineVCompound'):
        c = getattr(q, m)()
        if c is not None and not c.IsNull(): BRepLib.BuildCurves3d_s(c); L += [_poly(e) for e in cq.Shape.cast(c).Edges() if e.Length() > .02]
    u = n.cross(r)
    def at(p): d = cq.Vector(*p)-cq.Vector(*target); k = f/(f-d.dot(n)); return d.dot(r)*k, d.dot(u)*k
    return _unique(L), at
def txt(c, x, y, t, size=7.4, f='L', al='l', col=INK, bg=False, rot=0):
    w = stringWidth(t, f, size); c.saveState(); c.translate(x, y); c.rotate(rot); dx = dict(l=0, c=-w/2, r=-w)[al]
    if bg: c.setFillColor(white); c.rect(dx-1.5, -size*.24, w+3, size*1.05, stroke=0, fill=1)
    c.setFillColor(col); c.setFont(f, size); c.drawString(dx, 0, t); c.restoreState()
def arrow(c, x, y, dx, dy, a=4.6): p = c.beginPath(); p.moveTo(x, y); p.lineTo(x-dx*a-dy*.8, y-dy*a+dx*.8); p.lineTo(x-dx*a+dy*.8, y-dy*a-dx*.8); p.close(); c.setFillColor(INK); c.drawPath(p, stroke=0, fill=1)
def dim(c, a, b, t1, t2, horizontal, at, ext=True):
    c.setStrokeColor(INK); c.setLineWidth(.45); c.setDash()
    if horizontal:
        if ext: [c.line(q[0], q[1]-2 if at < q[1] else q[1]+2, q[0], at+(-2.5 if at < q[1] else 2.5)) for q in (a, b)]
        c.line(a[0], at, b[0], at); arrow(c, a[0], at, -1, 0); arrow(c, b[0], at, 1, 0); m = (a[0]+b[0])/2; w = stringWidth(t1+'  '+t2, 'LB', 7.4); txt(c, m-w/2, at-2.6, t1, 7.6, 'LB', bg=True); txt(c, m-w/2+stringWidth(t1+' ', 'LB', 7.6)+1, at-2.6, t2, 7, 'L', col=GREY, bg=True)
    else:
        if ext: [c.line(q[0]+(-2 if at < q[0] else 2), q[1], at+(-2.5 if at < q[0] else 2.5), q[1]) for q in (a, b)]
        c.line(at, a[1], at, b[1]); arrow(c, at, a[1], 0, -1); arrow(c, at, b[1], 0, 1); m = (a[1]+b[1])/2; w = max(stringWidth(t1, 'LB', 7.6), stringWidth(t2, 'L', 7))+3; c.setFillColor(white); c.rect(at-w/2, m-9.5, w, 18, stroke=0, fill=1); txt(c, at, m+1, t1, 7.6, 'LB', 'c', bg=True); txt(c, at, m-7, t2, 7, 'L', 'c', GREY, bg=True)
def strokes(c, L, M, w=.9):
    c.setStrokeColor(INK); c.setLineWidth(w); c.setLineJoin(1); c.setLineCap(1); c.setDash()
    for P in L: p = c.beginPath(); p.moveTo(*M(P[0])); [p.lineTo(*M(q)) for q in P[1:]]; c.drawPath(p)
def note(c, p, q, lines, al='l'):
    c.setStrokeColor(GREY); c.setLineWidth(.45); c.line(*p, *q); c.setFillColor(INK); c.circle(*p, 1.1, stroke=0, fill=1); [txt(c, q[0]+(2.5 if al == 'l' else -2.5), q[1]-2.4-8.2*i, t, 7.2, 'L', al) for i, t in enumerate(lines)]
def drawings(c, y0):
    P = {k: ex.solid(w).moved(cc.frame_to_cad()) for k, w in cc.build(None, True, False).items()}; sh = [v for k, v in P.items() if not k.startswith('H')]; k = .262
    b = [v.BoundingBox(1e-4) for v in sh]; x0 = MX+46-min(q.xmin for q in b)*k; v, _ = hlr(sh, (0, -1, 0), (1, 0, 0)); M = lambda p: (x0+p[0]*k, y0+p[1]*k); L, R, top = min(q.xmin for q in b), max(q.xmax for q in b), max(q.zmax for q in b)
    w = lambda e, f: (lambda q: M((q[0], q[1])))(cp.to_world((e, f, 200)))
    c.setStrokeColor(GREY); c.setLineWidth(.5); c.line(M((L, 0))[0]-10, y0, M((R, 0))[0]+34, y0); strokes(c, _unique(v), M); foot = w(cp.SPAN+S*1.5, STEP+dd.FOOT_BEV); fl = w(-S/2, 0)
    dim(c, fl, foot, f'{(foot[0]-fl[0])/k:.0f}', f'({inch((foot[0]-fl[0])/k, 1)} in)', True, y0-13); dim(c, fl, M((R, 0)), f'{R-L:.0f} mm', f'({inch(R-L, 1)} in)', True, y0-27); dim(c, M((L, 0)), M((L+15, top)), f'{top:.0f} mm', f'{inch(top, 1)} in', False, M((L, 0))[0]-26)
    a, d = w(S/2, cp.H_LEG), w(S/2+cp.SPAN, cp.H_LEG+STEP); dim(c, (a[0], y0), a, f'{SL:.0f}', f'{inch(SL, 1)} in', False, a[0]+15, False); c.setLineWidth(.45); c.line(a[0]+1, a[1], a[0]+18, a[1]); dim(c, (d[0]+34, y0), (d[0]+12, d[1]), f'{SR:.0f}', f'{inch(SR, 1)} in', False, d[0]+40, False); c.line(d[0]+2, d[1], d[0]+43, d[1])
    f0 = w(S/2+cp.SPAN+S, STEP+dd.FOOT_BEV); r = 163.; c.setDash(5, 2); c.setLineWidth(.45); c.line(f0[0], f0[1]+8, f0[0], f0[1]+r+7); c.setDash(); pa = c.beginPath(); pts = [(f0[0]+r*math.sin(math.radians(cp.THETA*i/20)), f0[1]+r*math.cos(math.radians(cp.THETA*i/20))) for i in range(21)]; pa.moveTo(*pts[0]); [pa.lineTo(*p) for p in pts[1:]]; c.drawPath(pa); arrow(c, *pts[-1], math.cos(dd.TH), -math.sin(dd.TH)); arrow(c, *pts[0], -1, 0); txt(c, f0[0]+3, f0[1]+r-10.5, f'{cp.THETA:g}°', 8.4, 'LB', col=RED, bg=True)
    txt(c, (fl[0]+foot[0])/2+8, y0+top*k+7, 'Front view', 8, 'LB', 'c')
    X1, sc = 356., .243; tgt = (15., 0., 400.); pl, at = persp(sh, (1150., -1950., 1150.), tgt); lo = min(p[1] for q in pl for p in q); N = lambda p: (X1+p[0]*sc, y0-14+(p[1]-lo)*sc); strokes(c, pl, N); PT = lambda x, y, z: N(at((x, y, z)))
    fr = lambda e, f, z: (lambda q: PT(q[0], -q[2], q[1]))(cp.to_world((e, f, z))); txt(c, X1-68, y0+top*k+7, 'Perspective', 8, 'LB')
    m = fr(S/2+cp.SPAN*.40, cp.H_LEG+STEP*.40, 20); note(c, m, (X1-42, m[1]+30), ['arched grain,', 'left to right'], 'r'); e = fr(S/2+cp.SPAN*.30, cp.H_LEG+STEP*.30, 169.2); note(c, e, (X1-58, y0+25), ['gap, front', 'and rear'])
    e = fr(cp.SPAN+S*1.5, STEP+dd.FOOT_BEV, 185); note(c, e, (e[0]+18, e[1]+14), ['feet bevel-cut 10°', 'flat to the floor'])
    xs = 482.; ys = y0+top*k+7; txt(c, xs, ys, 'Size', 8, 'LB'); ys -= 4
    for n, v_, dg in SIZE+[('Weight, no paint', None, 0)]:
        c.setStrokeColor(LINE); c.setLineWidth(.5); c.line(xs, ys, PW-MX, ys); txt(c, xs, ys-7.6, n.replace(', seen from the front', ', front view').replace('Seat height, ', 'Seat, '), 6.6, 'L', col=GREY); txt(c, xs, ys-16.2, f'{MASS:.1f} kg' if v_ is None else f'{v_:.0f} mm', 7.8, 'LB'); txt(c, PW-MX, ys-16.2, f'{MASS/.45359237:.1f} lb' if v_ is None else f'{inch(v_, dg)} in', 7.4, 'L', 'r'); ys -= 20
def joint_figure(c, x, y, w):
    """section through a Version 3 loose-twin-tenon type A joint (H02 in post + rail blind mortises), seen from above."""
    if c is None: return 19+(S+3.5)*1.4+3
    a = JT['A']; lt = ex.LT['H02']; k = 1.4; Lr = 68.; post = HexColor('#E3DED6'); rail = HexColor('#CFC8BD'); ten = HexColor('#A88765'); oy = y-19-S*k; ox = x+28; c.setLineWidth(.85); c.setStrokeColor(INK); X = lambda v: ox+v*k; Y = lambda v: oy+v*k
    c.setFillColor(post); c.rect(X(0), Y(-3.5), S*k, (S+7)*k, stroke=0, fill=1); c.setFillColor(rail); c.rect(X(S), Y(0), (Lr-S)*k, S*k, stroke=0, fill=1); ed = [S/2-a['PITCH']/2, S/2+a['PITCH']/2]
    for q in ed:
        # blind mortises in post (25 deep) and rail (27 deep)
        c.setFillColor(white); c.rect(X(S-a['D']), Y(q-a['T']/2), (a['D']+a['DR'])*k, a['T']*k, stroke=1, fill=1)
        # separate loose ash tenon H02 spanning 23 into post + 25 into rail (2 mm bottom epoxy pockets)
        c.setFillColor(ten); c.rect(X(S-a['L']), Y(q-lt['T']/2), lt['L']*k, lt['T']*k, stroke=1, fill=1)
    c.setLineWidth(.9); c.line(X(0), Y(-3.5), X(0), Y(S+3.5)); p = [0]+[v for q in ed for v in (q-3, q+3)]+[S]; [c.line(X(S), Y(u), X(S), Y(v)) for u, v in zip(p[::2], p[1::2])]; [c.line(X(S), Y(u), X(S), Y(v)) for u, v in ((-3.5, 0), (S, S+3.5))]; [c.line(X(S), Y(v), X(Lr), Y(v)) for v in (0, S)]
    xx = X(0)-8; c.setLineWidth(.4); [c.line(xx-2, Y(v), xx+2, Y(v)) for v in p]; c.line(xx, Y(0), xx, Y(S)); [txt(c, xx-3.5, Y((u+v)/2)-2.4, f'{v-u:g}', 6.6, 'LB', 'r') for u, v in zip(p, p[1:])]
    txt(c, X(S/2), Y(S+3.5)+3, 'post', 6.8, 'L', 'c', GREY); txt(c, X((Lr+S)/2), Y(S)+3, 'rail', 6.8, 'L', 'c', GREY)
    xt = X(Lr)+8; [txt(c, xt, Y(S)-4-9.2*i, t_, 7.0, f_) for i, (t_, f_) in enumerate((('Version 3 loose twin tenon (H02)', 'LB'), (f"tenons {lt['T']:.1f} x {lt['H']:.1f} x {lt['L']:g} mm", 'L'), (f"mortises {a['T']:.1f} x {a['D']:g} post / {a['DR']:g} rail", 'L'), (f"centers {a['PITCH']:g} {T['pair']} mm", 'L'), ('2 mm bottom epoxy pockets', 'L')))]
    return 19+(S+3.5)*k+3
def head(c, page, n=2):
    c.setFillColor(RED); c.rect(0, PH-9, PW, 9, stroke=0, fill=1); txt(c, MX, 17, 'Sizes in mm unless marked. Left and right are always as seen from the front of the chair. Please do not scale the pictures.', 6.8, 'L', col=GREY); txt(c, PW-MX, 17, f'Page {page} of {n}', 6.8, 'LB', 'r', GREY)
def pdf():
    path = f'{OUT}/shop_brief.pdf'; B = 27.; FLOOR = 518.5; first = FLOOR-36; cols = lambda n: [(p, x, first if p == 1 else PH-24., B) for p in range(1, n+1) for x in (MX, MX+CW+GAP)]
    S_ = [list(q) for q in SEC]; S_[0] = [S_[0][0], S_[0][1]+[('safe', SAFETY, 'pdf')]]
    def run(c, n, dry): f = Flow(c, cols(n), CW, dry); [f.section(i, h, it) for i, (h, it) in enumerate(S_, 1)]; return f
    for n, sizes in ((2, (8.4, 8.2, 8.0, 7.9, 7.75)), (3, (9.8, 9.6, 9.4, 9.2, 9., 8.8, 8.6, 8.4, 8.2))):
        fit = None
        for fs in sizes:
            fonts(fs); f = run(None, n, True)
            if not f.over: fit = fs; break
        if fit: break
    assert fit, 'the brief does not fit on three pages'
    c = canvas.Canvas(path, pagesize=(PW, PH), pageCompression=1); c.setTitle('Request for a quote: one ash chair, turnkey (Version 3)'); c.setAuthor(''); c.setSubject('Shop brief, US Letter')
    head(c, 1, n); txt(c, MX, PH-34, 'One ash chair: cut, glued, painted and delivered', 17, 'LB'); txt(c, MX, PH-46.5, 'Turnkey request for quote (Version 3: loose twin tenons, structural epoxy, flat-cut feet).', 8.8, 'L', col=GREY); drawings(c, FLOOR)
    f = run(c, n, False); assert not f.over; c.showPage(); c.save(); print(f'PDF: {n} pages, text {fit:g} pt, tables {fit*.88:.1f} pt; last column ends at {f.y:.0f} (limit {B:g}), column {f.k+1} of {2*n}'); return n
def main():
    os.makedirs(OUT, exist_ok=True); t = markdown(); bad = re.findall('\u2014|\u2013|/home/|/root/|\\bnan\\b|\\bNone\\b(?! of this| in the)', t+SAFETY); assert not bad, bad; open(f'{OUT}/shop_brief.md', 'w', encoding='utf-8').write(t); print('docs/manufacturing/shop_brief.md', len(t.split()), 'words'); print(f'docs/manufacturing/shop_brief.pdf, {pdf()} pages, US Letter')
if __name__ == '__main__': main()
