"""Writes the manufacturing and test documents (Markdown, and a PDF of each through docs_pdf.py). All numbers come from chair_params.py, the CNC table, the jigs, fea/summary.json (sample joint limits) and fea/global/stability.json, read at build time.
Run:  python src/drawings_docs.py          (python src/docs_pdf.py alone makes only the PDFs again)"""
import os, sys, json, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair_params as cp, chair_cad as cc, export_cad as ex, cnc_tables as ct, jigs, bom
ROOT = ex.ROOT; T = ct.TOL; DV = cp.derived(); H = DV['h']; S = cp.S; D = cp.SPAN-2*cp.SEAT_GAP; TH = math.radians(cp.THETA); g = lambda v, n=2: f'{v:.{n}f}'.rstrip('0').rstrip('.') if n else f'{v:.0f}'
DIAG = math.hypot(cp.SPAN+2*S, cp.H_LEG); STB = cp.STR_C+S/2; SRB = cp.H_LEG-S; IH = SRB-STB; IDIAG = math.hypot(cp.SPAN, IH); BH = cp.H_POST-S-cp.H_LEG; BDIAG = math.hypot(cp.SPAN, BH)
P = cc.build(); BB = ex.solid(P['P12']).moved(cc.frame_to_cad()).BoundingBox(1e-5); SEAT_LOW = BB.zmin
BB_ALL = (lambda b: tuple(max(getattr(q, k+'max') for q in b)-min(getattr(q, k+'min') for q in b) for k in 'xyz'))([ex.solid(w).moved(cc.frame_to_cad()).BoundingBox(1e-4) for w in P.values()])      # width, depth, height
SUM = json.load(open(f'{ROOT}/fea/summary.json')); SMP = SUM['sample_test']; PRELIM = 'preliminary' in SUM.get('status', '').lower()
JT = {q['joint']: q for q in ct.joint_table()}; JTY = cp.JOINT_TYPES; COVER = S-JTY['B']['TH']-JTY['B']['LO']; TWA, TWC = JTY['A'], JTY['CA']; OPEN = [j for j in cp.joints() if j['open_end']]
STA = json.load(open(f'{ROOT}/fea/global/stability.json')); STA = STA.get(f'{cp.THETA:g}') or STA['10']; E22 = STA['en1022']; SIDE = E22['Sideways, lean side (7.3.4)']; CORN = E22['Corner front, lean side (7.3.3)']; TIPF = STA['empty_tip_force_seat_N'][0]; TIPA = STA['empty_tilt_deg'][0]; LIM = min(STA[f'person{k}_shift_mm'][0] for k in (60, 80, 110)); REAL = min(r['limit_real'] for r in STA['offset_table'])
def back_limit(kg=100.):
    "pull on the back rail at which the front feet lift, load in the middle of the seat"
    z = -STA['contact']['z'][0]; return (kg*9.81*z+STA['mass_kg']*9.81*(STA['cog'][2]+z))/E22['_geom']['rail_mid']
def side_limit(kg=100.):
    x = STA['contact']['xR']; return (kg*9.81*(x-STA['seat_centre'][0])+STA['mass_kg']*9.81*(x-STA['cog'][0]))/STA['seat_centre'][1]
GG = bom.glue_g(); NJ = len(cp.joints())   # grams on the surfaces of all joints
EU, US = (w for w, _ in bom.WOODS); LESS = f'{bom.PAINT_GAP[0]:g} to {bom.PAINT_GAP[1]:g} mm'
def seat_table(woods=(EU, US), de=False, inch=False):
    "Markdown table: seat depth to cut and gap after painting, for both woods and every moisture"
    c = (lambda v: v.replace('.', ',')) if de else (lambda v: v); W = dict(bom.WOODS); q = lambda v: f'{v:.1f}'+(f' ({v/25.4:.3f} in)' if inch else '')
    t = [('Holzfeuchte am Tag des Zuschnitts' if de else 'Wood moisture on the day of cutting')]+[f'{m} %' for m in bom.MCS]; L = ['| '+' | '.join(t)+' |', '|---|'+'---|'*len(bom.MCS)]
    for w in woods:
        r = [bom.seat_row(m, w) for m in bom.MCS]
        L.append('| '+' | '.join([f'{W[w]}: rohes Holz schneiden auf, mm' if de else f'{w}: cut the bare wood to, mm']+[c(q(v[2])) for v in r])+' |')
        L.append('| '+' | '.join([f'{W[w]}: Fuge vorne und hinten nach dem Lackieren, mm' if de else f'{w}: gap front and rear after painting, mm']+[c(f'{v[0]:.1f}') for v in r])+' |')
    return '\n'.join(L)
SF = bom.seat_forms(); TILT = {k: f"{v['tilt']:.1f}°" for k, v in SF.items()}; F01 = lambda v: f'{v:.1f}'
GAP = f'{bom.GAP_TOL:g}'; FILM = f'{bom.FILM_MAX:.2f}'
SEAT_RULE = f"""**Measure the wood moisture on the day of cutting**, in three places on each board, and take the size from the table. The drawn depth of {g(D)} mm is the painted size. It fits European ash at 9 % and American white ash at 8 %. The paint on the seat edge and on the rail together takes about {LESS} of each gap, so the bare wood is cut {bom.CUT_LESS:g} mm shallower than the painted size. **The gap must be there after painting.** It must be the value in the table, plus or minus {GAP}, front and rear equal within {GAP}. Always measure the slots from the middle of the seat depth: one in the middle, one {abs(cp.DOM_Z[0]):g} in front of it and one {abs(cp.DOM_Z[0]):g} behind it."""
SEAT_LEN = f'0 to {T["seat_len"].split("/-")[1]} shorter than the measured shoulder length of P05 and P06, paint included'      # review decision 7
# ---- sample joints: every number is read from fea/summary.json. A new type in that file appears here by itself
STANDS = dict(A=('the eight normal joints', 'tenons 6 mm thick, 26 high'), CB=('the front left corner, the weakest place for a long pair', 'tenons 5 mm thick, 20 high, open leg end'), KA=('the rear left corner, the weakest corner of the chair', 'tenons 6 mm thick, 26 high, only 9 long'))
KA_FALLBACK = dict(joint='J03', demand_Nm=21.0, demand_from='J03, S2, solid model version 2', expected_mean_Nm=25.5, go_mean_Nm=24, go_min_Nm=19, stop_below_Nm=21, full_test_needed_Nm=29)      # review decision 2; used only while fea/summary.json has no type_KA
OUTCOMES = SMP.get('outcomes') or ['As strong as calculated: build, for normal careful sitting', 'Weaker than calculated: only for one calm adult, loading stops at 100 kg, or improve the gluing and break three new samples', 'Do not build']
CASE = {'S1': 'pressing on the seat', 'S2': 'pressing on the seat and pushing back against the back rail', 'S3': 'pressing on the front edge', 'S4': 'pushing the loaded chair forwards', 'S5a': 'pushing the chair sideways, in the direction it leans', 'S5b': 'pushing the chair sideways, against the lean', 'D1': 'loading seat and back many times', 'D2': 'loading the front corner many times'}
plain = lambda s: re.sub(r'\bS5a\b|\bS5b\b|\bS[1-4]\b|\bD[12]\b', lambda m: f'test {m.group(0)} ({CASE[m.group(0)]})', s.replace('solid model version', 'calculated with the solid model of joinery version'))
KG = lambda Nm: Nm/.3/9.81; LB = lambda Nm: KG(Nm)/.45359237; NUM = {3: 'three', 6: 'six', 9: 'nine', 12: 'twelve'}
def samples():
    out = []; JB = {j['id']: j['type'] for j in cp.joints()}; PJ = SUM.get('per_joint') or {}; X = dict(SMP); X.setdefault('type_KA', KA_FALLBACK)
    for k, r in X.items():
        if not (isinstance(r, dict) and 'go_mean_Nm' in r): continue
        ty = k.replace('type_', ''); same = [j for j, y in JB.items() if y == ty]; sit = [PJ[j][c]['moment_Nm'] for j in same for c in ('U1', 'U2') if c in PJ.get(j, {})]; leg, stub, rail = bom.pieces(r['joint'])
        out.append(dict(id=r['joint'], type=ty, leg=leg, stub=stub, rail=rail, stub_joint=bom.SAMPLES[r['joint']], pieces=' + '.join(x for x in (leg, stub, rail) if x), stands=STANDS.get(ty, (f'type {ty}', ''))[0], size=STANDS.get(ty, ('', ''))[1], go=r['go_mean_Nm'], low=r['go_min_Nm'], stop=r['stop_below_Nm'], demand=r['demand_Nm'], source=plain(r['demand_from']), expected=r['expected_mean_Nm'], second=r.get('demand_second_model_Nm'), full=r.get('full_test_needed_Nm'), sit=max(sit) if sit else None, all_eq=r.get('all_forces_equivalent_Nm'), all_from=plain(r['all_forces_from']) if r.get('all_forces_from') else 'all end forces'))
    assert out and all(q['low'] <= q['go'] and q['stop'] <= q['go'] for q in out), out; return out
def nsamples(): return NUM[3*len(samples())]
def outcome_note(kg=False):
    """the lines that stand under every table with the three outcomes (review decision 3)"""
    Q = samples(); c = (lambda v: f'{KG(v):.1f} kg ({LB(v):.0f} lb)') if kg else (lambda v: f'{v:g} N·m'); full = {q['id']: q['full'] for q in Q if q['full']}
    a = (SMP.get('outcomes_note') or 'None of this shows that the chair passes the European strength test EN 12520. For that, J09 would need about 76 N.m and J01 about 45 N.m.').replace('N.m', 'N·m').strip()
    if 'J03' in full and 'J03' not in a: a += f" J03 would need about {full['J03']:g} N·m."
    return f"**{a}**\n\nThe expected values lie close to the limits: "+', '.join(f"{q['id']} {c(q['expected'])} expected, {c(q['go'])} needed" for q in Q)+'. So the middle outcome is likely.'
PRIVATE = """The design belongs to its owners (FRAMA and the designer). These files are meant for one copy for your own private use. Please do not sell chairs made from them. Having a paid shop make the parts can be judged differently from making them yourself. This note is not legal advice; ask a lawyer if you are unsure."""


def parts_brief():
    """what to order from a wood shop when the chair is glued and painted at home"""
    J = cp.joints(); nm = len(J); ns = 2*len(cp.dominos()); Q = samples(); TH_A, TH_B = TWA['TH']-cp.FIT_H, JTY['B']['TH']-cp.FIT_H; w, e_ = SF['W'], SF['E']; L_ = bom.plen; names = lambda k, u='und': (f' {u} '.join(k) if len(k) < 3 else ', '.join(k[:-1])+f' {u} '+k[-1])
    m4 = sorted(q['leg'] for q in Q if q['stub']); m2 = sorted(q['leg'] for q in Q if not q['stub']); ra = sorted(q['rail'] for q in Q); st = sorted({q['stub']: L_(q['stub']) for q in Q if q['stub']}.items()); tl = {j['id']: j['length'] for j in cp.joints()}; stl = {q['stub']: tl[q['stub_joint']] for q in Q if q['stub']}
    tp_en = f"{3*len(m4)} pieces {S:g} x {S:g} x {L_(m4[0]):g} with four mortises ({names(m4, 'and')}), {3*len(m2)} with two ({names(m2, 'and')}). {3*len(ra)} pieces {S:g} x {S:g} with two tenons at one end ({', '.join(f'{k} {L_(k):g} long' for k in ra)}). "+' '.join(f"3 stubs {S:g} x {S:g}, {v:g} long with the tenons, with two tenons {stl[k]:g} long ({k})." for k, v in st)+' Sheets C95-19 and C95-20'
    return f"""# Request for a quote: parts for one ash chair

I am building one chair for my own use and need a shop to machine the wooden parts, nine sample joints and the plywood jigs. **I will glue and paint the chair myself.** Please quote price and delivery date.

**Left and right are always as seen from the front.** Sizes in mm.

| Parts | Qty | Finished size, mm |
|---|---|---|
| Rear posts P01, P02 | 2 | {S:g} x {S:g} x {cp.H_POST:g} |
| Front legs P03, P04 | 2 | {S:g} x {S:g} x {cp.H_LEG:g} |
| Rails and stretchers P05 to P11 | 7 | {S:g} x {S:g}, {cp.SPAN:g} between the shoulders, plus two tenons at each end, {g(TWA['L'])} or {g(JTY['KA']['L'])} long |
| Seat P12, version W or E | 1 | about {w['length']:.0f} x {g(D)}. W, wedge: {w['thin']:.1f} thick on the left, {w['thick']:.1f} on the right. E, even board: {e_['thick']:.1f} thick |
| Test pieces for {len(Q)*3} sample joints | 3 each | {tp_en} |
| Jigs G01 to G10, 18 mm birch plywood | 1 set | cut from the DXF files, list in `jigs/cut_list.xlsx`. On G05 the step of {H:.2f} ±0.10 counts. Not assembled |
| Dummy tenons G11, from an ash offcut | 2 | one for J01, one for J03, sheet J95-03 |

**Seat: two versions, W or E.** I tell you which one with the order. The price should be the same; tell me if not. Please do not cut the seat before that. All other parts and all joints are the same.

**Please tell me in your quote:**

1. The price for the parts, for the {len(Q)*3} sample joints and for the jigs, and the delivery date.
2. Which ash you use and how dry it is. Can you get wide flat-sawn boards for the seat?
3. Can you cut mortises with 5 and 6 mm cutters and hold ±0.03 mm on the centre distance?
4. How do you cut the slots in the angled seat ends, on the CNC or with a Domino? Please measure the real width of the loose tenons first ({cp.DOM_W:g} mm assumed).
5. Would you change anything? Please ask before you do it.

**Material:** European ash (Fraxinus excelsior), straight-grained, no knots at the joints, kiln-dried, **8 to 9 % wood moisture**. American white ash (Fraxinus americana) is an equal substitute and usually drier, 6 to 8 %. Seat: **flat sawn**, 2 or 3 wide boards, arched figure on top, grain left to right, glued with D3 or D4 glue. No strip panel. All from one board if possible.

**Joints: twin tenons side by side.** Each of the {nm} frame joints has two thin blind tenons side by side, and two mortises to match.

| Joints | Mortise, wide | Tenon, thick | Height mortise / tenon | Length / mortise depth | Centre distance |
|---|---|---|---|---|---|
| J02 J04 J06 J09 J11 J12 J13 J14 | 2 x 6 | 2 x 5.9 | 26 / {g(TH_A)} | 23 / 24 | 12, centred |
| J05 J10 (open leg end) | 2 x 6 | 2 x 5.9 | 20 / {g(TH_B)} | 23 / 24 | 12, centred |
| J07, J01 (left corner, long; J01 at an open end) | 2 x 5 | 2 x 4.9 | 26 / {g(TH_A)}, J01: 20 / {g(TH_B)} | 23 / 24 | 9, moved 2 outwards |
| J03, J08 (left corner, short; J08 at an open end) | 2 x 6 | 2 x 5.9 | 26 / {g(TH_A)}, J08: 20 / {g(TH_B)} | 9 / 10 | 12, centred |

- **Cutters:** solid carbide upcut spiral, 6 mm and 5 mm, cutting length at least {ct.CLEN:g} mm. Ramp in, depth steps of at most half the diameter, lift out after each step and clear the chips. Cut both mortises of a pair without re-clamping.
- **Slot between the tenons:** 6.1 mm (4.1 mm at J01 and J07), open at the top and bottom. Saw or mill it **from the end of the rail**, along its length, so that the bottom is flat into the corners. If you cut from the side, square the round corners at the bottom, or the shoulder does not close. Tenon ends round, or with a chamfer of {ct.tenon_chamfer(5.9):g} x 45° ({ct.tenon_chamfer(4.9):g} x 45° on the 5 mm tenons).
- **Left-hand corners:** the short mortises open into the long ones. That is intended. Cut the long pair first.
- **Please do not change this without asking.** One thick tenon or dowels have much less glued area. The strength was calculated for two tenons, and the test pieces are only valid for this joint.
- **Fallback without CNC, weaker:** two loose tenons 6 x 40 side by side (Domino 6 x 40 or equal) at the same centre distance, 20 mm deep on each side, loose tenons shortened by 1 mm, only for J02, J04, J05, J06 and J09 to J14. Please ask first; the test pieces must then be made the same way. There is no fallback for the left-hand corners J01, J03, J07 and J08.

Also {ns} slots of {cp.DOM_T:g} mm for Domino 8 x 40 in the seat and the side rails. All frame joints are exactly 90°. Only the seat has angled cuts: both ends are parallel. Version W: **{w['tilt']:.1f}°**, top face {DV['seat_top_vs_floor_deg']:.2f}° to the bottom face. Version E: **{e_['tilt']:.1f}°**, top and bottom parallel (sheet C95-14E).

**Tolerances that matter:** section {S:.2f} {T['section']}. Shoulder to shoulder {cp.SPAN:.2f} {T['shoulder']}, {T['shoulder_match']}. **Centre distance of the tenons and of the mortises {T['pair']}.** Mortise 6.00 or 5.00 {T['m_w']}, tenon 5.90 or 4.90 {T['t_t']}, so 0.10 clearance for each tenon. **Accept by measurement: 0.05 to 0.15 clearance for each tenon.** The dry pair then goes in by hand without force. Tenon height 0.20 less than the mortise; the jigs need this play. Shoulders and foot ends square within 0.05 over {S:g}. **Seat length between the angled ends:** {SEAT_LEN}. Everything else ISO 2768-m.

**Please note:** at three open leg ends (top of P01, P03, P04) only {g(COVER)} mm of wood stays above the mortises. Cut the mortises first, then cut to length.

**Seat depth:** the seat moves across its depth. {SEAT_RULE}

{seat_table()}

**Delivery:** parts bare, with no primer or grain filler, sanded to P150, edges sharp, not glued, marked in pencil on a tenon, wrapped in film. Please add a note with the wood moisture and the seat depth that was cut, and some offcuts for colour samples.

**Files:** `drawings/chair_drawings.pdf` (all tenon types on sheet C95-18), `cad/parts` and `cad/test_pieces` (one STEP file per part, seat E in `cad/options`), `drawings/dxf` (outlines 1:1), `cnc/cnc_tables.xlsx` (position of every cut, with the zero points), `jigs/jig_drawings.pdf` and `jigs/dxf`.

"""


def assembly():
    b = BB; jm = {j['id']: j for j in cp.joints()}; fl = 1.2*S*S/1000
    grip = S+jigs.GD_GRIP; out_ = {i: grip+d['L'] for i, d in jigs.DUM.items()}      # height of a dummy tenon above the board, and what it needs to come out
    return f"""# Assembly guide

**Two uses.** At home you follow all steps. If one company builds and paints the chair, it uses steps 1 to 9 for the gluing. The order for that company is `shop_brief.pdf`, and you as the customer only need `receiving_check.pdf`.

For one person with a helper for step 7. Left and right are always **as seen from the front** of the chair. Sizes in mm. Drawings: `chair_drawings.pdf` (sheet numbers C95-..) and `jig_drawings.pdf` (J95-..).

## Time: about four to five weeks from the arrival of the parts

The handwork is about two days plus the painting (our estimate). The rest is waiting. This calendar adds up the waiting times that this package asks for:

| Day | What happens | Wait |
|---|---|---|
| 1 to 7 | The parts rest in the room where you will glue. Check them. Build the jigs. | 7 days |
| 8 and 9 | Glue the stubs into the sample pieces, a day later the sample rails | 24 hours each |
| 9 to 16 | The samples dry. Meanwhile dry-fit (steps 2 and 3), then round, sand and paint the hidden faces (step 5) | 7 days |
| 16 | Break the samples and read the table. Only then decide if the chair is glued | |
| 17 and 18 | Glue the two side frames (step 4) and the loose tenons into the seat | 24 hours |
| 19 and 20 | Close the chair (step 7). It stays in the jig overnight. Check it (step 8) | 24 hours |
| 21 to 24 | Clean up, sand, spray two or three colour coats and one clear coat (steps 9 and 10) | as the paint asks |
| 25 to 29 | The paint hardens. The paint named in `shop_brief.pdf` needs 120 hours | about 5 days |
| from 30 | First loading (step 12). Not before 7 days after the last gluing | |

**Source of the numbers.** Sizes come from the CAD model. Times and spread for the glue come from the maker's sheet of Titebond III (edition 2007) at 21 °C and 50 % humidity. Drying times of the clear lacquer in the black alternative come from the Aqua Clou data sheet (2014). Clamp times and tips without a source are workshop practice.

## The idea in three lines

1. Every joint of the frame is 90°. Nothing in the frame is cut at an angle.
2. The chair leans because the joints on the right sit **{H:.2f} mm** lower on their posts. The jigs set this step, not your eye.
3. Glue the two side frames flat first. Then close the chair along the left-right rails.

Every joint has **two thin tenons side by side**. They only work as a pair: both must go in straight and evenly, and all their sides need glue.

## What you need

- All parts, checked with `prototype_protocol.pdf` part 1. The seat in the version that was chosen, W or E. The steps are the same for both.
- Jigs G01 to G11, cork faced (3 mm) and taped. G11 are the two twin dummy tenons.
- 4 bar clamps with 600 mm opening. The chair with cauls is {cp.SPAN+2*S+2*(jigs.T+jigs.CORK):g} mm wide. **One of them needs a reach of at least 85 mm**, for example a parallel clamp with 95 mm. It goes over the dummy tenons in step 4. With 60 mm reach it still works, but takes one more action.
- Square, steel rule 1 m, caliper, angle rule, feeler gauge 0.05 to 0.50, light mallet, scraper, sharp chisel.
- **Flat glue brush of 5 mm or less and a thin wood stick**: the mortises are only 5 and 6 mm wide. Damp cloths, masking tape, paste wax.
- Sandpaper P120, P150, P180 and P320. P220 only for the black alternative.
- Titebond III or another D3 or D4 wood glue.
- For the tests: a vice, a strong bucket, a luggage scale, 130 kg of weights. See `prototype_protocol.pdf`.
- Room at 18 to 22 °C and 40 to 55 % humidity. Let the parts rest there for a week.

## Glue

- Each joint has **eight flat cheeks**: two on each of the two tenons, and the walls of the two mortises facing them. **Coat all eight**, also the inner sides that face the slot between the tenons, and thinly the shoulder. **The rounded upper and lower edges of each tenon need glue too**: by calculation about half of the strength is lost without it. If the glue is missing between one tenon side and its mortise wall, a quarter of the joint is lost.
- Amount about **{GG/NJ:.1f} g per joint** on average, that is a thin film of about 0.15 mm on each surface. Total for the {NJ} joints about {GG:.0f} g, with waste {5*round(2*GG/5):.0f} g. One 473 ml bottle is plenty.
- Do the mortises first, then the tenons. Put most of the glue in the upper half of the mortise. The tenon pushes it down. Never fill the mortise: the glue pocket is only {TWA['D']-TWA['L']:g} mm deep.
- Twin tenons need more brushing than single ones. Rehearse with an empty brush and a watch. If you need more time, have the helper coat the tenons while you do the mortises.
- **Open time 10 minutes. Everything closed and clamped after 20 minutes at the latest.** Warm or dry air makes this shorter. That is why every stage is rehearsed dry.
- The maker's sheet excludes structural load-bearing use. Furniture joints are a normal use of this type of glue, but it is one more reason to break the sample joints first.
- Clamp force about **{fl:.1f} kN per joint** (1.2 N/mm² on {S:g} x {S:g}). That is a firm hand turn. More force bends the rails and does not help.

## Step 1. Sort and mark

1. Lay out the parts as in sheet C95-03. Mark each ID in pencil on a tenon or inside a mortise.
2. Choose the best faces for the outside. Mark the outer faces with tape.
3. Check the pairs: P01 is not P02, P03 is not P04, P08 is not P09. Only P10 and P11 are the same.

## Step 2. Dry fit of each joint

1. **Measure first.** Thickness of each tenon and width of its mortise, with a caliper and a gauge pin. The clearance must be **0.05 to 0.15 for each tenon**. Only this measurement decides.
2. Push each pair of tenons in by hand, straight and **both at the same time**. It should go in by hand without force. Light resistance is good. For the last bit a few light taps are fine. If the pair slides out by itself, measure it again: a pair near 0.15 can do that and is still good. Tap on the outside of the leg, over a caul, exactly opposite the joint, never on the tenons at the far end of the rail. If the rail tilts, pull it out and start again: a tilted pair wedges and can split the thin rib between the mortises.
3. If only one tenon grips, the centre distance may be wrong. See the table at the end.
4. Close every joint. A 0.10 feeler gauge must not go in at the shoulder.

## Step 3. Dry fit of the side frames on the board G01

1. Left frame: P01, P03, P08, P10. **Outer face down**, P01 against the side fence, both feet against the foot fence.
2. Right frame: P02, P04, P09, P11. Outer face down, P04 against the side fence.
3. Clamp lightly and measure:

| Check | Nominal | Limit |
|---|---|---|
| Outside width at the feet and at the seat rail | {cp.SPAN+2*S:g} | ±0.2, and equal within 0.2 |
| Diagonal, foot corner of one leg to the {cp.H_LEG:g} mark on the other, both ways | {DIAG:.1f} | equal within 0.5 |
| Diagonal of the opening between stretcher and seat rail | {IDIAG:.1f} | equal within 0.4 |
| Top of the seat rail to the end of the front leg | 0 | flush within 0.1 |
| Feet against the fence | 0 | 0.05 feeler does not go in |

## Step 4. Glue the side frames (stage 1)

1. Left frame first. Wax the two twin dummy tenons G11. Push the one with the long, thin tongues into the open pair of mortises for P05 (in P03) and the one with the short tongues into the pair for P06 (in P01). They keep glue out.
2. Tape the faces beside the joints.
3. Glue in this order: P10 and P08 into P01, then P03 onto both. Push each pair of tenons in evenly, a little on every joint in turn. Lay the frame on the board and push both feet against the fence.
4. Two clamps, at {cp.STR_C:g} and {cp.H_LEG-S/2:g} from the foot fence, each with two cauls G08. Jaw tips on the board. Tighten both in turn. **The clamp at {cp.H_LEG-S/2:g} runs over the dummy tenons. Take the one with at least 85 mm reach here:** the dummies stand {grip:g} above the board and need {out_['J01']:g} and {out_['J03']:g} to come out.
5. Check the diagonals now. If they differ, set one clamp slightly at an angle, towards the longer diagonal, and check again.
6. Wipe the glue beads with a damp cloth.
7. **Pull the dummy tenons.** With 85 mm reach or more: pull them out under the clamp after about 30 minutes. With 60 mm reach this is not possible. Then wait 45 minutes, take off only the clamp at {cp.H_LEG-S/2:g}, pull the dummies, and put the clamp back at once. The other clamp stays on. Look into all four mortises: they must be clean.
8. Clamps off after 2 hours at the earliest. No load for 24 hours.
9. The same for the right frame. It needs no dummy tenons.

## Step 5. Prepare the seat and paint the hidden faces

**Which seat?** There are two versions of the seat P12, W (wedge) and E (even board). The customer chooses one before it is cut. Everything below is the same for both.

**Depth.** Check the bare wood against the moisture that was measured on the day of cutting:

{seat_table()}

Paint takes about {LESS} of each gap. That is already in the cut size. If your seat was cut to the painted size of the drawing ({g(D)} at 9 %), take {bom.CUT_LESS/2:g} off the front edge and {bom.CUT_LESS/2:g} off the rear edge.

**Length.** Measure P05 and P06 from shoulder to shoulder. Between its two end faces the seat must be 0 to 0.20 shorter than the smaller of the two, paint included. A longer seat holds the shoulders open.

1. **Round and sand first.** Round the four long arrises of the seat (R0.8) and the long arrises on the inner side of P05 and P06 (R{cp.ARRIS:g}), but not at the joint lines. Sand P150, then P180. Dampen the wood, let it dry, take off the raised fibres. Later nobody can reach the edges in the gap.
2. **Mask** all tenon cheeks and shoulders, the slots in the seat ends, and the middle 70 of each seat end. Those are glue faces. Paint in a joint costs strength and jams it: a tenon has only {cp.FIT_T:.2f} of clearance in total. Mask the seat top and the underside too, up to about 5 from the front and rear arris. Do not paint P08 and P09 now, and keep paint out of their slots: the outer loose tenons must slide there.
3. **Paint only what is hidden later**, and not thicker than {FILM} on any face. More uses up the gap that must be left in damp air.
   - the front and rear edge of the seat, with a strip of about 5 round the arris: {bom.GAP_COATS},
   - the inner faces of P05 and P06: the same,
   - the two seat ends beside the masked strip: one thin coat.
4. When the paint is hard, take the tape off. Rub the border of the painted strip on the seat flat with P320, so that no ridge shows later.
5. Glue the six loose tenons H01 into the **seat**. Each must stick out **{cp.DOM_RAIL:g}**, all six in line. Let them dry for 24 hours.
6. Rub a little paste wax on the free half of the **outer four** (D1, D3, D4, D6). They stay dry in the rails. Do not wax D2 and D5. Keep wax off every face that will be painted: paint does not hold on wax.

The seat top and the underside stay bare now. They get the same coats as the bars in step 10. So the pores are equally open everywhere.

## Step 6. Dry run of stage 2

1. Lay the left frame on two blocks of about 100 mm, inner face up.
2. Put in P05, P06, P07 and the seat. Lower the right frame onto all of them. Tap it down with the mallet over a caul.
3. Lift the chair upright and stand it in the closing jig (G05, G06). **All legs are plumb in the jig.** Tap the feet down until all four sit on the ears.
4. Set the clamps as in step 7 and take all measurements. The clamp in the middle does not fit straight up from below, because the stretchers are in the way. Push it in from the side between stretcher and seat rail, with its jaws lying flat, then turn it up. For the seat gaps put strips of card of the table value in front of the seat and behind it.
5. Take it apart and do it again with a watch. Start the glue only when you need **less than 8 minutes** from the first joint to the last clamp.

## Step 7. Close the chair (stage 2)

1. Helper ready, clamps opened to 460, cauls G07 and G08 laid out.
2. Glue the left ends: both mortises and both tenons at P05, P06 and P07, the middle slot in P08, and a strip of 70 mm in the middle of the left seat end. Put in the rails and the seat.
3. Glue the right ends in the same way. For that the right frame lies flat on the table, inner face up. Turn it over and lower it so that all six tenons of P05, P06 and P07 start together, then tap it closed evenly.
4. Stand the chair in the closing jig. Tap the feet onto the ears.
5. Clamps, all from left to right:
   - two on the long cauls G07, in line with P05 and P06 ({cp.H_LEG-S/2:g} above the left feet),
   - one in the middle of G07, light, until the seat faces are closed (put in from the side, see step 6),
   - one at P07, with two cauls G08.
   - No clamp at the feet. The jig holds them.
6. Measure at once, before the glue sets:

| Check | Nominal | Limit |
|---|---|---|
| All four feet on the ears of the jig | 0 | 0.10 feeler does not go in |
| P02 stands higher than P01 at the top | {H:.2f} | ±0.4 (jig {T['step']} plus the two post lengths) |
| Top of P09 above the top of P08 | {H:.2f} | ±0.3 |
| Clear span between the feet, front and rear | {cp.SPAN:g} | ±0.3 |
| Diagonals of the opening in the back, measured from behind (P06, P07, P01, P02), {cp.SPAN:g} x {BH:g} | {BDIAG:.1f} | equal within 0.5 |
| Gap between seat and front rail, and seat and rear rail | value from the table in step 5 | ±{GAP}, and equal within {GAP} |
| Seat top to the inner top arris of P08 and P09 | 0 | flush within 0.2 |
| Shoulders | 0 | 0.10 feeler does not go in |

7. Wipe the glue off with a damp cloth, on painted faces at once. Look under the seat too. Put clean paper or cork between the cauls and painted wood.
8. Leave the chair in the jig overnight. Then take the clamps off and lift the chair straight up out of the jig.

## Step 8. Check the feet and the lean

1. After 24 hours, put the chair on a flat surface (stone or glass worktop, or the back of G01 if a straightedge shows no gap over 0.2). It now leans **{cp.THETA:.1f}°** and stands on the lower right arris of each foot.
2. The contact lines of the left and right feet are {(cp.SPAN+S)/math.cos(TH):.1f} apart, the feet {cp.SPAN+2*S:g} deep.
3. Press on three feet. The gap under the fourth must be at most **{T['foot']} mm**.
4. Put the angle gauge G09 on the floor, with the sloping edge on the right face of a front leg. A gap of 0.5 at the top means 0.1°. Limit ±0.2°.
5. Heights at the inner edges of the seat: left {DV['seat_left'][1]*math.cos(TH)-S/2*math.sin(TH)+DV['A'][1]:.1f}, right {(DV['seat_right'][1])*math.cos(TH)-(S/2+cp.SPAN)*math.sin(TH)+DV['A'][1]:.1f}. Limit ±1.5.

## Step 9. Clean up

1. Scrape dried glue off. Under red paint a glue spot shows as a smooth patch without grain, under black stain it stays pale. Wipe the wood with a damp cloth: glue shows as light spots.
2. Level small steps at the joints with a sharp scraper or P150 on a block, then P180 along the grain (P220 for the black alternative). Take off no more than 0.1. Sand the seat top and the underside to P180 too, but do not sand through the painted strip at the front and rear edge.
3. Round the free edges to R{cp.ARRIS:g} by hand. **Stop at every joint line**, so that the joints stay closed lines. Feet and post ends also R{cp.ARRIS:g}.

## Step 10. Finish

**The order is {bom.RED}, {cp.FINISH['how']}.** Test the whole sequence on an offcut of the same boards first. If another colour was ordered, it replaces RAL 3020 everywhere in this guide. It is spray work: a painter with a spray booth does it best and can do the hidden faces of step 5 as well. No product and no painter in Germany was researched or priced.

**Red, open pores (the order)**
1. Choose one complete system for wood: a pigmented water-based lacquer in RAL 3020, satin, about 30 degrees gloss, and a clear satin lacquer from the same maker. Follow its data sheet for amounts, drying times and room temperature. That sheet comes before this list. A US product with all these properties is named in `shop_brief.pdf`.
2. **Do not fill the grain.** No grain filler and no thick primer. Several thin coats: the colour is opaque, the pores stay open and can be felt.
3. The wood is sanded to P150 or P180. Dampen it, let it dry, take off the raised fibres. Remove the dust. No wax, oil or silicone on the surface.
4. The hidden faces already have their colour (step 5). Rub them dull with P320 where they stay visible beside and under the seat, so that the next coat holds.
5. Put a strip of paper into each seat gap, so that no more paint gets in. Seat and rail stand side by side only over about 160 mm at the left end. Further right the underside of the seat lies above the rail and there is no gap. Then spray the whole chair as one piece, thinly, from all sides: bars, seat top and underside get the same number of coats. **One film covers all joint lines.**
6. Let it dry, sand lightly with P320, remove the dust, spray the next coat. Repeat until no wood shows through.
7. One thin clear satin coat over everything that you can see. **None in the seat gaps.**
8. Take the paper strips out before the last coat is hard. A strip of thin card, about 0.3 mm thick, must pass along both gaps, as far as seat and rail stand side by side. The seat must not stick to P05 or P06.
9. Let the paint cure as long as its data sheet says before you load, pack or cover the chair. Do not wrap fresh paint in plastic. Keep a closed bottle of at least 100 ml of the same paint for repairs.

A fine line in the paint along the left and right end of the seat can appear later. The seat moves there, and the paint does not. That is normal. A line at one of the {NJ} frame joints is not: see the protocol, part 6.

**Black stain and clear matt lacquer (alternative, the look of the original)**

FRAMA lists the black ash chair as stained black and lacquered. The exact products and the sheen are not published. Do the hidden faces in step 5 with stain and at most two thin coats of the clear lacquer. The lacquer also builds a film, so use the same cut size for the seat.

1. Dampen the wood, let it dry, take off the raised fibres with P220. Remove the dust.
2. Apply the black stain along the grain, evenly, and take off the excess. Let it dry overnight.
3. Lacquer: at least 15 °C, wood at 8 to 12 %. First thin coat along the grain. Can be sanded after about 2 hours.
4. Sand very lightly with P320 (the maker says 240, which can cut through black edges). Remove the dust. Second coat.
5. A third coat on the seat if needed, after drying overnight.
6. Put paper strips into the seat gaps for the last coats. If lacquer runs in, the seat sticks to the rails.

**Black hard-wax oil (easiest alternative, not the original type)**
1. It builds almost no film: the seat can be cut {bom.CUT_LESS:g} deeper than in the table. Final sanding P180, no finer than the maker allows. Apply thinly, wait, wipe everything off.
2. **Fire risk:** rags with oil can ignite by themselves. Put them in water or dry them flat outdoors, then throw them away.

## Step 11. Feet

Stick 1 mm black felt, 26 to 28 across, centred under each foot after the proof test. The chair stands on the lower edge of the foot, so a smaller pad does not touch the floor. Replace the pads when the edge comes through.

## Step 12. Test before anyone sits on it

Follow `prototype_protocol.pdf`, parts 3 to 5. Load it with dead weight first: blocks under the seat, a heavy box on the leaning side. Water only up to 50 kg, above that sandbags, tiles or weight plates.

**By calculation the chair fails the sideways stability test of EN 1022 on its lean side.** Seen from the front it tips to the right, which is the **left hand of the person sitting on it**.

## When something is off

| What you see | Limit | What to do |
|---|---|---|
| Tenon too tight | less than 0.05 clearance, or it needs hard blows | Sand the cheeks of both tenons evenly, 0.02 at a time. Never the shoulder. |
| Only one tenon of a pair goes in, or one is tight and one is loose | centre distance off by more than 0.05 | Mark the shiny spots after a dry fit and sand only those cheeks. If one tenon then has more than 0.15 clearance, treat it as loose. Tell the shop: the whole batch may have the same error. |
| Tenon loose | measured clearance above 0.15 | Glue a strip of ash veneer on one cheek, let it dry, trim to {TWA['T']-cp.FIT_T:.2f} (J01 and J07: {TWC['T']-cp.FIT_T:.2f}). Do not fill with wood glue. Above 0.2 without veneer: slow epoxy. |
| Dummy tenon does not come out | after 45 minutes | Rock it gently along the leg, where the tongues have 1 mm of play, and pull straight. Next time use more wax. |
| Shoulder open on one side | over 0.10 | Shoulder not square or dirt in the corner. Pare the high side with a chisel. Do not close it by force. |
| Shoulder open all round | over 0.10 | Tenon touches the bottom. Shorten the tenon by 0.5 or clean the mortise. |
| Diagonals of a side frame differ | over 0.5, in the opening over 0.4 | Loosen the clamps, push the feet against the fence, clamp again. After drying: over 1.0 means a new frame, because the feet will rock. |
| Seat does not go in or the shoulders of P05 stay open | seat longer than the rails | Measure the shoulder length of P05 and P06. Plane one seat end by the excess at its own angle ({TILT['W']} on version W, {TILT['E']} on version E). Keep it 0 to 0.20 shorter than the rails, paint included. |
| Seat gap uneven | front and rear differ by more than {GAP} | Move the seat before the middle clamp is tight. The middle tenon has little play: check its slot. |
| Wood above an open mortise, or the rib between two mortises, splits | any crack | Stop. Run thin glue into the crack, clamp for a day, test with a dry tenon. A piece that broke out means a new leg. |
| Glue forms a skin before closing | open time over | Take everything apart at once, wash all joints with warm water, let them dry for a day. |
| Fourth foot in the air | over {T['foot']} | Up to 0.8: sand the two feet of the longer diagonal on P120 paper on the flat surface, keeping the foot face square to the leg. More: find the cause first. |
| Lean wrong | over ±0.2° | Before drying: a foot is not on its ear. After drying it cannot be corrected. Up to 0.5° it still works; repeat the stability check. |
| Paint film cracks at a frame joint | any line you can feel | The joint moves. Do not paint over it. Stop using the chair and follow the protocol, part 6. |
| Paint chipped on an edge | visible | Sand locally with P320, touch up with the kept paint. |
| Smooth or pale spots under the finish | visible | Glue. Scrape, sand locally, paint again. Under black: sand with P220 and stain again before the lacquer. |
| Paint closes a seat gap | card of 0.3 does not pass | Cut the film with a thin blade along the gap before it is hard. If the gap itself is too small, see the next line. |
| Seat touches a rail in damp summer air | gap 0 | Wait for dry weather. If it presses hard, plane 0.5 off the front edge and paint that edge again. Never screw or glue the seat to the front or rear rail. |
"""

def types_table():
    t = '| Type | Joints | Tenons T x H x L | Mortises W x H x D | Centre distance | Rib / slot | Wood outer / inner side | Cutter |\n|---|---|---|---|---|---|---|---|\n'
    for k in JTY:
        q = [v for v in JT.values() if v['joint_type'] == k]; a = q[0]; t += f"| {k} | {' '.join(v['joint'] for v in q)} | 2 x ({g(a['tenon_thickness'])} x {g(a['tenon_height'])} x {g(a['tenon_length'])}) | 2 x ({g(a['mortise_width'])} x {g(a['mortise_height'])} x {g(a['mortise_depth'])}) | {g(a['centre_distance'])} {T['pair']} | {g(a['rib_between_mortises'])} / {g(a['slot_between_tenons'])} | {g(a['wall_outer'])} / {g(a['wall_inner'])} | {g(a['cutter_mm'])} mm |\n"
    return t+'\nA normal joint, B open leg end (7 mm of wood above), CA and CB long pair at a shared left-hand corner (2 mm off centre, towards the outer face), KA and KB short pair at the same corner. CB and KB lie at an open leg end.'
def parts():
    R = {p: ct.features(p) for p in ex.PARTS+['H01']}; B = {r['part_id']: r for r in bom.rows()}; f = lambda r, k: float(r[k]) if r[k] != '' else 0.; out = []; J = {j['id']: j for j in cp.joints()}; sg = ct.seat_angles()
    out.append(f"""# Part specifications

One section per part. Left and right as seen from the front. Sizes in mm. The numbers come from the parametric CAD model.

**Coordinates.** The numbers use the machining zero point of each part, the same as in the STEP files, `cnc_tables.xlsx` and the drawings.
- Posts and legs: X = 0 at the foot, up along the grain. Y = 0 and Z = 0 are the two outer faces.
- Rails: look at the inner face with the top up. X = 0 is the **shoulder** on your left hand. Y = 0 outer face, Z = 0 top face, Z counts down.
- Seat: X to the right along the grain. The slots are given from the middle of the seat depth, see P12.

**Seat P12: choose first.** There are two versions, W ({bom.SEAT_NAME['W'][3:]}) and E ({bom.SEAT_NAME['E'][3:]}). Only one is made. No seat may be cut before the customer has chosen. All other parts, all joints and all slots in the side rails are the same for both.

**Twin tenons.** Every frame joint has two thin tenons side by side and two mortises. In the tables, a and b are the two members of a pair; a lies nearer to the outer face of the chair. All six types are drawn on sheet C95-18.

{types_table()}

**Same for all ash parts**

| Item | Value |
|---|---|
| Material | American white ash (Fraxinus americana), usually at 6 to 8 % wood moisture, or European ash (Fraxinus excelsior), 8 to 9 %. Equal substitutes. One kind for the whole chair, kiln-dried, sound, no knots within 40 of a joint |
| Section of the members | {S:.2f} {T['section']}, {T['section_match']} |
| Mortises, two per joint | width 6.00 or 5.00 {T['m_w']} each, length {T['m_l']}, depth {T['m_d']}, ends R3 or R2.5, position along the leg {T['m_pos']}, distance from the reference face {T['m_face']} |
| Tenons, two per joint | thickness 5.90 or 4.90 {T['t_t']} each, height {T['t_w']}, length {T['t_l']}, ends R2.95 or R2.45, or a chamfer of {ct.tenon_chamfer(5.9):g} or {ct.tenon_chamfer(4.9):g} x 45°, tips 0.8 x 45° |
| Centre distance of a pair | 12.00 or 9.00 {T['pair']}, on the mortises and on the tenons |
| Clearance | {cp.FIT_T:.2f} in total for each tenon in thickness. **Accept from 0.05 to 0.15, measured.** {cp.FIT_H:.2f} in height; the jigs need this play |
| Slot between two tenons | saw or mill it from the end of the rail, along its length, so that the bottom is flat into the corners. Cut from the side it needs square corners at the bottom, or the shoulder stays open |
| Mortise cutters | 6 mm and 5 mm upcut spiral, cutting length at least {ct.CLEN:g}; ramp in, depth steps of at most half the diameter, clear the chips after each step (starting values) |
| Shoulders, foot ends | square within {T['square']} |
| General tolerance | ISO 2768-m |
| Surface as delivered | planed and sanded P150, arrises sharp, no filler, no glue marks, raw |
| Surface before painting | P150 to P180 along the grain, raised fibres taken off, free arrises R{cp.ARRIS:g}, sharp at the joint lines |
| Finish ordered | {bom.RED}, {cp.FINISH['how']}. About 30 degrees gloss. Sand P320 between the coats. If the order names another colour, that colour replaces RAL 3020 |
| Order of painting | 1. Round and sand the edges that end up in the seat gap. 2. Before gluing paint only what is hidden later: front and rear edge of the seat with a strip of about 5 round the arris, and the inner faces of P05 and P06, with {bom.GAP_COATS}, not thicker than {FILM} per face; the two seat ends with one thin coat. 3. Glue the chair. 4. Spray bars, seat top and underside together, so that all get the same coats and one film covers all joint lines |
| Keep free of paint while the joints are open | tenon cheeks, shoulders, mortises, seat slots, the middle 70 of the seat ends, the {cp.DOM_W+cp.DOM_SLOT_EXTRA:g} long slots in P08 and P09, seat top and underside |
| Alternative finish | {bom.BLACK_LINE}; or black hard-wax oil |
| Marking | part ID in pencil on a tenon or inside a mortise |

Why the tolerances are as they are: the joint is tight in the tenon thickness and in the centre distance of the pair, because the glue lines carry the load there. It is loose in the tenon height and depth, because there the jigs must be able to set the position of the feet. Calculated for hand assembly in the jigs, the fourth foot is off by less than 0.30 in about 98 % of cases (sheet Tolerances in `cnc_tables.xlsx`, a calculation, not a measurement).
""")
    for p in ex.PARTS+['H01']:
        b = B[p]; d = ex.datum(p); rs = R[p]; al = p <= 'P04'
        if p == 'P11': continue
        en, dt_ = {'P10': ('Low stretchers, left and right (identical)', 'Stege unten links und rechts'), 'P12': ('Seat, version W or E', 'Sitzplatte, Fassung W oder E')}.get(p, (b['name'], b['benennung']))
        t = f"## {p}{' and P11' if p == 'P10' else ''}  {en}\n\n*{dt_}*\n\n| Item | Value |\n|---|---|\n| Quantity | {2 if p == 'P10' else b['qty']} |\n"
        if p == 'H01': out.append(t+f"| Material | beech, bought: Domino 8 x 40 |\n| Size | {b['finished_mm']}, ends round |\n| Fit | slot {cp.DOM_T:g} {T['slot_w']} wide. Measure the real width of the bought tenons first. The drawings assume {cp.DOM_W:g}. |\n| Position | {cp.DOM_SEAT:g} in the seat, {cp.DOM_RAIL:g} in the side rail |\n| Glue | D2, D5 (middle): both ends. D1, D3, D4, D6: only in the seat, waxed and dry in the rail |\n"); continue
        t += f"| Finished size | {b['finished_mm'].replace('(', '(' )} |\n| Rough size | {b['rough_mm']} |\n| Grain | {b['grain']} |\n| Mass | {b['mass_kg']*1000:.0f} g at 690 kg/m³ |\n| Drawing, CAD file, outline | {b['drawing']}{'; version E: C95-14E' if p == 'P12' else ''}. `{b['step']}`{' (version W)' if p == 'P12' else ''}. `dxf/{p}.dxf`{', version E: `dxf/'+ex.ALT_FILE+'.dxf`' if p == 'P12' else ''} |\n"
        if p != 'P12': t += f"| Reference faces | Y = 0: {d['faceY0']} face. Z = 0: {d['faceZ0']} face. X = 0: {d['endX0']}{' end' if al else ' shoulder'} |\n| Angles | all 90° |\n| Length tolerance | {T['post_len'] if al else 'shoulder to shoulder '+T['shoulder']+', '+T['shoulder_match']} |\n"
        else:
            w, e_ = SF['W'], SF['E']; sl = {q['id']: q for q in cp.dominos()}; at = lambda z: 'in the middle' if z == 0 else f"{abs(z):g} {'in front of' if z > 0 else 'behind'} the middle"
            t += f"| Boards | 2 or 3 wide flat-sawn boards, arched figure on top, edge glued, no strip panel |\n| Tolerances | thickness {T['seat_thk']}, angles {T['seat_ang']}, depth {T['seat_dep']} against the table below |\n| Length between the end faces, square to them | **{SEAT_LEN}** (nominal {cp.SPAN:.2f}) |\n| Depth | {D:g} is the painted size. Cut the bare wood by the table below |\n| Edges | the four long arrises R0.8, before any painting. End arrises stay sharp: they meet the side rails flush |\n| Painting before the chair is closed | front and rear edge with a strip of about 5 round the arris; seat ends one thin coat, middle 70 bare; top and underside masked |\n\n"
            t += f"**The two versions**\n\n| | W, wedge | E, even board |\n|---|---|---|\n| Which source shows it | the manufacturer's 3D file | close to the manufacturer's product photos, where the board measures about 27.5 to 28 |\n| Length over all, along the grain | {w['length']:.1f} | {e_['length']:.1f} |\n| Thickness | {w['thin']:.2f} at the left arris, {w['thick']:.2f} at the right | {e_['thick']:.2f} everywhere |\n| End cuts, blade tilt from square, both ends parallel | {w['tilt']:.2f}° | {e_['tilt']:.2f}° |\n| Top face against the bottom face | {DV['seat_top_vs_floor_deg']:.3f}°, rising to the right | parallel |\n| Inside angles bottom left, bottom right | {sg['bottom_left']:.2f}°, {sg['bottom_right']:.2f}° | {90+e_['tilt']*(1 if sg['bottom_left'] > 90 else -1):.2f}°, {90-e_['tilt']*(1 if sg['bottom_left'] > 90 else -1):.2f}° |\n| In the chair | underside level, top flush with both side rails | top flush with both side rails, underside parallel to the top |\n| Drawing | sheet C95-14 | sheet C95-14E |\n| CAD and cutting table | `cad/parts/P12.step`, sheet P12 in `cnc_tables.xlsx` | `cad/options/{ex.ALT_FILE}.step`, `cnc/options/{ex.ALT_FILE}.csv` |\n\nSaw: bottom face on the table, do not turn the seat round between the two end cuts.\n\n**Slots for the loose tenons, the same in both versions**\n\n| Slot | Loose tenon | Seat end | From the middle of the seat depth | Height | Long x wide x deep |\n|---|---|---|---|---|---|\n"
            t += ''.join(f"| S{k[1:]} | {k} | {'left' if q['into_seat'] > 0 else 'right'} | {at(q['z'])} | centre {cp.DOM_DOWN:g} below the top arris, measured on the end face | {cp.DOM_W:g} x {cp.DOM_T:g} x {cp.DOM_SEAT+1:g} |\n" for k, q in sl.items())+f"\nCut the slots square to the end face. Never measure them from the front edge: that is right only if the seat is exactly {D:g} deep.\n\n{SEAT_RULE}\n\n{seat_table()}\n"
        m = [r for r in rs if r['type'] in ('MORTISE', 'SLOT', 'TENON')] if p != 'P12' else []
        if m:
            t += '\n| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n'
            done = set()
            for r in m:
                if r['pair'] and r['pair'] in done: continue
                q = [w for w in m if r['pair'] and w['pair'] == r['pair']] or [r]; done.add(r['pair']); xyz = [g(f(r, k)) if len({f(w, k) for w in q}) == 1 else ' and '.join(g(f(w, k)) for w in q) for k in 'XYZ']; two = len(q) == 2
                t += f"| {r['pair']+' a, b' if two else r['feature']} {'two '+r['type'].lower()+'s' if two else r['type'].lower()} | {r['joint']} | {r['joint_type']} | {r['face']} | {' | '.join(xyz)} | {'each ' if two else ''}{g(f(r,'long'))} x {g(f(r,'width'))} x {g(f(r,'depth'))} | {('rib ' if r['type'] == 'MORTISE' else 'slot ')+g(r['between'])+', centres '+g(r['centre_distance'])+' '+T['pair'] if two else ''} | {g(r['wall_outer'])+' / '+g(r['wall_inner']) if two else ''} | {r['mates_with'][:-1] if two else r['mates_with']} | {r['note'].split('; instead')[0]} |\n"
        if p == 'P10': t += '\nThe table shows P10. P11 is the same piece: T1 is joint J13 in P02, T2 is joint J14 in P04.\n'
        out.append(t)
    out.append('## Use\n\n'+PRIVATE+'\n'); return '\n'.join(out)

def mort_pos(p): return f"{p}: "+', '.join(g(x) for x in sorted({r['X'] for r in ct.features(p) if r['type'] == 'MORTISE'}))
def joint_place(i):
    j = next(j for j in cp.joints() if j['id'] == i); return f"{i} ({j['rail']} into {j['post']})"
def outcome_rows(cell=lambda Nm: f"{Nm:g} N·m ({KG(Nm):.1f} kg)"):
    "the three outcomes for every sample type: (name, [text per type]). The names come from fea/summary.json and are the same in every file"
    Q = samples()
    return [(f'**{OUTCOMES[0]}**', [f"mean {cell(q['go'])} or more, and none below {cell(q['low'])}" for q in Q]),
            (f'**{OUTCOMES[1]}**', [f"mean from {cell(q['stop'])} up to {cell(q['go'])}, or one sample below {cell(q['low'])}" for q in Q]),
            (f'**{OUTCOMES[2]}**', [f"mean below {cell(q['stop'])}" for q in Q])]
def outcome_table(first, heads, cell=None):
    R = outcome_rows(cell) if cell else outcome_rows(); return '| '+first+' | '+' | '.join(heads)+' |\n|---'+'|---'*len(heads)+'|\n'+'\n'.join('| '+a+' | '+' | '.join(b)+' |' for a, b in R)
def sample_text():
    """part 2 of the protocol: limits read from fea/summary.json"""
    Q = samples(); head = lambda a, b: '| '+a+' | '+' | '.join(b)+' |\n|---'+'|---'*len(b)+'|\n'
    org = [('Highest calculated bending moment in a laboratory test', [f"**{q['demand']:g} N·m** ({q['source']})" for q in Q]), ('Mean needed for the first outcome', [f"{q['go']:g} N·m, a reserve of about {100*(q['go']/q['demand']-1):.0f} % over the moment above" for q in Q]),
           ('Lowest single sample', [f"{q['low']:g} N·m, {100*q['low']/q['demand']:.0f} % of that moment. A lower one shows a gluing mistake" for q in Q]), ('"Do not build" below', [f"{q['stop']:g} N·m: the average joint would not even carry the calculated moment" for q in Q]), ('Mean that the joint model expects', [f"about {q['expected']:g} N·m (calc)" for q in Q])]
    if all(q['second'] for q in Q): org.insert(1, ('The same by our second, simpler model of the chair (beams)', [f"{q['second']:g} N·m"+(', so the reserve is small there' if q['go'] < 1.1*q['second'] else '') for q in Q]))
    if any(q['sit'] for q in Q): org.append(('For comparison: a person of 110 kg who sits down and leans back off centre', [f"up to {q['sit']:g} N·m (calc)" if q['sit'] else '' for q in Q]))
    if any(q['all_eq'] for q in Q): org.append(('Bending, twist, pull and shear together, as one equal bending moment', [f"{q['all_eq']:g} N·m ({q['all_from']})" if q['all_eq'] else '' for q in Q]))
    if all(q['full'] for q in Q): org.append(('Mean that would be needed to pass all calculated tests of EN 12520', [f"about {q['full']:g} N·m" for q in Q]))
    bad = [(c, c.get('combined_worst_joint') or c['worst_joint'], max(c['use_percent'], c.get('combined_worst_use_percent') or 0)) for c in SUM.get('cases', []) if c['id'][0] == 'S']; bad = [b for b in bad if b[2] >= 100]
    crit = ''.join(f"\n\n**Over 100 %.** In test {c['id']} ({CASE.get(c['id'], c.get('plain_name', ''))}) the joint {joint_place(j)} uses {u:g} % of its mean strength by calculation. So even the first outcome does not show that the chair passes this laboratory test." for c, j, u in bad)
    over = ''.join(f"\n\n**Note on {q['id']}.** With all end forces together this joint is used like {q['all_eq']:g} N·m of pure bending. That is more than the mean needed for the first outcome. It is the second reason why these samples do not show that the chair passes the laboratory test." for q in Q if q['all_eq'] and q['all_eq'] > q['go'])
    rest = [k for k in JTY if k not in {q['type'] for q in Q}]
    return f"""**The limits.** Moment, and in brackets the mass that hangs 300 mm from the shoulder.

{outcome_table('Outcome', [f"{q['id']}, type {q['type']} ({q['pieces']})" for q in Q])}

{outcome_note()}

The worst of the {NUM[len(Q)]} joints counts for the chair.

| Outcome | What you may do |
|---|---|
| {OUTCOMES[0].split(':')[0]} | Glue the chair. Do parts 3, 4 and 5 with all steps up to 130 kg before anyone sits on it. "Normal careful sitting" means: sit down gently, in the middle, no tilting, no dropping onto the seat. |
| {OUTCOMES[1].split(':')[0]} | Better: improve the fit or the gluing and break three new samples of that joint. If the chair is built all the same, it is only for one calm adult who sits in the middle with both feet on the floor. No tilting, no leaning hard against the back, no pushing sideways, no dropping onto the seat. Loading in part 4 A stops at 100 kg. Tell everybody who may use the chair. |
| {OUTCOMES[2]} | Do not glue the chair. Find the cause first (clearance, centre distance, amount of glue, open time, shoulder), then break {nsamples()} new samples. If the result stays the same, the joint must be changed. |

**Where the limits come from.**

{head('', [f"{q['id']}, type {q['type']}" for q in Q])}{chr(10).join('| '+a+' | '+' | '.join(b)+' |' for a, b in org)}

The load side is a calculation of the whole chair in the static tests of EN 1728. The strength side is a joint model calibrated on 57 published tests. For twin tenons it gave more than the only published twin tests that were found, so only 0.80 of its value is used. All tests used for the model have longer tenons than the 9 mm at J03, so its value is the least certain. Nobody has tested these exact joints. **Your samples decide, not the calculation.**

The rule: the mean of three samples must be at least 1.15 times the highest calculated moment, and no sample below 0.90 times. A mean below that moment means "do not build". It is our own rule, not from a standard. The limits come from our own calculation of the chair{'. **They are still preliminary**: check for a newer version of this document before you test' if PRELIM else ''}.

Three samples per joint are few. If one sample is less than half as strong as the other two, treat the result as "do not build" until you know why (our own rule). The other joint types ({', '.join(rest)}) are not broken on their own. For them everything rests on the calculation and on the same careful cutting and gluing.{crit}{over}"""
def protocol():
    block = SEAT_LOW-20; BL = back_limit(); SL = side_limit(); Q = samples(); WJ = [m.group(0) for q in Q for m in [re.search(r'J\d\d', q['source'])] if m]; WJ = list(dict.fromkeys(WJ+[q['id'] for q in Q]))
    lean_ok = 60; kg_max = max(KG(q['expected']) for q in Q); two = [q for q in Q if q['stub']]
    return f"""# Prototype protocol

Tests for the first chair, from the sample joint to the yearly check. Left and right as seen from the front. Sizes in mm.

**Two routes.** If one company in the USA builds the chair, that company does parts 1 and 2 and sends you the results. You do the short version of the rest: `receiving_check.pdf`. If you build at home, do everything here yourself.

> **This is not a certification.** These are simple checks for one private chair. They do not replace a test to EN 12520, EN 1728 or EN 1022 in a laboratory, and passing them gives no right to claim any standard.

> **Known weakness: sideways stability.** The calculation says that the chair **fails** EN 1022 on its lean side. With 600 N at the prescribed point, {60} mm inside the outer face of the frame, the moment towards tipping is **{-SIDE['net_Nm']:.1f} N·m larger** than the moment that holds the chair. The front corner on that side also fails, by {-CORN['net_Nm']:.1f} N·m. Stronger joints do not change this. It comes from the shape of the chair.
> Seen from the front the chair leans to the right. **For the person sitting on it, that is the left-hand side.**

Numbers marked (calc) are calculated and not measured. Fill in the measured values.

## 1. Incoming inspection

Let the parts rest for a week in the room where you will glue. Reject or rework a part that is outside the limits.

| Check | Tool | Limit | Result |
|---|---|---|---|
| Wood moisture, 3 places per board, **on the day of cutting** | moisture meter | American white ash usually 6 to 8 %, European ash 8 to 9 %. 6 to 10 % is usable if the seat depth follows the table below | |
| Section of all 11 members, at both ends and in the middle | caliper | {S:.2f} {T['section']}, {T['section_match']} | |
| Rails, shoulder to shoulder | caliper or stop | {cp.SPAN:.2f} {T['shoulder']}, {T['shoulder_match']} | |
| Posts and legs, length | steel rule | {cp.H_POST:g} and {cp.H_LEG:g} {T['post_len']}. A difference shows only at the top. If the chair rocks, look at the mortise positions in the next line and at the jigs | |
| Mortise positions from the foot, P01 and P02 | caliper | {mort_pos('P01')}. {mort_pos('P02')}. All {T['m_pos']} | |
| Thickness of each tenon, width of each mortise | caliper, gauge pin | 5.90 {T['t_t']} in 6.00 {T['m_w']}; J01 and J07: 4.90 in 5.00. **Accept a clearance from 0.05 to 0.15 for each tenon.** How it feels by hand is only a hint | |
| Centre distance of each pair, tenons and mortises | caliper: outside of both tenons minus one thickness; mortises with two gauge pins | 12.00 {T['pair']}; J01 and J07: 9.00 {T['pair']} | |
| Rib between two mortises, 7 mm of wood at the open ends | eye, lamp | no crack, no piece broken out | |
| Shoulders and foot ends | square, feeler gauge | 0.05 over {S:g} | |
| Straightness of members | straightedge | 0.3 over the length | |
| Seat version | eye, caliper | as ordered. W, wedge: {SF['W']['thin']:.1f} thick on the left, {SF['W']['thick']:.1f} on the right. E, even board: {SF['E']['thick']:.1f} | |
| Seat length between the end faces, square to them | caliper | {SEAT_LEN} | |
| Seat end angle | angle rule | W: {SF['W']['tilt']:.1f}°, E: {SF['E']['tilt']:.1f}°, {T['seat_ang']} | |
| Slots in the seat ends | caliper, from the middle of the seat depth | 0 and {abs(cp.DOM_Z[0]):g} in front and behind, ±0.2 | |
| Seat depth, bare wood | caliper | table below, {T['seat_dep']} | |
| Wood | eye | straight grain in the members, no knots or cracks at the joints, seat with arched figure from 2 or 3 boards | |

{SEAT_RULE}

{seat_table()}

## 2. Sample joints: break them before you glue the chair

No published test uses {S:g} x {S:g} ash with this joint. The strength is an estimate until you break samples.

**Samples.** {nsamples().capitalize()} joints from the test pieces on sheets C95-19 and C95-20, three of each kind. Same boards, same cutters, same set-up, same glue, same fit and **the same hands** as the chair: whoever glues the chair glues the samples. If a shop builds the chair, the shop glues them, breaks them and reports. No paint on the samples.

| Sample | Type | Pieces | What it stands for |
|---|---|---|---|
{chr(10).join(f"| {q['id']}-a, b, c | {q['type']}, two {q['size']} | {q['pieces']} | {q['stands']} |" for q in Q)}

**You need:** a bench vice, a strong bucket of about 20 litres, dry sand or weight plates, a cord, scales, a ruler, a marker, eye protection. A household bucket of 10 litres holds only 10 kg of water. J09 should carry about {kg_max:.0f} kg.

**Gluing, in two stages for {' and '.join(q['id'] for q in two)}**

1. Coat all eight cheeks and the rounded edges of the tenons. Write down how the pair went in and the clearance of **both** tenons.
2. {'. '.join(f"{q['id']}: first glue the short stub {q['stub']} into {q['leg']}" for q in two)}. Put the waxed dummy tenon G11 into the open mortises, exactly as in the chair, and pull it out as in step 4 of the assembly guide.
3. A day later glue the long rail {' and '.join(f"{q['rail']} into {q['leg']}" for q in two)}. The stubs belong there: their mortises weaken the leg piece, and the calculation includes them.
4. J09 needs one stage: {next(q['rail'] for q in Q if q['id'] == 'J09')} into {next(q['leg'] for q in Q if q['id'] == 'J09')}.
5. Let all samples dry for **7 days** after the last gluing.

**Set-up.** Clamp the leg piece upright in the vice, joint free, the long rail pointing sideways. Only the plain lower part of the leg piece is in the vice. For J01 the **open leg end points up**. Under the bucket the rail end drops: the tenon tips lift and press against the thin {COVER:g} mm cover, which is the weak side. For J03 the post goes on above and below the joint, and the stub points at you (picture on sheet C95-20). Hang the bucket on the rail **300 from the shoulder**. Bucket bottom at most 50 above the floor. Eye protection on, feet away from the bucket, no one else within 2 m.

**Loading.** Add sand, water or plates slowly, 10 seconds per step. Steps of 1 kg at the start. From half of the expected weight on use steps of 0.5 kg for J09 and J01 and 0.25 kg for J03, because its limits lie close together. When the bucket is full, change to sand or weight plates. Weigh bucket, cord and content at the end. Moment in N·m = mass in kg x 9.81 x 0.30.

{sample_text()}

**Read the break.** Wood torn out or the tenon broken: glue is good. Smooth glue surface: glue too old, too little, or fit too loose. The {COVER:g} mm cover above the J01 mortises split off, or the rib between the two mortises broke out: note it and compare the moment with the limits. Only one of the two tenons shows torn wood and the other is smooth: the centre distance was off or one tenon had no glue.

| Sample | Clearance of tenon a / b, mm | Mass at break, kg | Moment, N·m | Type of break |
|---|---|---|---|---|
{chr(10).join(f"| {q['id']}-{c} | | | | |" for q in Q for c in 'abc')}

## 3. Finished chair, before loading

At least 7 days after the last glue-up. The paint must be cured as long as its data sheet says.

| Check | Limit | Result |
|---|---|---|
| Shoulders of all {NJ} joints | 0.10 feeler does not go in | |
| Rocking of the fourth foot | at most {T['foot']} | |
| Lean of a front leg, gauge G09 | {cp.THETA:.1f}° ±0.2° | |
| Height difference P02 to P01, along the legs | {H:.1f} ±0.5 | |
| Seat gap front and rear | value from the table in part 1 (gap after painting) ±{GAP} if the wood still has the moisture of the cutting day; front and rear equal within {GAP} | |
| Seat free of the rails | a card of 0.3 passes along both gaps, as far as seat and rail stand side by side (about 160 at the left end), no paint bridge | |
| Paint at the joint lines | one closed film, no crack | |
| Sound when tapped with a knuckle at each joint | same clear sound, no rattle | |
| Mass | about {STA['mass_kg']:.1f} kg | |

## 4. Proof loading in steps

Nobody sits on the chair before this part is passed.

**Safety**
- **Dead weight only, never a person.** Water canisters or bags only up to 50 kg. Above that use sandbags, tiles or weight plates: 100 kg of water would stand about {100/1000/(cp.SPAN*D*1e-6)*100:.0f} cm high on this seat, and that is not safe.
- Clear space of 2 m around the chair, no children or animals. One person loads, one watches from the side **away** from the lean.
- **Catch blocks:** two stable stacks of wood under the seat, {block:.0f} high, so that the seat can drop at most 20.
- **Side support:** a heavy box or bench on the leaning side (right, seen from the front), 20 away from P02 and P04 at seat height. It should not be higher than the seat, because the posts lean over it. It catches the chair if it tips.
- Wood stops of at most 12 high at the feet, so that the chair cannot slide.
- Put a round or square plywood pad of about 200 with foam in the middle of the seat, and stack the load on it. Keep the middle of the load within 20 of the middle of the seat.
- Eye protection. Never put your hands or head under the seat.
- Stop at once at any crack or at a sound that comes back. Unload, do not push on.

**A. Seat, vertical**

| Step | Load, kg | Hold | Seat height left / right, mm | Sound, gap, crack |
|---|---|---|---|---|
| 0 | 0 | - | | |
| 1 | 25 | 1 min | | |
| 2 | 50 | 1 min | | |
| 3 | 75, from here on no water | 1 min | | |
| 4 | 100. **Stop here if the samples gave "{OUTCOMES[1].split(':')[0]}"** | 5 min | | |
| 5 | 115 | 5 min | | |
| 6 | 130, only if the samples gave "{OUTCOMES[0].split(':')[0]}" | 10 min | | |
| 7 | 0 | 30 min rest | | |

130 kg is 1275 N, close to the 1300 N of the static seat test in EN 12520 and EN 1728. The standard is made for users up to 110 kg.

**B. Back, horizontal.** 100 kg in the middle of the seat, stops behind the rear feet. Pull P07 backwards in the middle with a strap and a luggage scale: 100, 175, 250 N (10, 18, 25 kg on the scale). Hold each for 10 seconds, five times at 250 N. Stand to the side, not behind the chair. The front feet lift at about {BL:.0f} N (calc), so do not go higher. A laboratory would load the back harder with more weight on the seat; this test does not reach that level.

**C. Sideways.** 100 kg in the middle of the seat, stops at the two feet on the side you pull towards. Put the strap round the front and the rear leg just below the seat rail and pull in the middle between them, first away from the lean, then towards it: 50, 100, 150, 200 N. Towards the lean, use two boxes as side support and let the strap run out between them. Towards the lean the far feet lift at about {SL:.0f} N (calc). Stop as soon as a foot lifts. The side support stays in place.

**D. Repeat.** 100 kg on the seat, on and off, 50 times. Then measure again.

**Pass if all of these are true**
- No crack, no broken wood, no sound that comes back.
- After 30 minutes without load the seat height differs by at most 1.0 from step 0.
- No shoulder takes a 0.10 feeler gauge.
- Rocking of the fourth foot still at most {T['foot']}, lean still within ±0.2°.
- The seat still moves freely in its front and rear gap.

EN 12520 gives no limit for movement under load. The 1.0 is our own limit. If a point fails, the chair is not used. Find the cause, repair, and start again at step 0.

## 5. Stability check, both sides

Only after part 4. Side support and stops stay in place. No person on the chair.

| Check | Expected (calc) | Measured |
|---|---|---|
| Empty chair, pull sideways at seat height towards the lean until the far feet lift | {TIPF:.0f} N ({TIPF/9.81:.1f} kg on a luggage scale) | |
| Empty chair, tilt towards the lean by hand until it balances | {TIPA:.0f}° from its normal position | |
| 60 kg on the seat, moved from the middle towards the lean in steps of 20 | far feet lift at about {LIM:.0f} to {STA['person60_shift_mm'][0]:.0f}; with soft floor and flexing frame from about {REAL:.0f} | stop at 100 |
| The same away from the lean | does not tip on the seat | stop at 150 |
| 60 kg at the EN 1022 point, {60} inside the outer frame face on the lean side | **tips (fails)**: {-SIDE['net_Nm']:.1f} N·m short | do not repeat with a person |
| Rear, 60 kg on the seat, pull P07 back | front feet lift at about {(E22['Rearwards (7.3.6)']['restoring_Nm'])*1000/E22['_geom']['rail_mid']:.0f} N | |

**What this means in use**
- Sit in the middle. The body's centre of mass must stay within **{lean_ok} of the middle of the seat** towards the leaning side (the sitter's left). The limit is at {REAL:.0f} to {LIM:.0f} (calc).
- Do not sit on the left edge, do not lean out to the left, for example to pick something up from the floor, and do not turn sideways to that side.
- Do not stand or kneel on the chair. Do not tip it back.
- Not for children or for people who need the chair for support when they stand up.
- Put it on a flat, hard floor. A thick carpet makes it tip earlier.
- Tell guests, or keep the chair for show if that is not practical.

If the measured values are more than 20 % lower than expected, do not use the chair until the cause is found.

## 6. Checks during use

| When | What |
|---|---|
| After 1 week, 1 month and 3 months, then every 6 months | Feeler gauge 0.10 at all shoulders. Rocking. Lean. Look for cracks at the open ends of P03, P04 and P01 and at the joints {', '.join(joint_place(j) for j in WJ)}. **A crack in the paint at a frame joint means that the joint moves.** Tap test. |
| Winter and summer | Seat gap: in dry winter air about {bom.gap_dry(EU):.1f} with European ash and {bom.gap_dry(US):.1f} with American white ash, about {cp.GAP_MIN:g} in damp summer air (calc). It must never be closed by force. |
| Every 6 months | Felt pads. Replace them when the wood shows. |
| After a fall, a move or a load over 110 kg | everything above, and part 4 A up to 100 kg again |

**Take the chair out of use at once if:** a shoulder opens, a joint moves or creaks again and again, wood cracks at a joint, the rocking grows by more than 0.5, or the lean changes by more than 0.3°. Glued joints fail without much warning. Do not run glue into an open shoulder and carry on. Do not cover a crack at a joint with new paint.

## 7. Use of the design

{PRIVATE}
"""
def receiving():
    """what the customer checks when a finished chair arrives"""
    W, De, Ht = BB_ALL; y5 = 500*math.tan(TH); mm = lambda v, n=0: f'{v:.{n}f} mm ({v/25.4:.1f} in)'; sl = DV['seat_left'][1]*math.cos(TH)-S/2*math.sin(TH)+DV['A'][1]; sr = DV['seat_right'][1]*math.cos(TH)-(S/2+cp.SPAN)*math.sin(TH)+DV['A'][1]; Q = samples(); M = STA['mass_kg']; block = SEAT_LOW-20; hs = lambda kg: kg/1000/(cp.SPAN*D*1e-6)
    return f"""# Receiving check: the finished chair arrives

For you, the customer, when one company has built and painted the chair. It takes about 45 minutes. The first loading in the last part takes another two hours. Left and right are **as seen from the front**. Sizes in mm.

**Nobody sits on the chair before this check and the first loading are done.**

> **Know this first.** By calculation the chair does not pass the European sideways stability test EN 1022 on its leaning side. Seen from the front it leans to the right. **For the person sitting on it, that is the left.** The shape is intentional. The maker does not certify the chair, and this check is not a certificate.

**You need:** a tape measure, a ruler, a phone with a camera and an angle app, a small torch, a thread with a weight, three sheets of normal printer paper (each about 0.1 thick), a feeler gauge or strips of card for the seat gap, a strip of card about 0.3 thick (postcard), a luggage scale, bathroom scales.

## The 15 points

| No. | Check | How | Good if |
|---|---|---|---|
| 1 | Box | Photograph all sides **before** you open it and before you sign | no crushed corner, no hole. Otherwise write the damage on the delivery note |
| 2 | Right chair, right lean, right seat | Stand in front of it. Measure the thickness of the seat board at its left and right end | one glued chair, no loose parts. It leans to **your right**. The seat is the version you chose. W, wedge: about {SF['W']['thin']:.1f} left and {SF['W']['thick']:.1f} right. E, even board: about {SF['E']['thick']:.1f} at both ends |
| 3 | Outside size | Tape measure | width {mm(W)}, depth {mm(De)}, height {mm(Ht)}, each ±3 |
| 4 | Lean | From the front, let the thread hang so that it just touches the foot of the left **rear** post on its left side. Go 500 up and measure across from the thread to the post | the post is {y5:.0f} ±2 away from the thread. That is {cp.THETA:.1f}° ±0.2°. A phone app is less exact: accept {cp.THETA-.5:.1f}° to {cp.THETA+.5:.1f}° |
| 5 | Step between left and right | Measure along each front leg, from its top end to the top edge of the front rail | left: level, at most 0.2 difference. Right: **{H:.1f} ±0.5** lower ({H/25.4:.2f} in) |
| 6 | Seat height | Floor to seat top, at the inner edge of the left and the right side rail | left {sl:.0f}, right {sr:.0f}, each ±2 ({sl/25.4:.1f} and {sr/25.4:.1f} in) |
| 7 | Feet and rocking | On a hard, flat floor press on three feet and look at the fourth | the gap is at most {T['foot']}: a stack of three sheets of paper does not slide under it. Every foot is cut square to its leg and stands on its lower right edge. That is right, not a mistake |
| 8 | Joint lines | Torch and one sheet of paper at all {NJ} frame joints | closed all round, the paper does not go in, no crack in the paint |
| 9 | Seat gaps, front and rear | Ruler or feeler gauge | both gaps open over the full width, equal within 0.4. The size depends on the air: about {cp.GAP_MIN:g} in damp air (60 % humidity), about {bom.gap_dry(US):.1f} with American white ash or {bom.gap_dry(EU):.1f} with European ash in dry air (35 %) |
| 10 | Seat not stuck | Pull the strip of card along both gaps. Seat and rail stand side by side only over about 160 mm at the left end | it passes everywhere there. No paint and no glue bridges the gap. In damp air, when the gap is under 0.3, use a sheet of paper |
| 11 | Colour | Daylight, next to the sample board that you approved | the colour that you ordered ({bom.RED}, if you named no other), even, satin, not shiny. The grain can be seen and felt: the pores are open |
| 12 | Paint | Look along each bar, touch the hidden places too | hard and dry, no runs, no bare wood, nothing chipped. The inner faces in the seat gaps are painted too |
| 13 | Nothing changed inside | Compare with the photos of the open joints that the shop took **before gluing** | each photo shows **two** thin tenons side by side, clean and without paint. No screws, no dowels, no filler, no metal |
| 14 | Sample joint report | Read the {nsamples()} breaking loads and find them in the table below | "{OUTCOMES[0].split(':')[0]}", or "{OUTCOMES[1].split(':')[0]}" if you agreed to it before the chair was glued |
| 15 | Papers and small things | Count | note with the wood moisture on the day of cutting and the seat depth that was cut, name and data sheet of the paint, closed bottle of at least 100 ml of the same paint, the two painted sample boards |

**Reading the sample joint report (point 14).** The numbers are the moment at the break, and the weight that hung 300 mm (11.8 in) from the shoulder. The worst of the {NUM[len(Q)]} joints counts.

{outcome_table('Outcome', [f"{q['id']}, three samples" for q in Q], lambda Nm: f"{Nm:g} N·m ({KG(Nm):.1f} kg, {LB(Nm):.0f} lb)")}

{outcome_note()}

The limits come from the calculated laboratory loads{' and are still **preliminary**' if PRELIM else ''}; the origin is explained in `prototype_protocol.pdf`, part 2. "One calm adult" means: sit down gently, in the middle, both feet on the floor, no tilting, no hard leaning back.

Weight of the chair, if you want to check it: about {M:.1f} kg ({M/.45359237:.1f} lb) without paint. Wood varies, so {M*.9:.1f} to {M*1.12:.1f} kg is normal.

A fine line in the paint at the left and right end of the seat is normal. The seat moves there a little.

## If something is wrong

1. Do not sit on the chair. Do not repair anything yourself yet.
2. Damage from transport: write it on the delivery note before you sign, take photos, keep the box.
3. Write to the shop on the same day: the number of the point, what you measured, a photo. Ask for a written answer that says repair, new chair or money back.

| What you found | What it means | What to ask for |
|---|---|---|
| Open joint line, crack in the paint at a frame joint (8) | the joint may not be glued well | **Do not use the chair.** A new frame or a proper repair by the shop. More paint is not a repair |
| Report missing, or the samples gave "{OUTCOMES[2]}" (14) | nobody knows if the joints are strong enough | **Do not use the chair** until the samples are made and broken |
| Photos show one tenon, dowels or screws (13), or there are no photos | the calculation does not fit this chair, or nobody can tell | **Do not use the chair.** Ask for a chair as drawn, or for the missing photos |
| Lean or step wrong (4, 5) | up to 0.5° it still works, but the stability is no longer the calculated one | ask for the reason. Over 0.5°: a new chair |
| Rocking between {T['foot']} and 0.8 (7) | feet not in one plane | the shop sands the two feet of the longer diagonal and paints them again. Over 0.8: the frame is twisted |
| Seat stuck, gap closed by paint (10) | the seat cannot move and may split | the shop cuts the paint film free along the gap |
| Gap too small although the air is dry (9) | the seat was cut too large from front to rear | it can jam in a damp summer. The shop planes the edge and paints it |
| Wrong colour, runs, filled pores (11, 12) | looks only | paint again. The strength is not affected |
| Paint soft or sticky (12) | not cured | unpack it, let it stand in a warm, dry room without any cover for a week, then check again |

## First loading, step by step

This is the short form of `prototype_protocol.pdf`, part 4. Do it at least **7 days after the last glue-up** and only when the paint is hard. Use dead weight, never a person.

**Weights. Water only up to 50 kg.** 10 litres weigh about 10 kg. Weigh the canisters. Water takes a lot of space: 50 kg stand about {hs(50)*100:.0f} cm high on this seat, 100 kg would stand about {hs(100)*100:.0f} cm high, and that is not safe. Above 50 kg use sandbags, tiles or weight plates.

**Make it safe**
- 2 m of free space, no children, no animals. Eye protection. Never put your hands or head under the seat.
- **Blocks:** two solid stacks of wood under the seat, {block:.0f} high, so that the seat can drop at most 20.
- **Heavy box** or bench on the leaning side (right, seen from the front), 20 away from the legs, as high as the seat. It catches the chair if it tips.
- A soft cloth and a board of about 200 x 200 in the **middle** of the seat. Stack on the board, tight and low.

| Step | Weight on the seat | Hold | What to look for |
|---|---|---|---|
| 0 | none | | measure the seat height left and right and write it down |
| 1 | 25 kg | 1 min | any sound? |
| 2 | 50 kg | 1 min | |
| 3 | 75 kg, from here on no water | 1 min | |
| 4 | 100 kg | 5 min | **stop here if the samples were "{OUTCOMES[1].split(':')[0]}"** |
| 5 | 130 kg | 10 min | only if the samples were "{OUTCOMES[0].split(':')[0]}" (point 14) |
| 6 | take everything off | 30 min rest | measure the seat height again |
| 7 | 100 kg on the seat, pull the middle of the top rail backwards with the luggage scale: 10 kg, then 18 kg | 10 s each | stand at the side, not behind. Do not pull harder: at about {back_limit()/9.81:.0f} kg the front feet lift (calc) |

**Stop at once** at a crack, or at a sound that comes back. Unload. Do not go on.

**Passed if** there was no crack, the seat height is back within 1.0, a sheet of paper still does not fit into any joint line, the chair does not rock more than before, and the paint shows no line at a frame joint.

**First person.** Sit down slowly in the middle, both feet on the floor. A second person stands on your left. That is the side to which the chair can tip. Then stay with these rules:

- Sit in the middle, at most 60 off the middle towards your left. Do not lean out to the left, do not pick things up from the floor on that side, do not sit on the left edge.
- Do not tip the chair, do not stand or kneel on it. One person, up to 110 kg.
- Not for children and not for people who hold on to the chair when they stand up.
- Hard, flat floor. No thick carpet. Tell your guests.

Check the joints and the seat gaps again after 1 week, 1 month and 3 months, then twice a year. The full list is in `prototype_protocol.pdf`, part 6.
"""

def main():
    F = {'docs/manufacturing/parts_brief.md': parts_brief, 'docs/manufacturing/assembly_guide.md': assembly, 'docs/manufacturing/part_specs.md': parts, 'docs/testing/prototype_protocol.md': protocol, 'docs/manufacturing/receiving_check.md': receiving}
    for p, f in F.items():
        t = f(); bad = re.findall('\u2014|\u2013|/home/|/root/|\\bnan\\b|\\bNone\\b(?! of this| in the)', t); assert not bad, (p, bad); os.makedirs(os.path.dirname(f'{ROOT}/{p}'), exist_ok=True); open(f'{ROOT}/{p}', 'w', encoding='utf-8').write(t); print(p, len(t.split()), 'words')
    import docs_pdf; docs_pdf.main()
if __name__ == '__main__': main()
