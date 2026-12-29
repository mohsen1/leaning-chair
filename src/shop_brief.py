"""Shop brief for ONE company in the USA that cuts, mills, glues, paints and delivers the finished chair.
Writes docs/manufacturing/shop_brief.md and docs/manufacturing/shop_brief.pdf (US Letter, two pages as long as the text stays at 7.75 pt or more).
Both files come from the same text below. Sizes: chair_params.py and the CAD solids. Tolerances: cnc_tables.py. Sample joint limits: fea/summary.json, read at build time.
Run:  python src/shop_brief.py"""
import os, sys, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair_params as cp, chair_cad as cc, export_cad as ex, cnc_tables as ct, bom, drawings_docs as dd
from drawings_lib import hlr, _unique, _poly      # registers the fonts L, LB, LI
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
SEATW, SEATH = dd.BB.xlen, dd.BB.zlen; THIN = S*math.cos(dd.TH); SEAT_IN = cp.SPAN-2*cp.SEAT_GAP
r10 = lambda v: 10*math.ceil(v/10-1e-9); BOXI = [r10(v+100) for v in (W, De, Ht)]            # 50 mm of padding on each side
by = lambda *k: ' '.join(j['id'] for j in cp.joints() if j['type'] in k); PRE = dd.PRELIM
WAIT = dict(samples=7, glue=3, paint=5); DAYS = sum(WAIT.values())        # 7 days for the samples, 24 h after three glue-ups (stub TP3, side frames, closing), 120 h for the paint

SIZE = [('Width, seen from the front', W, 1), ('Depth', De, 1), ('Height', Ht, 1), ('Seat height, left edge', SL, 1), ('Seat height, right edge', SR, 1), ('Bars, square', S, 3)]
def tol_in(s):
    "'±0.10' -> '±0.004 in', '+0.03/-0.02' -> '+0.001/-0.001 in'"
    return re.sub(r'(\d+\.\d+)', lambda m: f'{float(m.group(1))/25.4:.3f}', s)+' in'
JROWS = [('Joints', 'Tenon thick', 'Tenon high', 'Tenon long', 'Mortise high x deep', 'Centers', 'Cutter')]      # real tenon sizes, clearance already taken off
for k, note in (('A', ''), ('B', 'open end'), ('CA', 'left corner'), ('CB', 'left corner, open end'), ('KA', 'left corner'), ('KB', 'left corner, open end')):
    a = JT[k]; JROWS.append((by(k)+(f' ({note})' if note else ''), f"2 x {a['T']-cp.FIT_T:.1f}", f"{a['TH']-cp.FIT_H:.1f}", g(a['L']), f"{a['TH']:g} x {a['D']:g}", f"{a['PITCH']:g}"+(f", {a['OFF']:g} off" if a['OFF'] else ''), f"{a['T']:g} mm"))
def seat_rows():
    out = [('Moisture when cut', *[f'{m} %' for m in bom.MCS])]
    for w in (US, EU):
        r = [bom.seat_row(m, w) for m in bom.MCS]; out.append((f'{w}: cut bare wood to', *[f'{v[2]:.1f} mm|{v[2]/25.4:.3f} in' for v in r])); out.append(('gap front and rear, painted', *[f'{v[0]:.1f} mm' for v in r]))
    return out
TOLS = [('Feature, mm', 'mm', 'in'), ('Bars 30.00 square, all 11 equal within 0.10', T['section'], tol_in(T['section'])), ('Rails 340.00 between shoulders, all 7 within 0.10', T['shoulder'], tol_in(T['shoulder'])),
        ('Centers of a tenon pair and of a mortise pair', T['pair'], tol_in(T['pair'])), ('Mortise width 6.00 or 5.00', T['m_w'], tol_in(T['m_w'])), ('Tenon thickness 5.90 or 4.90', T['t_t'], tol_in(T['t_t'])), ('Shoulders and foot ends square, over 30', '0.05', tol_in('0.05')),
        ('**Seat length, paint included, against the measured shoulder length of P05 and P06**', T['seat_len'], '0/-0.008 in'), ('Seat gaps against the table in section 5', f'±{dd.GAP}', tol_in(f'±{bom.GAP_TOL:.2f}')), ('Finished chair: lean 10.0°', '±0.2°', ''), ('Finished chair: step left to right 65.24', '±0.5', tol_in('±0.50')), ('Finished chair: gap under the fourth foot', f"max. {T['foot']}", 'max. '+tol_in(T['foot'])),
        ('**Mortise positions from the foot end**', '±0.10', '±0.004 in'), ('Posts and legs, length', '±0.20', '±0.008 in'),
        ('Others: as on the sheets, else ISO 2768-m', 'medium', 'medium')]
OUT_ = dd.OUTCOMES; NS = dd.nsamples(); NS_N = 3*len(Q); IDS = [q['id'] for q in Q]; TWO = [q for q in Q if q['stub']]; join = lambda v: ', '.join(v[:-1])+' and '+v[-1]
def srows(cell): return [('Three samples of each joint', *IDS), (f'**{OUT_[0]}.** Mean at least', *[cell(q['go']) for q in Q]), ('and no single one below', *[cell(q['low']) for q in Q]), (f'**{OUT_[1]}**', *['in between, or a single one too low']*len(Q)), (f'**{OUT_[2]}.** Mean below', *[cell(q['stop']) for q in Q]), ('For comparison: mean expected by calculation', *[cell(q['expected']) for q in Q])]
SROWS = srows(lambda Nm: f"{dd.KG(Nm):.1f} kg|{dd.LB(Nm):.0f} lb"); SROWS_MD = srows(lambda Nm: f"{dd.KG(Nm):.1f} kg ({dd.LB(Nm):.0f} lb, {Nm:g} N·m)")
FULL = {q['id']: q['full'] for q in Q if q['full']}
ONOTE = '**'+(dd.SMP.get('outcomes_note') or 'None of this shows that the chair passes the European strength test EN 12520. For that, J09 would need about 76 N.m and J01 about 45 N.m.').replace('N.m', 'N·m')+'** '+('At 300 mm that is '+' and '.join(f"{dd.KG(FULL[k]):.0f} kg ({dd.LB(FULL[k]):.0f} lb)" for k in ('J09', 'J01'))+'. ' if {'J09', 'J01'} <= set(FULL) else '')+'The expected values lie close to the limits, so the middle outcome is likely.'
SW, SE = bom.seat_forms()['W'], bom.seat_forms()['E']; J_IDS = ' and '.join(q['id'] for q in TWO)

# ---------- text. (kind, text, where): kind p paragraph, b bullet, n numbered, t table, box; where '' = both files, 'md' or 'pdf' = only there
SEC = [
 ('The job', [
  ('p', f'Please quote **one finished chair as a complete job by one company**: wood, milling, {NS} sample joints that you break, gluing with jigs, spraying, packing and delivery. If a partner does a part of it, please say so. You stay my only contact.', ''),
  ('p', 'One private copy of an existing design, not for sale. The design belongs to its owners. Please use the files for this job only.', '')]),
 ('Wood', [
  ('b', f'**Solid ash**, kiln-dried, one kind for the whole chair: American white ash or European ash. Both are equally good.', ''),
  ('b', f'**11 square bars**, 30 x 30 mm. That is {inch(S, 3)} in. 1 3/16 in (30.16 mm) is outside the tolerance. Two rear posts {cp.H_POST:g} mm, two front legs {cp.H_LEG:g} mm, seven rails {cp.SPAN:g} mm between the shoulders ({inch(cp.H_POST)}, {inch(cp.H_LEG)}, {inch(cp.SPAN)} in). Straight grain, no knots within 40 mm of a joint.', ''),
  ('b', '**Seat: two versions, W or E. I tell you which one with the order. The price should be the same; tell me if not.** Do not cut the seat before that. '+f"W (drawn here) is a wedge, {SW['thin']:.1f} mm thick on the left and {SW['thick']:.1f} mm on the right, as in the manufacturer's 3D file. E is an even board, {SE['thick']:.1f} mm thick, close to the manufacturer's photos. Both are about {SEATW:.0f} x {SEAT_IN:g} mm. All other parts are the same.", ''),
  ('b', 'Seat boards: two or three wide **flat-sawn** boards, edge-glued, arched (cathedral) grain on top that runs from left to right. No butcher block, no finger joints, no plywood.', ''),
  ('b', 'Six beech loose tenons 8 x 22 x 40 mm hold the seat (Domino 8 x 40). PVA wood glue such as Titebond III. No screws, metal or filler.', ''),
  ('b', 'Blanks: bars 35 x 35 mm (1.38 in), seat 400 x 355 x 40 mm (15.75 x 13.98 x 1.57 in). 8/4 lumber is thick enough for both.', 'md')]),
 ('Joints: twin tenons, please do not change them', [
  ('p', f'All {len(cp.joints())} frame joints are blind mortise and tenon joints at 90°, each with **two thin tenons side by side**. Nothing shows outside. Sizes in mm, details on drawing sheets 15, 16 and 18.', ''),
  ('fig', '', 'pdf'), ('t', JROWS, ''),
  ('b', f'**Use metric cutters.** 6 mm is {6/25.4:.3f} in, **not 1/4 in** (6.35 mm). 5 mm is {5/25.4:.3f} in, not 3/16 in (4.76 mm). Upcut spiral, cutting length at least {ct.CLEN:g} mm (1 in).', ''),
  ('b', f"**Fit:** each tenon is {cp.FIT_T:.2f} mm (0.004 in) thinner and {cp.FIT_H:.2f} mm (0.008 in) lower than its mortise; the jigs need this play in height. Accept by measurement: 0.05 to 0.15 mm (0.002 to 0.006 in) clearance in thickness. Dry, a pair then goes in by hand without force.", ''),
  ('b', 'Slot between the two tenons: 6.1 mm wide (4.1 mm at J01 and J07). **Cut it from the end of the rail**, so that the bottom is flat. If you cut from the side, square the bottom corners, or the shoulder stays open.', ''),
  ('b', '**No dowels, no single tenon, no screws, no pocket holes.** The strength was calculated for two tenons.', ''),
  ('b', f"If you cannot cut twin tenons, **ask first**. The only fallback, weaker, is two loose tenons 6 x 40 mm side by side (Domino 6 x 40 or equal), only for {by('A', 'B')}, with sample joints made the same way. The left corners have no fallback.", ''),
  ('b', f"In the left corners the short mortises open into the long ones. That is intended; cut the long pair first. At the top of P01, P03 and P04 only {S-JT['B']['LO']-JT['B']['TH']:g} mm of wood stays above the mortise: cut the mortise first, then trim the bar to length.", ''),
  ('b', 'Cut both tenons and the slot in one set-up. Steps for cutters and all positions: `cnc/cnc_tables.xlsx`.', 'md'),
  ('b', 'The drawings are in mm, **first-angle projection**. US drawings normally use third-angle.', '')]),
 ('The lean is intended. The jigs set it', [
  ('p', f'The chair leans **{cp.THETA:g}°** to the right, seen from the front. Please do not straighten it. The joints on the right sit {STEP:.2f} mm ({inch(STEP, 3)} in) lower on their posts, that makes the lean. In the frame every cut is square. Only the two ends of the seat are cut at an angle, parallel to each other: {SW["tilt"]:.1f}° on version W, {SE["tilt"]:.1f}° on version E. **Cut the feet square to the legs, not level with the floor.** Each foot then stands on its lower right edge.', ''),
  ('p', f'**Jigs:** a gluing board and a closing jig hold the lean and the feet. **Please make these jigs** (`jig_drawings.pdf`, 18 mm birch plywood), **or use your own that hold the same step** of {STEP:.2f} mm within ±0.10 mm (0.004 in).', '')]),
 ('Seat depth: measure the moisture on the day of cutting', [
  ('p', f'The seat shrinks and swells from front to rear, so it needs a gap at both rails, **after painting**. Paint takes about {dd.LESS} of each gap; the cut sizes allow for that. The CAD files show {SEAT_IN:g} mm, the painted size for American white ash at 8 %. **Cut to the table, not to the CAD size.**', ''),
  ('t', seat_rows(), ''),
  ('p', 'US hardwood is usually at 6 to 8 % moisture. Between two columns take the value in the middle.', 'md'),
  ('p', f'Front and rear gap equal within {dd.GAP} mm. Write down the moisture and the depth that you cut. **Measure the slots for the loose tenons from the middle of the depth:** 0 and {abs(cp.DOM_Z[0]):g} mm ({inch(abs(cp.DOM_Z[0]))} in) in front and behind. The middle loose tenon on each side is glued at both ends. The outer four are glued into the seat only and slide in the side rails.', '')]),
 ('Tolerances that matter', [('t', TOLS, '')]),
 (f'{NS.capitalize()} sample joints: glue, break, report', [
  ('p', f'Nobody has tested these joints. Their strength is only calculated, and gluing makes a big difference. Your {NS} samples decide if the chair is glued at all.', ''),
  ('n', f"Three each of {join(IDS)}, pieces {min(ex.TEST)} to {max(ex.TEST)} on sheets 19 and 20. Same boards, cutters, glue and person as for the chair. No paint. Glue on all sides of both tenons, also the rounded edges, and on the mortise walls.", ''),
  ('n', f"**Glue {J_IDS} in two stages, as in the chair:** first the short stub ("+', '.join(f"{q['stub']} into {q['leg']}" for q in TWO)+") with the waxed dummy tenon in the open mortises. A day later the long rail ("+', '.join(f"{q['rail']} into {q['leg']}" for q in TWO)+').', ''),
  ('n', f'{WAIT["samples"]} days after the last gluing clamp the leg piece upright, J01 with the open end up. Hang a bucket on the rail, 300 mm (11.8 in) from the shoulder. Add sand slowly, near the limit in 0.5 kg (1 lb) steps, for J03 half of that. Eye protection.', ''),
  ('n', f'Send me the {NS} breaking weights and a photo of each break. **Please wait for my OK before you glue the chair.**', ''),
  ('t', SROWS, 'pdf'), ('t', SROWS_MD, 'md'),
  ('p', ONOTE, ''),
  ('p', ('The limits are preliminary. I will confirm them with the order. ' if PRE else '')+'The limits are weights at 300 mm. They come from the calculated loads of the test method EN 1728.', 'md'),
  ('p', 'By calculation about half of the strength is lost if the rounded edges of the tenons get no glue.', 'md'),
  ('p', 'Details of the test: `prototype_protocol.pdf`, part 2. With a rail that hangs 300 mm out, moment in N·m = mass in kg x 9.81 x 0.30.', 'md')]),
 ('Order of painting and gluing', [
  ('n', 'Dry-fit everything. Send photos of all open joints **before** gluing.', ''),
  ('n', f'Ease the edges to about {cp.ARRIS:g} mm radius so that paint holds, **above all those in the seat gap**, but not at the joint lines: they stay sharp and closed. Sand 150 to 180 grit, raise the grain, take it off.', ''),
  ('n', f'Mask tenon cheeks, shoulders, mortises, all glue faces (also the middle 70 mm of the two seat ends), the slots of the outer loose tenons, **and the seat top and underside**. No paint in the joints: a tenon has only {cp.FIT_T:.2f} mm of play.', ''),
  ('n', f'**Before gluing paint only what is hidden later:** the front and rear edge of the seat with a strip of about 5 mm (3/16 in) round the edge, and the inner faces of the front and rear seat rails. At most three thin color coats, **no clear coat, not more than {dd.FILM} mm (0.004 in) on a face**. The two seat ends: one thin coat.', ''),
  ('n', 'Glue the two side frames flat. The clamp over the dummy tenons needs 85 mm (3 3/8 in) reach, or you cannot pull them out. A day later close the chair. Check lean, step and feet before the glue sets. Let it dry for a day.', ''),
  ('n', '**Then spray bars, seat top and underside together on the glued chair.** So all get the same coats, and one film covers all joint lines. 320 grit between the coats. Paper strips in the seat gaps keep more paint out.', ''),
  ('p', 'How to glue, step by step: `assembly_guide.pdf`, steps 1 to 9. All sides of both tenons need glue, also the rounded edges.', 'md')]),
 ('Color', [
  ('p', f'**{bom.RED}**, sprayed opaque with **open pores**: do not fill the grain, its texture stays visible. Satin, about 30 degree sheen, then one thin clear satin coat. **If my message names another color, that color replaces RAL 3020** in this brief and in all drawings.', ''),
  ('b', 'Use your own paint system if it does this and meets the VOC rules at your place. If not: Target Coatings EMTECH EM6500, water-based pigmented lacquer, tinted to RAL, satin 30 degrees (39 USD per 32 oz seen on the product page, SCAQMD compliant by its data sheet).', ''),
  ('b', 'Before you paint anything, also the hidden faces, send **two painted boards** of the same ash: RAL 3020 and RAL 3028, with another color two boards in that color. I choose. With the chair: a sealed bottle of at least **100 ml (3.4 fl oz)** of the same paint.', ''),
  ('b', f'Product page: https://www.targetcoatings.com/product/water-based-custom-tint-lacquer/', 'md'),
  ('b', 'For information: the manufacturer sells the ash chair stained black and lacquered. That is not ordered here.', 'md')]),
 ('Packing and delivery', [
  ('b', 'Let the paint cure before packing: 120 hours at 21 °C (70 °F) for EM6500, or as your data sheet says. **No plastic on fresh paint:** clean paper or cloth first, then foam and a box.', ''),
  ('b', f'The chair travels glued and upright. Box about {BOXI[0]} x {BOXI[1]} x {BOXI[2]} mm inside ({inch(BOXI[0], 0)} x {inch(BOXI[1], 0)} x {inch(BOXI[2], 0)} in), nothing presses on the seat or the top rail.', ''),
  ('b', '**Place and date of delivery: see my message.**', ''),
  ('p', f'Waiting times alone add up to about {DAYS} days: {WAIT["samples"]} for the samples, {WAIT["glue"]} for three glue-ups, {WAIT["paint"]} for the paint. Please insure the delivery.', '')]),
 ('Please answer in your quote', [
  ('n', 'Can you do everything? What goes to a partner?', ''),
  ('n', 'Which ash, at what moisture? Can you get wide flat-sawn seat boards?', ''),
  ('n', f"Can you cut the twin tenons with 5 and 6 mm cutters and hold {T['pair']} mm on the center distance?", ''),
  ('n', 'Which paint do you use? Can you leave the pores open?', ''),
  ('n', f'Price for: parts and wood; {NS} sample joints; the jigs (or are they included?); gluing; painting with two sample boards; packing; delivery. Taxes? Is seat W the same price as seat E?', ''),
  ('n', 'Price for a second set of samples? Earliest start and delivery date?', ''),
  ('n', 'How much in advance? I would like to pay for parts and samples first, the rest after the samples pass.', ''),
  ('n', 'Would you change anything? Please ask before you do it.', '')]),
 ('Files', [
  ('p', '`chair_drawings.pdf`: 1 overview, 4 to 14 parts, 14E seat E, 15 to 18 joints and tolerances, 19 and 20 sample joints. `marking_template_A3.pdf`: joint positions 1:1. `cad/`: STEP files of the chair, every part, the sample pieces and seat E. `drawings/dxf/`: outlines 1:1. `cnc/cnc_tables.xlsx`: position of every cut. `jig_drawings.pdf` and `jigs/dxf/`: jigs. `assembly_guide.pdf`: gluing. `prototype_protocol.pdf`: sample test. `receiving_check.pdf`: what I check on arrival. `hero_red.jpg`: picture'+(', `chair_9p5_red.glb`: 3D model for the screen' if os.path.exists(f'{ROOT}/export/chair_9p5_red.glb') else '')+'.', '')]),
]
SAFETY = 'By calculation the chair does **not** pass the European sideways stability test EN 1022 on its leaning side: the right side seen from the front, the left hand of the person sitting on it. The shape is intentional. Please do not change it. Nobody asks you to certify the chair.'

# ---------- Markdown ----------
def markdown():
    cell = lambda v: str(v).replace('|', ' / ')
    def table(rows): return '| '+' | '.join(cell(v) for v in rows[0])+' |\n|'+'---|'*len(rows[0])+'\n'+'\n'.join('| '+' | '.join(cell(v) for v in r)+' |' for r in rows[1:])
    L = ['# Request for a quote: one ash chair, built, painted and delivered', 'One company does everything: cut, mill, glue, paint, deliver. This is the text of `shop_brief.pdf` (US Letter) with a few more details. Add your name and address in the e-mail, not here. If you glue and paint the chair at home, ask only for the parts, the sample pieces and the jigs, and leave out sections 8 to 10.',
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

# ---------- PDF ----------
PW, PH = 612., 792.; MX = 34.; GAP = 18.; CW = (PW-2*MX-GAP)/2; RED = HexColor('#BE1622'); INK = HexColor('#1B1B1B'); GREY = HexColor('#6A6A6A'); PALE = HexColor('#F1EFEC'); LINE = HexColor('#C9C5BF')
registerFontFamily('L', normal='L', bold='LB', italic='LI', boldItalic='LB')
def fonts(fs):
    "all text styles for one body size; the table text is a little smaller"
    global FS, PS, BS, NS_, HS_, TC, TH_
    FS = fs; PS = ParagraphStyle('p', fontName='L', fontSize=fs, leading=fs*1.225, textColor=INK, bulletFontName='L'); BS = ParagraphStyle('b', parent=PS, leftIndent=9, bulletIndent=1.5, bulletFontSize=fs); NS_ = ParagraphStyle('n', parent=PS, leftIndent=11.5, bulletIndent=1, bulletFontName='LB', bulletFontSize=fs)
    HS_ = ParagraphStyle('h', parent=PS, fontName='LB', fontSize=fs*1.23, leading=fs*1.48); TC = ParagraphStyle('tc', parent=PS, fontSize=fs*.9, leading=fs*1.07); TH_ = ParagraphStyle('th', parent=TC, fontName='LB')
fonts(7.75)
rich = lambda t: re.sub(r'`(.+?)`', r'<i>\1</i>', re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t.replace('&', '&amp;').replace('<', '&lt;')))
class Flow:
    """text that runs from column to column and page to page. cols = [(page, x, top, bottom)]. dry = measure only"""
    def __init__(s, c, cols, w, dry=False): s.c, s.cols, s.w, s.dry, s.k = c, cols, w, dry, 0; s.page, s.x, s.y, s.b = cols[0]; s.top = s.y; s.over = False
    def next(s):
        s.k += 1
        if s.k >= len(s.cols): s.over = True; s.k = len(s.cols)-1; s.y = 1e6; return
        page, s.x, s.y, s.b = s.cols[s.k]; s.top = s.y
        if page != s.page:
            if not s.dry: s.c.showPage(); head(s.c, page, s.cols[-1][0])
            s.page = page
    def items(s, items):
        """[(flowable or function, height, space after)] for the items of one section"""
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
        L = s.items(items); H = Paragraph(f'<font color="#BE1622">{i}</font>&nbsp;&nbsp;{h}', HS_); hh = H.wrap(s.w, 500)[1]; need = 9.4+hh+L[0][1]+(L[1][1] if len(L) > 1 and L[0][1] < 14 else 0)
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
    n = len(rows[0]); share = {7: (.31, .115, .105, .105, .14, .125, .10), 6: (.30, .14, .14, .14, .14, .14), 4: (.49, .17, .17, .17), 3: (.585, .175, .24)}[n]
    fmt = lambda v, st: Paragraph(rich(str(v)).replace('|', '<br/>'), st); t = Table([[fmt(v, TH_ if i == 0 else TC) for j, v in enumerate(r)] for i, r in enumerate(rows)], colWidths=[w*q for q in share])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('LEFTPADDING', (0, 0), (-1, -1), 2.6), ('RIGHTPADDING', (0, 0), (-1, -1), 2), ('TOPPADDING', (0, 0), (-1, -1), 1.05), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.75), ('BACKGROUND', (0, 0), (-1, 0), PALE), ('LINEBELOW', (0, 0), (-1, -1), .35, LINE), ('LINEABOVE', (0, 0), (-1, 0), .35, LINE)])); return t

def persp(shapes, eye, target):
    """hidden-line drawing in true perspective. returns polylines, unit = model mm in the plane of the target"""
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
    """dimension with mm in bold and inches below it (horizontal) or beside it (vertical)"""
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
    """front view with dimensions, perspective, size table. y0 = floor line on the page"""
    P = {k: ex.solid(w).moved(cc.frame_to_cad()) for k, w in cc.build(None, True, False).items()}; sh = [v for k, v in P.items() if not k.startswith('H01')]; k = .262
    b = [v.BoundingBox(1e-4) for v in sh]; x0 = MX+46-min(q.xmin for q in b)*k; v, _ = hlr(sh, (0, -1, 0), (1, 0, 0)); M = lambda p: (x0+p[0]*k, y0+p[1]*k); L, R, top = min(q.xmin for q in b), max(q.xmax for q in b), max(q.zmax for q in b)
    w = lambda e, f: (lambda q: M((q[0], q[1])))(cp.to_world((e, f, 200)))
    c.setStrokeColor(GREY); c.setLineWidth(.5); c.line(M((L, 0))[0]-10, y0, M((R, 0))[0]+34, y0); strokes(c, _unique(v), M); foot = w(cp.SPAN+S*1.5, STEP); fl = w(-S/2, 0)
    dim(c, fl, foot, f'{(foot[0]-fl[0])/k:.0f}', f'({inch((foot[0]-fl[0])/k, 1)} in)', True, y0-13); dim(c, fl, M((R, 0)), f'{R-L:.0f} mm', f'({inch(R-L, 1)} in)', True, y0-27); dim(c, M((L, 0)), M((L+15, top)), f'{top:.0f} mm', f'{inch(top, 1)} in', False, M((L, 0))[0]-26)
    a, d = w(S/2, cp.H_LEG), w(S/2+cp.SPAN, cp.H_LEG+STEP); dim(c, (a[0], y0), a, f'{SL:.0f}', f'{inch(SL, 1)} in', False, a[0]+15, False); c.setLineWidth(.45); c.line(a[0]+1, a[1], a[0]+18, a[1]); dim(c, (d[0]+34, y0), (d[0]+12, d[1]), f'{SR:.0f}', f'{inch(SR, 1)} in', False, d[0]+40, False); c.line(d[0]+2, d[1], d[0]+43, d[1])
    # lean
    q = w(S/2+cp.SPAN+S, 800+STEP); f0 = w(S/2+cp.SPAN+S, STEP); r = 163.; c.setDash(5, 2); c.setLineWidth(.45); c.line(f0[0], f0[1]+8, f0[0], f0[1]+r+7); c.setDash(); pa = c.beginPath(); pts = [(f0[0]+r*math.sin(math.radians(cp.THETA*i/20)), f0[1]+r*math.cos(math.radians(cp.THETA*i/20))) for i in range(21)]; pa.moveTo(*pts[0]); [pa.lineTo(*p) for p in pts[1:]]; c.drawPath(pa); arrow(c, *pts[-1], math.cos(dd.TH), -math.sin(dd.TH)); arrow(c, *pts[0], -1, 0); txt(c, f0[0]+3, f0[1]+r-10.5, f'{cp.THETA:g}°', 8.4, 'LB', col=RED, bg=True)
    txt(c, (fl[0]+foot[0])/2+8, y0+top*k+7, 'Front view', 8, 'LB', 'c')
    # perspective
    X1, sc = 356., .243; tgt = (15., 0., 400.); pl, at = persp(sh, (1150., -1950., 1150.), tgt); lo = min(p[1] for q in pl for p in q); N = lambda p: (X1+p[0]*sc, y0-14+(p[1]-lo)*sc); strokes(c, pl, N); PT = lambda x, y, z: N(at((x, y, z)))
    fr = lambda e, f, z: (lambda q: PT(q[0], -q[2], q[1]))(cp.to_world((e, f, z))); hi = max(p[1] for q in pl for p in q); txt(c, X1-68, y0+top*k+7, 'Perspective', 8, 'LB')
    m = fr(S/2+cp.SPAN*.40, cp.H_LEG+STEP*.40, 20); note(c, m, (X1-42, m[1]+30), ['arched grain,', 'left to right'], 'r'); e = fr(S/2+cp.SPAN*.30, cp.H_LEG+STEP*.30, 169.2); note(c, e, (X1-58, y0+25), ['gap, front', 'and rear'])
    e = fr(cp.SPAN+S*1.5, STEP+1, 185); note(c, e, (e[0]+20, e[1]+14), ['feet cut square', 'to the legs'])
    # size table
    xs = 482.; ys = y0+top*k+7; txt(c, xs, ys, 'Size', 8, 'LB'); ys -= 4
    for n, v_, dg in SIZE+[('Weight, no paint', None, 0)]:
        c.setStrokeColor(LINE); c.setLineWidth(.5); c.line(xs, ys, PW-MX, ys); txt(c, xs, ys-7.6, n.replace(', seen from the front', ', front view').replace('Seat height, ', 'Seat, '), 6.6, 'L', col=GREY); txt(c, xs, ys-16.2, f'{MASS:.1f} kg' if v_ is None else f'{v_:.0f} mm', 7.8, 'LB'); txt(c, PW-MX, ys-16.2, f'{MASS/.45359237:.1f} lb' if v_ is None else f'{inch(v_, dg)} in', 7.4, 'L', 'r'); ys -= 20
def joint_figure(c, x, y, w):
    """section through a type A joint, seen from above. y = top edge. returns the height used"""
    if c is None: return 19+(S+3.5)*1.5+3
    a = JT['A']; k = 1.5; Lr = 60.; post = HexColor('#E3DED6'); rail = HexColor('#CFC8BD'); oy = y-19-S*k; ox = x+30; c.setLineWidth(.9); c.setStrokeColor(INK); X = lambda v: ox+v*k; Y = lambda v: oy+v*k
    c.setFillColor(post); c.rect(X(0), Y(-3.5), S*k, (S+7)*k, stroke=0, fill=1); c.setFillColor(rail); c.rect(X(S), Y(0), (Lr-S)*k, S*k, stroke=0, fill=1); ed = [S/2-a['PITCH']/2, S/2+a['PITCH']/2]
    for q in ed: c.setFillColor(white); c.rect(X(S-a['D']), Y(q-a['T']/2), a['D']*k, a['T']*k, stroke=1, fill=1); c.setFillColor(rail); c.rect(X(S-a['L']), Y(q-a['T']/2)+.5, a['L']*k+.9, a['T']*k-1, stroke=0, fill=1)
    c.setLineWidth(.9); [c.line(X(v), Y(-3.5), X(v), Y(S+3.5)) for v in (0,)]; p = [0]+[v for q in ed for v in (q-3, q+3)]+[S]; [c.line(X(S), Y(u), X(S), Y(v)) for u, v in zip(p[::2], p[1::2])]; [c.line(X(S), Y(u), X(S), Y(v)) for u, v in ((-3.5, 0), (S, S+3.5))]; [c.line(X(S), Y(v), X(Lr), Y(v)) for v in (0, S)]
    xx = X(0)-9; c.setLineWidth(.4); [c.line(xx-2, Y(v), xx+2, Y(v)) for v in p]; c.line(xx, Y(0), xx, Y(S)); [txt(c, xx-3.5, Y((u+v)/2)-2.4, f'{v-u:g}', 6.8, 'LB', 'r') for u, v in zip(p, p[1:])]
    txt(c, X(S/2), Y(S+3.5)+3, 'post', 7, 'L', 'c', GREY); txt(c, X((Lr+S)/2), Y(S/2)-2.4, 'rail', 7, 'L', 'c', INK)
    xt = X(Lr)+10; [txt(c, xt, Y(S)-5-9.4*i, t_, 7.3, f_) for i, (t_, f_) in enumerate((('Section through a normal joint', 'LB'), (f"tenons {a['T']-cp.FIT_T:.1f} thick, {a['TH']-cp.FIT_H:.1f} high, {a['L']:g} long", 'L'), (f"mortises {a['T']:.1f} wide, {a['D']:g} deep", 'L'), (f"centers {a['PITCH']:g} {T['pair']}, all in mm", 'L'), ('bar 30 = 5 x 6 mm', 'L')))]
    return 19+(S+3.5)*k+3
def head(c, page, n=2):
    c.setFillColor(RED); c.rect(0, PH-9, PW, 9, stroke=0, fill=1); txt(c, MX, 17, 'Sizes in mm unless marked. Left and right are always as seen from the front of the chair. Please do not scale the pictures.', 6.8, 'L', col=GREY); txt(c, PW-MX, 17, f'Page {page} of {n}', 6.8, 'LB', 'r', GREY)
def pdf():
    """two pages if the text fits at 7.75 pt or more, otherwise three pages with the largest text that fits"""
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
    c = canvas.Canvas(path, pagesize=(PW, PH), pageCompression=1); c.setTitle('Request for a quote: one ash chair, built, painted and delivered'); c.setAuthor(''); c.setSubject('Shop brief, US Letter')
    head(c, 1, n); txt(c, MX, PH-34, 'One ash chair: cut, glued, painted and delivered', 17, 'LB'); txt(c, MX, PH-46.5, 'Request for a quote. One company does the whole job. One chair, for private use.', 8.8, 'L', col=GREY); drawings(c, FLOOR)
    f = run(c, n, False); assert not f.over; c.showPage(); c.save(); print(f'PDF: {n} pages, text {fit:g} pt, tables {fit*.9:.1f} pt; the last column ends at {f.y:.0f} (limit {B:g}), column {f.k+1} of {2*n}'); return n
def main():
    os.makedirs(OUT, exist_ok=True); t = markdown(); bad = re.findall('\u2014|\u2013|/home/|/root/|\\bnan\\b|\\bNone\\b(?! of this| in the)', t+SAFETY); assert not bad, bad; open(f'{OUT}/shop_brief.md', 'w', encoding='utf-8').write(t); print('docs/manufacturing/shop_brief.md', len(t.split()), 'words'); print(f'docs/manufacturing/shop_brief.pdf, {pdf()} pages, US Letter')
if __name__ == '__main__': main()
