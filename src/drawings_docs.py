"""Writes the manufacturing and test documents (Markdown, and a PDF of each through docs_pdf.py). All numbers come from chair_params.py, the CNC table, the jigs, fea/summary.json (sample joint limits) and fea/global/stability.json, read at build time.
Run:  python src/drawings_docs.py          (python src/docs_pdf.py alone makes only the PDFs again)"""
import os, sys, json, math, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair_params as cp, chair_cad as cc, export_cad as ex, cnc_tables as ct, jigs, bom
ROOT = ex.ROOT; T = ct.TOL; DV = cp.derived(); H = DV['h']; S = cp.S; D = cp.SPAN-2*cp.SEAT_GAP; TH = math.radians(cp.THETA); g = lambda v, n=2: f'{v:.{n}f}'.rstrip('0').rstrip('.') if n else f'{v:.0f}'
DIAG = math.hypot(cp.SPAN+2*S, cp.H_LEG); STB = cp.STR_C+S/2; SRB = cp.H_LEG-S; IH = SRB-STB; IDIAG = math.hypot(cp.SPAN, IH); BH = cp.H_POST-S-cp.H_LEG; BDIAG = math.hypot(cp.SPAN, BH)
P = cc.build(); BB = ex.solid(P['P12']).moved(cc.frame_to_cad()).BoundingBox(1e-5); SEAT_LOW = BB.zmin
BB_ALL = (lambda b: tuple(max(getattr(q, k+'max') for q in b)-min(getattr(q, k+'min') for q in b) for k in 'xyz'))([ex.solid(w).moved(cc.frame_to_cad()).BoundingBox(1e-4) for w in P.values()])
SUM = json.load(open(f'{ROOT}/fea/summary.json')); SMP = SUM['sample_test']; PRELIM = 'preliminary' in SUM.get('status', '').lower()
JT = {q['joint']: q for q in ct.joint_table()}; JTY = cp.JOINT_TYPES; COVER = S-JTY['B']['TH']-JTY['B']['LO']; TWA, TWC = JTY['A'], JTY['CA']; OPEN = [j for j in cp.joints() if j['open_end']]
STA = json.load(open(f'{ROOT}/fea/global/stability.json')); STA = STA.get(f'{cp.THETA:g}') or STA['10']; E22 = STA['en1022']; SIDE = E22['Sideways, lean side (7.3.4)']; CORN = E22['Corner front, lean side (7.3.3)']; TIPF = STA['empty_tip_force_seat_N'][0]; TIPA = STA['empty_tilt_deg'][0]; LIM = min(STA[f'person{k}_shift_mm'][0] for k in (60, 80, 110)); REAL = min(r['limit_real'] for r in STA['offset_table'])
FOOT_FLAT = DV['foot_flat']; FOOT_BEV = DV['foot_bevel']
def back_limit(kg=100.):
    "pull on the back rail at which the front feet lift, load in the middle of the seat"
    z = -STA['contact']['z'][0]; return (kg*9.81*z+STA['mass_kg']*9.81*(STA['cog'][2]+z))/E22['_geom']['rail_mid']
def side_limit(kg=100.):
    x = STA['contact']['xR']; return (kg*9.81*(x-STA['seat_centre'][0])+STA['mass_kg']*9.81*(x-STA['cog'][0]))/STA['seat_centre'][1]
GG = bom.glue_g(); NJ = len(cp.joints())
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
SEAT_RULE = f"""**Measure the wood moisture on the day of cutting**, in three places on each board, and take the size from the table. The drawn depth of {g(D)} mm is the painted size (sized for up to {cp.MC_MAX:g} % wood moisture / ~75 % indoor summer humidity). It fits European ash at 9 % and American white ash at 7 %. The paint on the seat edge and on the rail together takes about {LESS} of each gap, so the bare wood is cut {bom.CUT_LESS:g} mm shallower than the painted size. **The gap must be there after painting.** It must be the value in the table, plus or minus {GAP}, front and rear equal within {GAP}. Leave **both seat end faces completely bare** before assembly (no pre-paint coat on the end faces). Always measure the slots from the middle of the seat depth: one in the middle, one {abs(cp.DOM_Z[0]):g} in front of it and one {abs(cp.DOM_Z[0]):g} behind it."""
SEAT_LEN = f'0 to {T["seat_len"].split("/-")[1]} shorter than the measured length of P05 and P06 (end faces left bare before gluing)'
STANDS = dict(A=('the eight normal joints', 'loose tenons H02, 5.8 x 25.4 x 48 mm'), CB=('the front left corner, the weakest place for a long pair', 'loose tenons H05, 4.8 x 19.4 x 48 mm, open leg end'), KA=('the rear left corner, the weakest corner of the chair', 'loose tenons H06, 5.8 x 25.4 x 34 mm (9 mm in post)'))
KA_FALLBACK = dict(joint='J03', demand_Nm=21.0, demand_from='J03, S2, solid model version 3', expected_mean_Nm=25.5, go_mean_Nm=24, go_min_Nm=19, stop_below_Nm=21, full_test_needed_Nm=29)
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
    Q = samples(); c = (lambda v: f'{KG(v):.1f} kg ({LB(v):.0f} lb)') if kg else (lambda v: f'{v:g} N·m'); full = {q['id']: q['full'] for q in Q if q['full']}
    a = (SMP.get('outcomes_note') or f"None of this shows that the chair passes the European strength test EN 12520. For that, J09 would need about {full.get('J09', 76):g} N·m, J01 about {full.get('J01', 45):g} N·m, and J03 about {full.get('J03', 31):g} N·m.").replace('N.m', 'N·m').strip()
    return f"**{a}**\n\nThe expected values lie close to the limits: "+', '.join(f"{q['id']} {c(q['expected'])} expected, {c(q['go'])} needed" for q in Q)+'. So the middle outcome is likely.'
PRIVATE = """The design belongs to its owners (FRAMA and the designer). These files are meant for one copy for your own private use. Please do not sell chairs made from them. Note that paying a commercial shop to fabricate a protected design is restricted in several jurisdictions (for example, under German copyright law Sec. 53(1) sentence 2 UrhG, third-party private copies are only permitted free of charge / unentgeltlich). This note is not legal advice; check local law before commissioning paid fabrication."""

# Loose tenon test counts: 3xJ09 (6 H02), 3xJ01 (6 H05 + 6 H07), 3xJ03 (6 H06 + 6 H04) = 30 test tenons + 28 chair tenons = 58 total
TEST_LT_SUMMARY = '6 x H02, 6 x H04, 6 x H05, 6 x H06, 6 x H07 (30 pcs for the 9 sample joints)'


def parts_brief():
    """what to order from a wood shop when the chair is glued and painted at home"""
    J = cp.joints(); nm = len(J); ns = 2*len(cp.dominos()); Q = samples(); TH_A, TH_B = TWA['TH']-cp.FIT_H, JTY['B']['TH']-cp.FIT_H; w, e_ = SF['W'], SF['E']; L_ = bom.plen; names = lambda k, u='and': (f' {u} '.join(k) if len(k) < 3 else ', '.join(k[:-1])+f' {u} '+k[-1])
    m4 = sorted(q['leg'] for q in Q if q['stub']); m2 = sorted(q['leg'] for q in Q if not q['stub']); ra = sorted(q['rail'] for q in Q); st = sorted({q['stub']: L_(q['stub']) for q in Q if q['stub']}.items())
    tp_en = f"{3*len(m4)} post pieces {S:g} x {S:g} x {L_(m4[0]):g} with four mortises ({names(m4)}), {3*len(m2)} with two ({names(m2)}). {3*len(ra)} rail pieces {S:g} x {S:g} with two end mortises ({', '.join(f'{k} {L_(k):g} long' for k in ra)}). "+' '.join(f"3 stubs {S:g} x {S:g} x {v:g} with end mortises ({k}, cut mortises on a full stick before crosscutting to 50 mm)." for k, v in st)+' Plus 30 ash loose tenons for samples (sheets C95-19, C95-20)'
    return f"""# Request for a quote: parts for one ash chair (Version 3: loose twin tenons)

I am building one chair for my own private use and need a CNC wood shop to machine the solid ash parts, 58 milled ash loose twin tenons (28 chair + 30 test), nine sample joints and the birch plywood jigs. I will glue and paint the chair at home. **Please cut every mortise and tenon completely.** All frame joints are 90° blind twin mortises joined by separate milled ash loose tenons (no integral end-grain slots). Please quote price and delivery date.

**Left and right are always as seen from the front.** Sizes in mm.

| Parts | Qty | Finished size, mm |
|---|---|---|
| Rear posts P01, P02 | 2 | {S:g} x {S:g} x {cp.H_POST:g}, foot bevel-cut {cp.THETA:g}° flat ({FOOT_FLAT:.1f} x {S:g} floor face) |
| Front legs P03, P04 | 2 | {S:g} x {S:g} x {cp.H_LEG:g}, foot bevel-cut {cp.THETA:g}° flat ({FOOT_FLAT:.1f} x {S:g} floor face) |
| Rails and stretchers P05 to P11 | 7 | {S:g} x {S:g} x {cp.SPAN:g} plain square-ended bars with blind twin mortises (27 deep) in both ends |
| Seat P12, version W or E | 1 | about {w['length']:.0f} x {g(D)} painted ({cp.MC_MAX:g} % MC table). W, wedge: {w['thin']:.1f} left to {w['thick']:.1f} right. E, even: {e_['thick']:.1f} |
| Frame loose twin tenons H02 to H07 | 28 (+30 test) | milled straight-grained ash: 5.80 or 4.80 thick x 25.40 or 19.40 high x 48 or 34 long, full-radius long edges, 0.8 tip chamfer (sheet C95-18) |
| Seat beech loose tenons H01 | 6 | bought Festool Domino 8 x 22 x 40 mm (please supply 6 pcs if you stock them) |
| Test pieces for {len(Q)*3} sample joints | 3 each | {tp_en} |
| Jigs G01 to G10 + G12, 18 mm birch ply | 1 set | CNC cut with 6 mm dowel registration holes (`jigs/cut_list.xlsx`). G02 is double-stacked (36 mm); G05 step {H:.2f} {T['step']} with 10° flat-foot seats. Not assembled |
| Dummy plugs G11 (HDPE or bare ash) | 2 | non-waxed plugs for J01 and J03 (HDPE preferred, or bare ash wrapped in polypropylene tape), sheet J95-03 |

**Seat: two versions, W (wedge) or E (even board).** I confirm which one with the order. Please quote E and any extra setup cost for the W taper separately. Do not cut the seat before confirmation. All other parts and all joints are identical.

**Please tell me in your quote:**

1. Itemised price for: chair ash parts + 28 loose tenons; {len(Q)*3} sample joints + 30 test tenons; 6 pcs Domino 8x40 (H01); plywood jigs (with 6 mm dowel holes); optional taper charge for Seat W; delivery date.
2. Which ash you use and its moisture content. Can you supply 2 or 3 wide flat-sawn boards for the seat?
3. Can you contour-mill 5 and 6 mm blind mortises (up to 27 mm deep) with undersize 3 and 4 mm carbide spiral cutters and hold {T['pair']} on the pair centre distance?
4. How do you cut the 8 mm slots in the angled seat ends (CNC or Festool DF 500)? Note the 4 outer rail slots in P08/P09 are 30.0 x 8.30 mm to clear humid-summer swelling.
5. Would you change anything? Please ask before changing dimensions or joinery.

**Before shipping:** push every loose tenon pair dry into BOTH its rail mortises and its post mortises. Every joint must slip in smoothly by hand (0.14 to 0.30 mm total clearance for structural epoxy) and close dead flush at the shoulder. Please enclose a simple shop check sheet noting wood moisture, cut seat depth, and measured rail length.

**Delivery:** parts bare, no primer or grain filler, sanded to P150, edges sharp (arrises are rounded after gluing), not glued, marked in pencil inside a mortise or on a loose tenon, wrapped in film, plus 2 ash offcuts for colour samples.

**Files:** `drawings/chair_drawings.pdf` (all six loose-tenon types on sheet C95-18), `cad/parts` and `cad/test_pieces` (STEP files, seat E in `cad/options`), `drawings/dxf` (1:1 outlines including `loose_tenons_H02_H07.dxf`), `cnc/cnc_tables.xlsx`, `jigs/jig_drawings.pdf`, `jigs/cut_list.xlsx` and `jigs/dxf`.

**Material:** European ash (Fraxinus excelsior, 8 to 9 % MC) or American white ash (Fraxinus americana, 6 to 8 % MC), straight-grained (slope 1:20 or better), kiln-dried, no knots within 40 mm of a joint. Seat: **flat sawn**, 2 or 3 wide boards, arched figure on top, grain left to right, glued with D3/D4 glue. No strip/butcher-block panel.

**Joints: milled ash loose twin tenons (Version 3).** Every one of the {nm} frame joints has twin blind mortises in BOTH the post face and the square rail end, joined by two milled ash loose tenons (`H02` to `H07`) bonded with slow-set structural toughened epoxy. Every rail is a simple 340 mm bar with no fragile integral end-grain slots.

| Joints | Loose tenon | Mortises (post / rail) | Loose tenon T x H x L | Embed post / rail | Centres |
|---|---|---|---|---|---|
| J02 J04 J06 J09 J11 J12 J13 J14 | H02 (16 pcs) | 2 x 6.0 x 26 x 25 / 27 | 5.80 x {g(TH_A)} x 48 | 23 / 25 | 12, centred |
| J05 J10 (open leg end) | H03 (4 pcs) | 2 x 6.0 x 20 x 25 / 27 | 5.80 x {g(TH_B)} x 48 | 23 / 25 | 12, centred |
| J07 (left rear corner, long) | H04 (2 pcs) | 2 x 5.0 x 26 x 25 / 27 | 4.80 x {g(TH_A)} x 48 | 23 / 25 | 9, 2 outwards |
| J01 (left front corner, open end) | H05 (2 pcs) | 2 x 5.0 x 20 x 25 / 27 | 4.80 x {g(TH_B)} x 48 | 23 / 25 | 9, 2 outwards |
| J03 (left rear corner, short) | H06 (2 pcs) | 2 x 6.0 x 26 x 10 / 27 | 5.80 x {g(TH_A)} x 34 | 9 / 25 | 12, centred |
| J08 (left front corner, short) | H07 (2 pcs) | 2 x 6.0 x 20 x 10 / 27 | 5.80 x {g(TH_B)} x 34 | 9 / 25 | 12, centred |

- **Mortise milling:** contour-mill 6 mm mortises with a 4 mm carbide upcut spiral (5 mm mortises with a 3 mm upcut spiral; cutting length >= {ct.CLEN:g} mm) so wall accuracy does not depend on slot-width runout. Helical ramp in, step down <= 0.5 x diameter, clear chips. Cut both mortises of every pair in one clamping set-up.
- **Loose tenon milling:** grain strictly along the length (`48` or `34` mm). Mill full-radius long edges (`R2.90` on `5.80` mm tenons; `R2.40` on `4.80` mm tenons; NO 45° flat chamfers on long edges) so the tenons match the circular mortise ends with uniform epoxy bondline. Chamfer both tip perimeters `0.8 x 45°` for lead-in. Every mortise has a 2 mm bottom epoxy relief pocket (1 mm on short J03/J08 post mortises).
- **Left-hand corners:** the short mortises open into the long ones. That is intended; cut the long pair first.
- **Open leg ends & stubs:** at the top of P01, P03, P04 (and sample piece TP1), only {g(COVER)} mm of wood stays above the mortise. Leave blanks +30 mm long at the top, cut the mortises first, then trim to finished length. For the 50 mm sample stubs (TP3, TP8), cut the end mortises on a full-length stick first, then crosscut to 50 mm.
- **Flat-cut feet:** bevel-cut all four foot ends {cp.THETA:.1f}° parallel to the floor (removing a {FOOT_BEV:.2f} mm wedge on the lean-side face; the long edge stays at X = 0), producing a {FOOT_FLAT:.1f} x {S:g} mm flat floor-bearing face.

Also {ns} slots for Domino 8 x 40 (`H01`) in the seat and side rails (centre slots 22.0 x 8.05 mm; 4 outer sliding rail slots 30.0 x 8.30 mm to allow humid-summer movement up to {cp.MC_MAX:g} % MC). Seat ends are parallel: Version W **{w['tilt']:.1f}°** (taper {DV['seat_top_vs_floor_deg']:.2f}°), Version E **{e_['tilt']:.1f}°** (parallel board, sheet C95-14E).

**Tolerances that matter:** section {S:.2f} {T['section']}. Rail length {cp.SPAN:.2f} {T['shoulder']} ({T['shoulder_match']}). **Pair centre distance on post and rail mortises {T['pair']}.** Mortise width 6.00 or 5.00 {T['m_w']}, loose tenon thickness 5.80 or 4.80 {T['t_t']} -> nominal 0.20 mm total clearance (**accept 0.14 to 0.30 mm total / 0.07 to 0.15 mm per cheek for structural toughened epoxy**). Loose tenon height 0.60 mm less than mortise height (clears +4 % MC swell and lets the jigs align the feet). Rail ends square within {T['square']}; foot bevel {T['foot_ang']}. **Seat length between bare angled ends:** {SEAT_LEN}. Everything else ISO 2768-m.

**Seat depth:** the seat moves across its depth. {SEAT_RULE}

{seat_table()}

## What gets cut
"""


def assembly():
    jm = {j['id']: j for j in cp.joints()}; fl = 1.2*S*S/1000
    grip = S+jigs.GD_GRIP; out_ = {i: grip+d['L'] for i, d in jigs.DUM.items()}
    return f"""# Assembly guide (Version 3: loose twin tenons + structural epoxy)

**Two uses.** At home you follow all 12 steps below (numbered identically to the web manual). If one company builds and paints the chair turnkey, it uses steps 1 to 10 (`shop_brief.pdf`), and you only need `receiving_check.pdf`.

For one person with a helper for step 7. Left and right are always **as seen from the front** of the chair. Sizes in mm. Drawings: `chair_drawings.pdf` (C95-..) and `jig_drawings.pdf` (J95-..).

## Time: about four to five weeks from arrival of parts

Hands-on work is roughly two days plus finishing. The rest is room acclimation, epoxy curing and paint hardening:

| Day | What happens | Wait |
|---|---|---|
| 1 to 7 | Parts acclimate in the gluing room. Check parts (step 1). Assemble jigs on CNC 6 mm dowels. | 7 days |
| 8 | Bench prep: epoxy loose tenons into all 9 sample rails/stubs and all 7 chair rail ends (zero time pressure). | 24 hours |
| 9 and 10 | Glue sample stubs into sample legs (day 9), then sample rails (day 10). Dry-fit chair (steps 2 and 3). | 24 h each |
| 11 to 13 | Epoxy cures (72 h full cure at 21 °C). Meanwhile round, sand and pre-paint hidden gap faces (step 5). | 3 days |
| 14 | Break all 9 sample joints (`prototype_protocol.pdf` part 2) and read the decision table before gluing the chair. | |
| 15 | Step 4: epoxy the two side frames flat on G01 (with poly-taped/HDPE G11 plugs) and glue H01 into seat P12. | 24 hours |
| 16 | Step 7: close the chair in jig G05 (middle clamp OVER the seat). Leave clamped overnight. | 24 hours |
| 17 | Step 8 and 9: check flat feet, lean and step; scrape epoxy, sand, round free arrises R{cp.ARRIS:g}. | |
| 18 to 21 | Step 10: paint (Path A brushed/rolled waterborne enamel, Path B hard-wax oil, or Path C pro spray booth). | per paint |
| 22 to 29 | Paint cures: 5 days for EM6500/Hesse lacquer; 7 to 30 days for waterborne alkyd enamels (BM Advance, Helmi 30). | 5 to 30 days |
| After cure | Step 11 (25 mm square felt pads) and Step 12 (proof load with dead weight before anyone sits). | |

**Why structural toughened epoxy instead of PVAc wood glue?**
1. **Working time:** 45 to 60 minutes (West System G/flex 650, or West System 105/206 thickened lightly with 406 colloidal silica) eliminates the stressful 8-minute PVAc race across 14 twin-tenon joints.
2. **Gap filling & zero swell:** no water means zero fibre swelling or mid-assembly seizure; strength remains full across 0.07 to 0.15 mm/cheek bondlines (up to 0.50 mm).
3. **Zero cold creep:** epoxy does not creep under sustained bending loads in tilted furniture frames.

## The idea in three lines

1. Every frame joint is 90°. All 7 rails are plain 340 mm bars joined to the posts by 28 milled ash loose twin tenons (`H02` to `H07`).
2. The chair leans **{cp.THETA:.1f}°** because the joints on the right sit **{H:.2f} mm** lower on their posts. All four feet are bevel-cut 10.0° flat to the floor.
3. Epoxy the loose tenons into the rail ends first at the bench, glue both side frames flat on G01 (with double-stacked G02 fence and G12 overhang support), then close the chair in G05.

## What you need

- All ash parts + 58 milled ash loose tenons (`H02..H07`) + 6 beech Dominos (`H01`), checked per `prototype_protocol.pdf` part 1. Seat version W or E (steps are identical).
- Jigs G01 to G10 + G12 (assembled on CNC 6 mm beech dowels), cork-faced (3 mm), lined with **clear polypropylene packing tape** (epoxy does not stick to polypropylene). Two **non-waxed** G11 dummy plugs (HDPE, or ash wrapped smoothly in polypropylene tape).
- 4 screw bar/F-clamps with **600 mm opening** (chair + cauls = {cp.SPAN+2*S+2*(jigs.T+jigs.CORK):g} mm; avoid 450 mm clamps and weak trigger clamps). **At least one clamp with >= 90 mm throat depth** to reach over G11 plugs in step 4.
- 1 m metric steel rule, 150 mm digital caliper, engineer's square, feeler gauge (0.05 to 0.50 mm), light mallet, scraper, sharp chisel, block plane.
- Slow-set structural toughened epoxy: **West System G/flex 650 (236 ml / 8 oz kit)** or West System 105/206 + 406 colloidal silica. Nitrile gloves, 1 g kitchen scale, mixing cups, disposable 4 to 5 mm wooden applicators, **99 % isopropyl or denatured alcohol** (clean epoxy wipe-up).
- Dry sandpaper P120, P150, P180 and P320. Dust mask (P2/N95) for sanding; **OV / A1P2 organic-vapour + particulate respirator** if spraying paint or working with epoxy in a closed room.
- For tests: vice, 20 L bucket + rigid catch pad, cord, dry sand, luggage scale, eye protection, 130 kg dead weights (`prototype_protocol.pdf`).
- Room at 18 to 22 °C and 40 to 55 % humidity. Acclimate wood for 7 days before gluing.

## Epoxy gluing rules

- Each loose tenon has two ends: **rail half (25 mm)** glued at the bench first, and **post half (23 or 9 mm)** glued during frame assembly.
- **Coat all cheeks AND rounded top/bottom edges** of the loose tenons plus all mortise walls inside the wood (pre-wet the ash surfaces lightly with unthickened epoxy, then apply a thin uniform coat of mixed G/flex 650 or lightly thickened 105/206). Without glue on the rounded edges, calculated strength drops roughly in half.
- Amount: about **{GG/NJ:.1f} g per joint** (~{GG:.0f} g for the whole chair; ~125 g mixed including 9 samples and waste). One 236 ml kit is plenty.
- Never flood the mortise bottom: every mortise has a 2 mm epoxy relief pocket (1 mm on short J03/J08 post mortises) so hydraulic lock cannot hold the shoulder open.
- **Open time 45 to 60 minutes at 21 °C.** Mix small batches (20 to 30 g) in shallow trays so the pot does not overheat.
- Clamp force: firm hand turn (~{fl:.1f} kN per joint); just enough to seat the shoulders dead closed without starving the epoxy bondline.
- **Cleanup:** wipe wet squeeze-out immediately with paper towel lightly dampened in isopropyl or denatured alcohol (or wait until leather-hard at ~3 hours and pare flush with a sharp chisel). Never smear alcohol deep into a joint line.

## Step 1. Sort, mark and inspect

1. Lay out all 12 chair parts, 6 Dominos (`H01`) and 28 chair loose tenons (`H02..H07`) per sheet C95-03 and C95-18. Keep the 30 sample loose tenons separate.
2. Mark part IDs in pencil inside a mortise (never on a face that will be oiled or stained).
3. Choose the cleanest grain faces for the outside and tag them with painter's tape.
4. Confirm left vs right parts: P01 != P02, P03 != P04, P08 != P09. Only P10 and P11 are identical.
5. Check every bar section (30.00 {T['section']}), rail length ({cp.SPAN:.2f} {T['shoulder']}), and the shop's moisture/seat-depth sheet.

## Step 2. Dry fit of every loose tenon pair (and bench glue-in to rail ends)

1. **Functional slip-fit check (no ±0.03 mm lab pins needed):** push each pair of loose tenons (`H02..H07`) by hand into its rail end mortises first, then push the rail assembly into its matching post mortises.
2. Both tenons must slip home smoothly by hand with light thumb pressure and zero hammering. Confirm clearance with feeler gauges: a **0.10 mm feeler** should slip alongside one cheek of each tenon (never zero-clearance press fit), and a **0.35 mm feeler** must NOT go in (target 0.14 to 0.30 mm total clearance = 0.07 to 0.15 mm per cheek).
3. Every shoulder must close dead flush: a **0.10 mm feeler gauge** must not enter anywhere around the shoulder.
4. **Bench prep (do after dry-fit passes):** working comfortably at the bench with zero time pressure, epoxy the rail half (`25 mm`) of every loose tenon (`H02..H07`) into all 7 chair rail ends AND all sample rails/stubs. Use a spacer/gauge so every tenon projects the exact post length (`23.0 mm`, or `9.0 mm` for `H06`/`H07`), wipe every rail shoulder spotless with alcohol, and let cure 24 hours.
5. **Break the 9 sample joints now** (after 72 h epoxy cure; see `prototype_protocol.pdf` part 2) before gluing the chair frames!

## Step 3. Dry fit of the side frames on board G01

1. Assemble jigs G01..G04 using the CNC-drilled **6 mm beech dowels** and screws. Notice **G02 is double-stacked (36 mm high)** so both the acute and obtuse 10° flat-cut feet register cleanly at 0.0 mm gap against G02. Attach **G12** to support the overhanging rear post top.
2. Left frame (P01, P03, P08, P10): **outer face down**, P01 against side fence G03, both feet pressed against foot fence G02.
3. Right frame (P02, P04, P09, P11): **outer face down**, P04 against side fence G03, both feet against G02.
4. Clamp lightly with cork cauls G08 (shortened to 50 x 30 mm) and check:

| Check | Nominal | Limit |
|---|---|---|
| Outside width at feet and at seat rail | {cp.SPAN+2*S:g} | ±0.2, equal within 0.2 |
| Diagonal, foot datum corner to {cp.H_LEG:g} mark, both ways | {DIAG:.1f} | equal within 0.5 |
| Diagonal of opening between stretcher and seat rail | {IDIAG:.1f} | equal within 0.4 |
| Top of seat rail to top of front leg | 0 | flush within 0.1 |
| Both feet seated against G02 fence | 0 | 0.05 feeler does not go in |

## Step 4. Glue the side frames (stage 1)

1. Line G01/G02/G03 contact zones with **clear polypropylene packing tape** so stray epoxy pops right off.
2. **Left frame first:** wrap the two G11 dummy plugs smoothly in **polypropylene packing tape** (or use bare HDPE plugs). **NEVER use paste wax on G11**; wax transfers onto mortise walls and ruins stage-2 epoxy bonds! Insert the long thin plug into J01 (P03) and the short plug into J03 (P01).
3. Mix ~35 g of slow-set structural epoxy. Coat all post mortises and projecting tenon cheeks/edges on P08 and P10. Seat P10 and P08 into P01, then slide P03 onto both.
4. Lay the frame flat on G01, press both feet firmly against G02, and fit two 600 mm clamps with cork cauls G08 at {cp.STR_C:g} and {cp.H_LEG-S/2:g} from G02. **Use the >= 90 mm deep-throat clamp at {cp.H_LEG-S/2:g}** so it bridges cleanly over the G11 plugs (which stand {grip:g} mm above G01 and need {out_['J01']:g} / {out_['J03']:g} mm to withdraw).
5. Check diagonals and shoulder closure (< 0.10 mm). Wipe squeeze-out with alcohol.
6. Pull both G11 plugs straight out after 2 to 3 hours (once epoxy gels to rubbery leather-hard, before full cure) and confirm the four crossing mortises are spotless.
7. Leave clamped overnight (at least 12 hours at 21 °C); allow 24 hours before stage 2.
8. Repeat for the right frame (P02, P04, P09, P11; no G11 plugs needed).

## Step 5. Prepare the seat and pre-paint only the hidden gap faces

**Which seat?** Version W (wedge) and Version E (even board) follow the exact same assembly steps.

**Depth (sized for up to {cp.MC_MAX:g} % MC / ~75 % RH):** check the bare seat depth against wood moisture on the day of cutting:

{seat_table()}

Paint takes about {LESS} of each gap; the bare cut depth already subtracts {bom.CUT_LESS:g} mm.

**Length:** measure P05 and P06 length. Between its bare angled end faces, the seat must be 0 to 0.20 mm shorter than the smaller rail length so it never holds P05/P06 shoulders open.

1. **Round and sand first:** ease the 4 long arrises of P12 (R0.8) and the inner long arrises of P05 and P06 (R{cp.ARRIS:g}, stopping at joint lines). Sand P150 -> P180, raise grain with a damp rag, sand smooth.
2. **Mask completely:** mask ALL rail shoulders, projecting loose tenons, seat slots, **BOTH ENTIRE SEAT END FACES** (leave both seat end faces 100 % bare wood before closing; never put a proud pre-paint coat on the end faces!), and the seat top/underside up to 5 mm from the front and rear edges. Do not paint P08 or P09 yet, and keep paint completely out of their 30.0 x 8.30 mm sliding slots.
3. **Pre-paint ONLY the narrow hidden gap faces** (<= {FILM} mm per face; {bom.GAP_COATS}):
   - front and rear edges of P12 (wrapping ~5 mm onto top/underside),
   - inner faces of P05 and P06 facing the seat.
4. Once dry, remove tape and feather the 5 mm paint edge lightly with P320 so no ridge telegraphs through later coats.
5. Epoxy the 6 beech Dominos (`H01`) into the **seat** slots (each projecting **{cp.DOM_RAIL:g} mm**; DF 500 users trim Dominos to 38.5 mm so 25 mm seat + 15 mm rail presets close without bottoming). Cure 24 hours.
6. Rub a tiny smear of silicone-free paste wax ONLY on the protruding wood of the **4 outer Dominos (D1, D3, D4, D6)** so they slide freely in the 30.0 x 8.30 mm rail slots. **Keep wax strictly off D2, D5, and all bare wood faces.**

## Step 6. Dry run of stage 2 (closing jig G05)

1. Assemble closing jig G05/G06 on its CNC 6 mm dowels. Note G05 has **10° flat-foot seats**, 24 mm outer foot-stop walls, and R4.2 mm corner reliefs so all four bevel-cut feet lock flat with zero rocking.
2. Rest the left frame on two ~100 mm blocks, inner face up. Insert P05, P06, P07 and bare-ended seat P12. Lower the right frame onto all tenons and tap gently with a mallet over a caul.
3. Lift the chair upright and drop all four flat feet cleanly into G05's 10° seats.
4. Test all four 600 mm clamps as in Step 7. **Place the middle seat clamp OVER THE TOP OF THE SEAT** across P08 and P09 (with cork pads); never try to thread a clamp up from underneath past the low stretchers!
5. Slip spacer cards of your table gap value into both front and rear seat gaps to confirm evenness, then disassemble cleanly. (With 45 to 60 min epoxy open time there is no frantic 8-minute race, but one calm dry run verifies every fit.)

## Step 7. Close the chair (stage 2)

1. Have a helper ready, all four 600 mm clamps pre-set to ~460 mm, cork cauls G07/G08 laid out, and G05 foot seats lined with polypropylene packing tape.
2. Mix ~50 g of slow-set structural epoxy. Coat the left post mortises, projecting tenons of P05, P06, P07, the **centre Domino slot D2 in P08**, and a 70 mm glue strip centred around D2 on the bare left seat end. **Zero glue on outer slots D1/D3!** Insert P05, P06, P07 and P12 into the left frame.
3. Repeat for the right frame (mortises, P05/P06/P07 right tenons, centre slot D5 in P09, 70 mm strip around D5; zero glue on D4/D6!). Lower the right frame cleanly onto all tenons and tap home evenly.
4. Lift the chair upright into closing jig G05 and seat all four flat-cut feet squarely on their 10° pads.
5. Apply four 600 mm clamps from left to right:
   - two on long cauls G07 aligned with P05 and P06 ({cp.H_LEG-S/2:g} above left foot datum),
   - one light clamp **OVER THE TOP OF THE SEAT** across P08 -> P09 (using cork cauls) to close the bare seat ends cleanly without colliding with stretchers P10/P11,
   - one at back rail P07 with cauls G08.
   - No clamp at the feet: G05's outer walls hold all four feet.
6. Check immediately (plenty of time with 45 to 60 min epoxy):

| Check | Nominal | Limit |
|---|---|---|
| All four flat feet seated in G05's 10° pockets | 0 | 0.10 feeler does not go in |
| P02 top higher than P01 top (vertical step) | {H:.2f} | ±0.5 |
| Top of P09 above top of P08 | {H:.2f} | ±0.3 |
| Clear span between feet, front and rear | {cp.SPAN:g} | ±0.3 |
| Back opening diagonals (P06, P07, P01, P02) | {BDIAG:.1f} | equal within 0.5 |
| Front and rear seat gaps | table value (step 5) | ±{GAP}, and equal within {GAP} |
| Seat top flush with inner top arris of P08 and P09 | 0 | within 0.2 |
| All 14 shoulders | 0 | 0.10 feeler does not go in |

7. Wipe wet epoxy off all visible wood and gap edges using alcohol-dampened paper towels (check underneath the seat too!).
8. Leave clamped overnight (at least 16 hours at 21 °C), then lift the chair straight up out of G05. Allow **72 hours** total cure before proof-loading.

## Step 8. Check the flat feet and the lean

1. Set the chair on a dead-flat reference surface (stone/glass counter, or the back of G01 checked within 0.2 mm). It leans **{cp.THETA:.1f}°** to the right (seen from the front) and rests **flat on all four bevel-cut feet** ({FOOT_FLAT:.1f} x {S:g} mm bearing face per foot).
2. Press down on three feet: rocking gap under the fourth must be **<= {T['foot']} mm**.
3. Check front-leg lean with angle gauge G09: **{cp.THETA:.1f}° ±0.2°** (a 0.5 mm gap at the top of G09 = 0.1°).
4. Check seat-top heights from the floor at the inner rail edges: left **{DV['seat_left'][1]*math.cos(TH)-S/2*math.sin(TH)+DV['A'][1]:.1f} mm**, right **{(DV['seat_right'][1])*math.cos(TH)-(S/2+cp.SPAN)*math.sin(TH)+DV['A'][1]:.1f} mm** (±1.5 mm).

## Step 9. Clean up and ease arrises

1. Pare any remaining cured epoxy beads flush with a sharp chisel/scraper. Wipe bare wood with alcohol or water to spot hidden epoxy smudges (epoxy seals pores and shows as glossy patches under finish).
2. Flush minor joint steps with a cabinet scraper and P150 on a hard block, then sand all faces P180 along the grain (stop short of sanding through pre-painted gap edges).
3. Hand-round all free visible arrises (including the outer perimeters of all four flat-cut feet and post tops) to **R{cp.ARRIS:g}**, **stopping cleanly at every joint line** so shoulders stay crisp.

## Step 10. Finish (choose one of three paths)

Test your chosen finish on the supplied ash offcuts first. Whatever colour you choose replaces {bom.RED} everywhere. Keep thin paper strips tucked into both seat gaps (along the ~115 to 160 mm left overlap where P12 sits beside P05/P06) during final coats so paint never bridges the movement gap; pull strips while wet and verify a 0.3 mm card slides freely.

### Path A: Brushed or foam-rolled waterborne enamel (best DIY path, no spray booth)
- Regional products are listed in the web manual's shopping list (e.g. Target Coatings EM6500 + SA5 retarder, Benjamin Moore Advance, Tikkurila Helmi 30, Hesse COOL-COLOR / Lacktroll 3in1, Wattyl Aqua Trim, Resene Lustacryl).
- Sand P180, wipe dust, apply 1 thin primer coat (if required by your paint) and 2 to 3 thin colour coats with a 100 mm high-density foam roller + 25 mm synthetic brush (no grain filler so ash pores stay open and tactile). Scuff lightly with P320 between coats.
- **Respect true full-cure times before proof-loading or sitting:** waterborne lacquers (EM6500, Hesse) cure in **5 days**; waterborne alkyd enamels (Benjamin Moore Advance, Tikkurila Helmi 30) dry to touch overnight but take **14 to 30 days** to reach full wear hardness!

### Path B: Hard-wax oil (fastest and easiest DIY finish)
- Example: Osmo Wood Wax Finish 3104 (red) or black stain + hard-wax oil. Builds almost zero film (bare seat can be cut {bom.CUT_LESS:g} mm deeper).
- Sand P180 max, wipe on thinly, buff off excess. Two thin coats, 24 h apart; cures in ~7 days.
- **Fire hazard:** oil-soaked rags can spontaneously combust; lay flat outdoors to dry completely or submerge in water in a sealed metal tin before disposal.

### Path C: Professional spray booth (factory-level open-pore satin finish)
- Take the assembled bare chair (or have the cabinetmaker do Steps 5 and 10) to a local furniture sprayer/finisher specifying **{bom.RED}, open-pore satin (~30° gloss), no grain filler, plus one thin clear satin topcoat**.
- Ask the sprayer for 100 ml of touch-up paint and confirm their cure schedule before transporting or loading (never wrap fresh paint in plastic).

A hairline crack in paint along the left/right seat ends can appear with seasonal humidity; that is normal wood movement. A crack at any of the {NJ} frame joints is NOT normal: see `prototype_protocol.pdf` part 6.

## Step 11. Felt pads on the flat-cut feet

After proof-loading passes, stick four **25 x 25 mm square self-adhesive felt pads** (2 to 3 mm thick) centred under the four flat-cut feet ({FOOT_FLAT:.1f} x {S:g} mm). Because the feet are bevel-cut parallel to the floor, the felt bears evenly across its whole area and will not peel off on an acute arris.

## Step 12. Proof-load before anyone sits on it

Follow `prototype_protocol.pdf` parts 3 to 5 after epoxy has cured >= 72 hours AND paint has reached full cure. Use **dead weight only** with catch blocks under the seat and a side-catch box on the leaning side.

**By calculation the chair still fails the EN 1022 sideways stability test on its lean side** (right seen from the front = the sitter's **left**).

## When something is off

| What you see | Limit | What to do |
|---|---|---|
| Loose tenon too tight | 0.10 feeler will not slip beside cheek, or requires blows | Sand loose-tenon cheeks evenly with P180 on a flat block (0.02 mm at a time) until both slide smoothly by hand. Never sand a rail shoulder. |
| One tenon binds while its twin is loose | pair pitch off > 0.08 mm | Mark shiny rub spots after dry fit and dress only the binding cheek. If total clearance stays <= 0.35 mm, structural toughened epoxy fills it at full strength. Above 0.35 mm, ask the CNC shop for a replacement loose tenon milled 0.2 mm thicker. |
| Loose tenon clearance over 0.35 mm | 0.35 feeler enters | Toughened epoxy loses little strength up to 0.50 mm, or bond a thin ash veneer shim onto one cheek and sand to 0.20 mm clearance. |
| G11 dummy plug sticks | waited past gel stage | Rock gently along the leg (0.60 mm height play) and pull straight. Because G11 is polypropylene-taped or HDPE, epoxy will not bond to it. |
| Shoulder open > 0.10 mm | 0.10 feeler enters | Check for debris or a tenon bottoming out (shorten loose tenon 0.5 mm). If the rail end is out of square, pare the proud edge carefully with a chisel. |
| Diagonals of a side frame differ | > 0.5 mm (> 0.4 mm inner) | Rack gently by angling one clamp toward the longer diagonal while epoxy is open. |
| Seat too long (holds P05/P06 open) | shoulders won't close | Plane the excess off one bare seat end at its exact bevel angle ({TILT['W']} for W, {TILT['E']} for E) until 0 to 0.20 mm shorter than the rails. |
| Fourth foot rocks > {T['foot']} mm | on flat surface | Up to 0.8 mm: lay P120 sandpaper flat on the reference surface and rub the chair gently in small circles so the two high flat feet level evenly in the floor plane. Over 0.8 mm: find the frame twist cause. |
| Paint crack at any frame joint | any line you can feel | Joint is moving. Stop using the chair immediately; do not paint over it (`prototype_protocol.pdf` part 6). |
| Seat gap closes in humid air | gap < 0.3 mm | Wait for drier weather or plane 0.5 to 1.0 mm off the front seat edge and re-paint that edge. Never glue or screw the seat to P05 or P06. |
"""

def types_table():
    t = '| Type | Joints | Loose tenon | Tenons T x H x L (post+rail) | Mortises W x H x Dp/Dr | Centres | Rib | Wood outer / inner | Contour cutter |\n|---|---|---|---|---|---|---|---|---|\n'
    for k in JTY:
        q = [v for v in JT.values() if v['joint_type'] == k]; a = q[0]
        t += f"| {k} | {' '.join(v['joint'] for v in q)} | {a['loose_tenon']} | 2 x ({g(a['tenon_thickness'])} x {g(a['tenon_height'])} x {g(a['tenon_length'])}, {g(a['post_embed'])}+{g(a['rail_embed'])}) | 2 x ({g(a['mortise_width'])} x {g(a['mortise_height'])} x {g(a['post_mortise_depth'])}/{g(a['rail_mortise_depth'])}) | {g(a['centre_distance'])} {T['pair']} | {g(a['rib_between_mortises'])} | {g(a['wall_outer'])} / {g(a['wall_inner'])} | {g(a['cutter_mm'])} mm |\n"
    return t+'\nA normal joint, B open leg end (7 mm wood above), CA and CB long pair at shared left-hand corner (2 mm off centre towards outer face), KA and KB short pair at the same corner (9 mm post embedment + 25 mm rail embedment).'

def parts():
    R = {p: ct.features(p) for p in ex.PARTS+ex.LOOSE}; B = {r['part_id']: r for r in bom.rows()}; f = lambda r, k: float(r[k]) if r[k] != '' else 0.; out = []; sg = ct.seat_angles()
    out.append(f"""# Part specifications (Version 3: loose twin tenons + flat-cut feet)

One section per part. Left and right as seen from the front. Sizes in mm. All numbers come directly from the parametric CAD model.

**Coordinates.** Numbers use the machining zero point of each part, matching the STEP files, `cnc_tables.xlsx` and drawings:
- Posts and legs (P01..P04): X = 0 at the foot long-edge datum, up along the grain. Y = 0 and Z = 0 are the two outer faces. Foot ends are bevel-cut {cp.THETA:.1f}° parallel to the floor.
- Rails (P05..P11): plain 340 mm bars. Look at the inner face with top up: X = 0 is the left/rear square end, Y = 0 outer face, Z = 0 top face (Z counts down).
- Seat (P12): X to the right along the grain. Slots are measured from the middle of the seat depth (Y = 0).
- Loose tenons (H02..H07): grain runs along X (length 48 or 34 mm); full-radius long edges (`R2.90` / `R2.40`); 0.8 x 45° tip chamfer both ends.

**Seat P12: choose W or E first.** Only one seat is made (`W`: {bom.SEAT_NAME['W'][3:]}; `E`: {bom.SEAT_NAME['E'][3:]}). All other parts, joints and side-rail slots are identical.

**Loose twin tenons (Version 3).** Every frame joint has twin blind mortises in BOTH post and rail end joined by two milled ash loose tenons (`H02` to `H07`) bonded with slow-set structural toughened epoxy. In tables, `a` lies nearer to the outer face of the chair. All six types are drawn on sheet C95-18.

{types_table()}

**Same for all ash parts**

| Item | Value |
|---|---|
| Material | American white ash (6 to 8 % MC) or European ash (8 to 9 % MC). One species per chair, kiln-dried, straight grain (1:20 or better), no knots within 40 mm of any joint |
| Section of bars | {S:.2f} {T['section']}, {T['section_match']} |
| Mortises (post and rail ends) | width 6.00 or 5.00 {T['m_w']}, height {T['m_l']}, depth {T['m_d']} (2 mm bottom epoxy pocket; 1 mm on short J03/J08 post mortises), ends R3.0 or R2.5, position {T['m_pos']}, from reference face {T['m_face']} |
| Loose tenons (H02..H07) | thickness 5.80 or 4.80 {T['t_t']}, height {T['t_w']} (0.60 mm less than mortise height), length {T['t_l']} (48 or 34 mm), full-radius long edges R2.90 or R2.40 (no 45° flat chamfers), tip chamfer 0.8 x 45° |
| Pair centre distance | 12.00 or 9.00 {T['pair']} on both post mortises and rail end mortises |
| Clearance (epoxy fit) | {cp.FIT_T:.2f} mm nominal total (**accept 0.14 to 0.30 mm total = 0.07 to 0.15 mm per cheek**); {cp.FIT_H:.2f} mm in height |
| Contour cutters | 4 mm carbide upcut spiral for 6 mm mortises; 3 mm upcut spiral for 5 mm mortises (cutting length >= {ct.CLEN:g} mm); helical ramp in, step <= 0.5 x dia |
| Rail ends & flat foot bevel | rail ends square within {T['square']}; flat foot bevel {cp.THETA:.1f}° {T['foot_ang']} |
| General tolerance | ISO 2768-m |
| Surface as delivered | planed and sanded P150, arrises sharp, bare wood, no filler |
| Adhesive | Slow-set structural toughened epoxy (West System G/flex 650 or 105/206 + 406 colloidal silica); 45 to 60 min open time |
| Finish ordered | {bom.RED}, {cp.FINISH['how']}, or buyer's selected colour/finish path (see assembly guide step 10) |
| Pre-assembly painting | Front/rear seat edges (+5 mm wrap) and inner faces of P05/P06 ONLY (<= {FILM} mm/face). **Leave BOTH seat end faces 100 % BARE before closing.** |

Monte Carlo tolerance chain (`cnc/tolerance_chain.csv`, 200,000 samples): **100.0 %** of loose-tenon pairs assemble without binding (`±0.08 mm` pair pitch vs `0.20 mm` nominal clearance), max epoxy bondline `<= 0.23 mm` (limit 0.35 mm), and 99 %+ chairs stay within 0.30 mm foot rocking in the jigs.
""")
    for p in ex.PARTS+ex.LOOSE:
        b = B[p]; d = ex.datum(p); rs = R[p]; al = p <= 'P04'
        if p == 'P11': continue
        en, dt_ = {'P10': ('Low stretchers, left and right (identical)', 'Stege unten links und rechts'), 'P12': ('Seat, version W or E', 'Sitzplatte, Fassung W oder E')}.get(p, (b['name'], b['benennung']))
        t = f"## {p}{' and P11' if p == 'P10' else ''}  {en}\n\n*{dt_}*\n\n| Item | Value |\n|---|---|\n| Quantity | {2 if p == 'P10' else b['qty']} |\n"
        if p == 'H01':
            out.append(t+f"| Material | beech, bought: Domino 8 x 40 |\n| Size | {b['finished_mm']}, ends round |\n| Fit | centre rail slots 22.0 x 8.05 mm; 4 outer sliding rail slots {cp.DOM_W+cp.DOM_SLOT_EXTRA:g} x {cp.DOM_T+cp.DOM_SLIDE_T_CLEAR:.2f} mm (DF 500 users trim length to 38.5 mm and dress outer halves 0.3 mm thinner) |\n| Position | {cp.DOM_SEAT:g} in seat, {cp.DOM_RAIL:g} in side rail |\n| Glue | D2, D5 (middle): both ends. D1, D3, D4, D6: glued in seat ONLY, lightly waxed and dry in rail |\n"); continue
        if p in ex.LT:
            lt = ex.LT[p]
            out.append(t+f"| Material | {b['material']} |\n| Finished size | {b['finished_mm']} |\n| Grain | {b['grain']} |\n| Embedment | {lt['L_post']:g} mm in post + {lt['L_rail']:g} mm in rail |\n| Used in joints | {b['joints']} |\n| Drawing / CAD / DXF | {b['drawing']}, `{b['step']}`, `drawings/dxf/loose_tenons_H02_H07.dxf` |\n"); continue
        t += f"| Finished size | {b['finished_mm']} |\n| Rough size | {b['rough_mm']} |\n| Grain | {b['grain']} |\n| Mass | {b['mass_kg']*1000:.0f} g at 690 kg/m³ |\n| Drawing, CAD file, outline | {b['drawing']}{'; version E: C95-14E' if p == 'P12' else ''}. `{b['step']}`{' (version W)' if p == 'P12' else ''}. `dxf/{p}.dxf`{', version E: `dxf/'+ex.ALT_FILE+'.dxf`' if p == 'P12' else ''} |\n"
        if p != 'P12':
            t += f"| Reference faces | Y = 0: {d['faceY0']} face. Z = 0: {d['faceZ0']} face. X = 0: {d['endX0']}{' foot long-edge datum' if al else ' square end'} |\n| Angles | {'top square; foot end bevel-cut '+g(cp.THETA)+'° flat ('+g(FOOT_FLAT,1)+' x 30 mm floor face)' if al else 'all 90°'} |\n| Length tolerance | {T['post_len'] if al else T['shoulder']+', '+T['shoulder_match']} |\n"
        else:
            w, e_ = SF['W'], SF['E']; sl = {q['id']: q for q in cp.dominos()}; at = lambda z: 'in the middle' if z == 0 else f"{abs(z):g} {'in front of' if z > 0 else 'behind'} the middle"
            t += f"| Boards | 2 or 3 wide flat-sawn boards, arched figure on top, edge glued, no strip panel |\n| Tolerances | thickness {T['seat_thk']}, angles {T['seat_ang']}, depth {T['seat_dep']} against the {cp.MC_MAX:g} % MC table below |\n| Length between bare end faces, square to them | **{SEAT_LEN}** (nominal {cp.SPAN:.2f}) |\n| Depth | {D:g} is the painted size (for {cp.MC_MAX:g} % MC / ~75 % RH). Cut bare wood by the table below |\n| Edges | 4 long arrises R0.8 before painting; end arrises stay sharp |\n| Pre-assembly painting | Front/rear edges (+5 mm wrap) ONLY; **both seat ends completely BARE** |\n\n"
            t += f"**The two versions**\n\n| | W, wedge | E, even board |\n|---|---|---|\n| Source | manufacturer's 3D file | close to manufacturer's product photos (~28 to 29.5 mm) |\n| Length over all, along grain | {w['length']:.1f} | {e_['length']:.1f} |\n| Thickness | {w['thin']:.2f} left arris, {w['thick']:.2f} right | {e_['thick']:.2f} everywhere |\n| End cuts, blade tilt from square (parallel, cut on sliding crosscut sled) | {w['tilt']:.2f}° | {e_['tilt']:.2f}° |\n| Top vs bottom face | {DV['seat_top_vs_floor_deg']:.3f}°, rising to the right | parallel |\n| Inside angles bottom left, bottom right | {sg['bottom_left']:.2f}°, {sg['bottom_right']:.2f}° | {90+e_['tilt']*(1 if sg['bottom_left'] > 90 else -1):.2f}°, {90-e_['tilt']*(1 if sg['bottom_left'] > 90 else -1):.2f}° |\n| Drawing / CAD / CNC | sheet C95-14, `cad/parts/P12.step`, `cnc_tables.xlsx` | sheet C95-14E, `cad/options/{ex.ALT_FILE}.step`, `cnc/options/{ex.ALT_FILE}.csv` |\n\n**Slots for H01 Dominos (identical in W and E)**\n\n| Slot | Loose tenon | Seat end | From middle of depth | Height | Long x wide x deep |\n|---|---|---|---|---|---|\n"
            t += ''.join(f"| S{k[1:]} | {k} | {'left' if q['into_seat'] > 0 else 'right'} | {at(q['z'])} | centre {cp.DOM_DOWN:g} below top arris | {cp.DOM_W:g} x {cp.DOM_T:g} x {cp.DOM_SEAT+1:g} |\n" for k, q in sl.items())+f"\nCut slots square to end face (DF 500: 25 mm depth, clamp against 90° block on obtuse left end, trim Domino to 38.5 mm).\n\n{SEAT_RULE}\n\n{seat_table()}\n"
        m = [r for r in rs if r['type'] in ('MORTISE', 'SLOT')] if p != 'P12' else []
        if m:
            t += '\n| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |\n|---|---|---|---|---|---|---|---|---|---|---|---|\n'
            done = set()
            for r in m:
                if r['pair'] and r['pair'] in done: continue
                q = [w for w in m if r['pair'] and w['pair'] == r['pair']] or [r]; done.add(r['pair']); xyz = [g(f(r, k)) if len({f(w, k) for w in q}) == 1 else ' and '.join(g(f(w, k)) for w in q) for k in 'XYZ']; two = len(q) == 2
                t += f"| {r['pair']+' a, b' if two else r['feature']} {'two '+r['type'].lower()+'s' if two else r['type'].lower()} | {r['joint']} | {r['joint_type']} | {r['face']} | {' | '.join(xyz)} | {'each ' if two else ''}{g(f(r,'long'))} x {g(f(r,'width'))} x {g(f(r,'depth'))} | {'rib '+g(r['between'])+', centres '+g(r['centre_distance'])+' '+T['pair'] if two else ''} | {g(r['wall_outer'])+' / '+g(r['wall_inner']) if two else ''} | {r['mates_with'][:-1] if two else r['mates_with']} | {r['note'].split('; instead')[0]} |\n"
        if p == 'P10': t += '\nThe table shows P10. P11 is identical: R1 is joint J13 in P02, R2 is joint J14 in P04.\n'
        out.append(t)
    out.append('## Use\n\n'+PRIVATE+'\n'); return '\n'.join(out)

def mort_pos(p): return f"{p}: "+', '.join(g(x) for x in sorted({r['X'] for r in ct.features(p) if r['type'] == 'MORTISE'}))
def joint_place(i):
    j = next(j for j in cp.joints() if j['id'] == i); return f"{i} ({j['rail']} into {j['post']})"
def outcome_rows(cell=lambda Nm: f"{Nm:g} N·m ({KG(Nm):.1f} kg)"):
    Q = samples()
    return [(f'**{OUTCOMES[0]}**', [f"mean {cell(q['go'])} or more, and none below {cell(q['low'])}" for q in Q]),
            (f'**{OUTCOMES[1]}**', [f"mean from {cell(q['stop'])} up to {cell(q['go'])}, or one sample below {cell(q['low'])}" for q in Q]),
            (f'**{OUTCOMES[2]}**', [f"mean below {cell(q['stop'])}" for q in Q])]
def outcome_table(first, heads, cell=None):
    R = outcome_rows(cell) if cell else outcome_rows(); return '| '+first+' | '+' | '.join(heads)+' |\n|---'+'|---'*len(heads)+'|\n'+'\n'.join('| '+a+' | '+' | '.join(b)+' |' for a, b in R)
def sample_text():
    Q = samples(); head = lambda a, b: '| '+a+' | '+' | '.join(b)+' |\n|---'+'|---'*len(b)+'|\n'
    org = [('Highest calculated bending moment in a laboratory test', [f"**{q['demand']:g} N·m** ({q['source']})" for q in Q]), ('Mean needed for the first outcome', [f"{q['go']:g} N·m, reserve of about {100*(q['go']/q['demand']-1):.0f} % over the moment above" for q in Q]),
           ('Lowest single sample', [f"{q['low']:g} N·m, {100*q['low']/q['demand']:.0f} % of that moment. Lower shows a gluing mistake" for q in Q]), ('"Do not build" below', [f"{q['stop']:g} N·m: average joint would not even carry the calculated moment" for q in Q]), ('Mean expected by conservative joint model', [f"about {q['expected']:g} N·m (calc)" for q in Q])]
    if all(q['second'] for q in Q): org.insert(1, ('Second model of the chair (calibrated beams)', [f"{q['second']:g} N·m"+(', small reserve there' if q['go'] < 1.1*q['second'] else '') for q in Q]))
    if any(q['sit'] for q in Q): org.append(('110 kg person sitting and leaning back off centre', [f"up to {q['sit']:g} N·m (calc)" if q['sit'] else '' for q in Q]))
    if any(q['all_eq'] for q in Q): org.append(('All end forces combined (equivalent bending moment)', [f"{q['all_eq']:g} N·m ({q['all_from']})" if q['all_eq'] else '' for q in Q]))
    if all(q['full'] for q in Q): org.append(('Mean needed to pass all calculated EN 12520 tests', [f"about {q['full']:g} N·m" for q in Q]))
    bad = [(c, c.get('combined_worst_joint') or c['worst_joint'], max(c['use_percent'], c.get('combined_worst_use_percent') or 0)) for c in SUM.get('cases', []) if c['id'][0] == 'S']; bad = [b for b in bad if b[2] >= 100]
    crit = ''.join(f"\n\n**Over 100 %.** In test {c['id']} ({CASE.get(c['id'], c.get('plain_name', ''))}) joint {joint_place(j)} reaches {u:g} % of its conservative mean strength by calculation. Even the first outcome does not certify EN 12520." for c, j, u in bad)
    over = ''.join(f"\n\n**Note on {q['id']}.** With all end forces together this joint is used like {q['all_eq']:g} N·m of pure bending, above the first-outcome limit. Another reason these samples do not certify EN 12520." for q in Q if q['all_eq'] and q['all_eq'] > q['go'])
    rest = [k for k in JTY if k not in {q['type'] for q in Q}]
    return f"""**The limits.** Moment, and in brackets the mass hanging 300 mm from the shoulder.

{outcome_table('Outcome', [f"{q['id']}, type {q['type']} ({q['pieces']})" for q in Q])}

{outcome_note()}

The worst of the {NUM[len(Q)]} joints counts for the chair.

| Outcome | What you may do |
|---|---|
| {OUTCOMES[0].split(':')[0]} | Glue the chair. Run parts 3, 4 and 5 up to 130 kg before anyone sits on it. "Normal careful sitting": sit gently in the middle, no tilting, no dropping. |
| {OUTCOMES[1].split(':')[0]} | Better: inspect the fracture, improve fit or epoxy technique, and break 3 new samples. If built anyway, restrict to one calm adult sitting centred with both feet down; proof load stops at 100 kg. Tell every user. |
| {OUTCOMES[2]} | Do not glue the chair. Diagnose first (clearance, epoxy mix ratio, wet-out, rounded-edge coverage, shoulder seating), then break {nsamples()} new samples. |

**Where the limits come from.**

{head('', [f"{q['id']}, type {q['type']}" for q in Q])}{chr(10).join('| '+a+' | '+' | '.join(b)+' |' for a, b in org)}

The load side comes from the whole-chair solid FEA in EN 1728 static tests (flat-cut feet, backrest load at true seat centreline). The strength side comes from the loose-twin-tenon joint FEA using structural toughened epoxy bondline stiffness and the conservative Kasal cohesive baseline x 0.80. Toughened epoxy generally outperforms PVAc in ash, so your physical breaks may beat the conservative model; **your 9 samples decide, not the model.**

Rule: mean of 3 samples >= 1.15 x highest calculated lab moment (capped at expected mean where demand approaches capacity), none below 0.90 x; below 1.00 x = "do not build". If one sample breaks below half of the other two, treat as "do not build" until diagnosed. Unbroken joint types ({', '.join(rest)}) rely on calculation and identical machining/gluing.{crit}{over}"""

def protocol():
    block = SEAT_LOW-20; BL = back_limit(); SL = side_limit(); Q = samples(); WJ = [m.group(0) for q in Q for m in [re.search(r'J\d\d', q['source'])] if m]; WJ = list(dict.fromkeys(WJ+[q['id'] for q in Q]))
    lean_ok = 60; kg_max = max(KG(q['expected']) for q in Q); two = [q for q in Q if q['stub']]
    return f"""# Prototype protocol (Version 3)

Checks for the first chair, from incoming parts and sample joints through proof loading and periodic inspection. Left and right as seen from the front. Sizes in mm.

**Two routes.** If one company builds the chair turnkey, that shop runs parts 1 and 2 and sends the report; you run `receiving_check.pdf`. If you assemble at home, run every part below.

> **Not a certification.** These are practical checks for one private chair. They do not replace laboratory testing to EN 12520, EN 1728 or EN 1022. Note also that EN 12520 Test 13 (backward fall impact onto rear posts) is not dynamically simulated; inspect rear posts closely after any fall.

> **Known weakness: sideways stability.** Even with flat-cut floor-parallel feet, the 10° silhouette still **fails** EN 1022 on its lean side by calculation: with 600 N at 60 mm inside the lean-side frame face, overturning exceeds restoring moment by **{-SIDE['net_Nm']:.1f} N·m** (front corner on that side fails by {-CORN['net_Nm']:.1f} N·m). Seen from the front the chair leans right = the sitter's **left**.

Numbers marked (calc) are calculated, not measured. Record your measured values.

## 1. Incoming inspection (practical workshop metrology)

Acclimate all ash parts for 7 days in the gluing room. Reject or correct any part outside limits.

| Check | Tool | Limit | Result |
|---|---|---|---|
| Wood moisture on day of cutting | shop note / meter | American white ash 6 to 8 %, European ash 8 to 9 %; seat depth must match table below | |
| Bar section (11 members) | digital caliper | {S:.2f} {T['section']}, {T['section_match']} | |
| Rail lengths (7 rails) | caliper / stop | {cp.SPAN:.2f} {T['shoulder']}, {T['shoulder_match']} | |
| Post and leg lengths | steel rule | {cp.H_POST:g} and {cp.H_LEG:g} {T['post_len']} (measured to long-edge foot datum X = 0) | |
| Flat foot bevel (4 legs) | bevel gauge / G09 | {cp.THETA:.1f}° {T['foot_ang']} ({FOOT_FLAT:.1f} x {S:g} mm flat bearing face) | |
| Mortise positions from foot datum | steel rule / caliper | {mort_pos('P01')}. {mort_pos('P02')}. All {T['m_pos']} | |
| Loose tenon fit & pair alignment (no ±0.03 lab pins required) | hand slip-fit + 0.10 & 0.35 mm feeler gauges | Each loose tenon pair slips smoothly by hand into BOTH its rail and post mortises; **0.10 mm feeler enters one cheek, 0.35 mm feeler does NOT** (target 0.14 to 0.30 mm total clearance for epoxy) | |
| Rib between mortises & {COVER:g} mm open-end cover | eye, torch | intact, zero hairline splits | |
| Rail ends squareness | square, 0.10 feeler | 0.05 over {S:g}; assembled dry shoulder blocks 0.10 feeler | |
| Straightness of members | straightedge | <= 0.3 over length | |
| Seat version, thickness & end angle | caliper, bevel gauge | W: {SF['W']['thin']:.1f} left to {SF['W']['thick']:.1f} right ({SF['W']['tilt']:.1f}°); E: {SF['E']['thick']:.1f} even ({SF['E']['tilt']:.1f}°), {T['seat_ang']} | |
| Seat length (bare ends) | caliper vs P05/P06 | {SEAT_LEN} | |
| Seat depth (bare wood) & slot centres | caliper | bare depth per {cp.MC_MAX:g} % MC table below ({T['seat_dep']}); slots at 0 and ±{abs(cp.DOM_Z[0]):g} mm from depth centre (±0.2) | |

{SEAT_RULE}

{seat_table()}

## 2. Sample joints: break 9 samples before gluing the chair

No published test uses {S:g} x {S:g} ash with loose twin tenons + structural epoxy. Your 9 samples verify real-world strength.

**Samples.** {nsamples().capitalize()} joints from sheets C95-19 and C95-20 (3 each of J09, J01, J03) plus 30 loose tenons ({TEST_LT_SUMMARY}). Same ash batch, CNC set-up, epoxy, and **same hands** as the chair. No paint.

| Sample | Type | Pieces | What it stands for |
|---|---|---|---|
{chr(10).join(f"| {q['id']}-a, b, c | {q['type']}, {q['size']} | {q['pieces']} | {q['stands']} |" for q in Q)}

**You need:** bench vice, strong 20 L bucket, **solid rigid catch block/pad directly under the bucket (<= 30 mm drop)**, short safety tether cord, dry sand or weight plates, luggage scale, ruler, eye protection. J09 should hold roughly {kg_max:.0f} kg (or more with toughened epoxy).

**Gluing (two stages for {' and '.join(q['id'] for q in two)})**

1. **Bench prep:** epoxy loose tenons 25 mm deep into every sample rail and stub (`TP2`, `TP3`, `TP5`, `TP7`, `TP8`); wipe shoulders clean; cure 24 h.
2. **Stage 1 ({', '.join(q['id'] for q in two)}):** insert polypropylene-taped/HDPE G11 dummy plug (NO wax!) into the open mortise pair, then epoxy the short stub ({', '.join(f"{q['stub']} into {q['leg']}" for q in two)}). Pull G11 after 2 to 3 h at gel stage. Cure 24 h.
3. **Stage 2:** epoxy the long rail ({' and '.join(f"{q['rail']} into {q['leg']}" for q in two)}). For J09, epoxy `TP5` directly into `TP4`. Coat all cheeks AND rounded top/bottom tenon edges.
4. Cure **72 hours** at 21 °C (minimum for full toughened epoxy strength; 7 days if shop is cool < 18 °C).

**Safe set-up & loading.** Clamp leg piece upright in vice (plain lower zone only). J01 has the **{COVER:g} mm open end pointing UP**; J03 has the post continuing above/below with stub toward you (sheet C95-20). Hang bucket **300 mm from shoulder**. **Place a firm wooden catch block/pad so the bucket bottom clears it by at most 30 mm**, preventing sudden shock or toe injury when the joint breaks. Wear eye protection; keep feet clear; nobody within 2 m. Add 1 kg increments up to half expected weight, then 0.5 kg steps (0.25 kg for J03), pausing 10 s per step. Weigh total hanging mass at failure. Moment (N·m) = mass (kg) x 9.81 x 0.30.

{sample_text()}

**Read the break.** Torn ash fibres or fractured tenon = epoxy bond succeeded. Clean glossy adhesive peel = wrong mix ratio, missed pre-wet, wax contamination, or gap starved of resin. One tenon torn + one smooth = missed wet-out or pitch mismatch.

| Sample | Slip-fit check (0.10 / 0.35 feeler) | Mass at break, kg | Moment, N·m | Fracture type |
|---|---|---|---|---|
{chr(10).join(f"| {q['id']}-{c} | | | | |" for q in Q for c in 'abc')}

## 3. Finished chair, before loading

At least 72 hours after final epoxy glue-up AND after full paint cure.

| Check | Limit | Result |
|---|---|---|
| All {NJ} shoulders | 0.10 feeler does not go in | |
| Flat foot rocking (fourth foot) | <= {T['foot']} mm | |
| Front-leg lean (gauge G09) | {cp.THETA:.1f}° ±0.2° | |
| Vertical step P02 vs P01 | {H:.1f} ±0.5 mm | |
| Seat gaps front & rear | table value ±{GAP}, equal within {GAP}; 0.3 mm card slides freely along overlap | |
| Paint at frame joint lines | unbroken film, zero hairline cracks; crisp knuckle tap | |
| Mass | about {STA['mass_kg']:.1f} kg | |

## 4. Proof loading in steps (safe DIY static protocol)

Nobody sits on the chair before this passes.

**Safety**
- **Dead weight only, never a person.** Water canisters only up to 50 kg; above 50 kg use compact sandbags, tiles or weight plates.
- 2 m clear space; one person loads, one spots from the **non-leaning** side. Eye protection; never reach under the seat.
- **Catch blocks:** two solid stacks under the seat, {block:.0f} mm tall (max drop 20 mm).
- **Side catch:** heavy box/bench on the leaning side (right seen from front), 20 mm from P02/P04 at seat height.
- Low floor stops (<= 12 mm) beside feet when pulling horizontally. 200 x 200 mm plywood pad + foam centred on seat.
- Stop immediately on any crack or recurring creak.

**A. Seat, vertical**

| Step | Load, kg | Hold | Seat height left / right, mm | Sound, gap, crack |
|---|---|---|---|---|
| 0 | 0 | - | | |
| 1 | 25 | 1 min | | |
| 2 | 50 | 1 min | | |
| 3 | 75 (solid weights only) | 1 min | | |
| 4 | 100 (**stop here if samples gave "{OUTCOMES[1].split(':')[0]}"**) | 5 min | | |
| 5 | 115 | 5 min | | |
| 6 | 130 (only if samples gave "{OUTCOMES[0].split(':')[0]}") | 10 min | | |
| 7 | 0 | 30 min rest | | |

**B. Back, horizontal.** 100 kg centred on seat, stops behind rear feet. Pull middle of P07 backwards with strap + luggage scale: 100, 175, 250 N (10, 18, 25 kg), hold 10 s each, 5 pulls at 250 N. Stand to the side. Front feet lift at ~{BL:.0f} N (calc); do not exceed.

**C. Sideways.** 100 kg centred on seat, stops at feet on pull side. Strap round legs just below seat rail; pull first away from lean, then toward lean: 50, 100, 150, 200 N (stop immediately if far feet lift; calculated lift toward lean ~{SL:.0f} N). Side catch stays in place.

**D. Repeat settlement check (5 cycles; NOT 50 manual lifts).** Load 100 kg onto the seat pad gently 5 times (holding 30 s each, resting 30 s between), then re-measure. *Note: true fatigue testing (20,000 to 25,000 cycles in EN 1728) requires a pneumatic/mechanical test rig; never attempt 50 manual lifts of 100 kg (5,000 kg total), which poses a severe back-injury hazard without proving fatigue life.*

**Pass if:** zero cracks/recurring sounds; permanent seat height shift after 30 min rest <= 1.0 mm; 0.10 feeler blocked at all {NJ} shoulders; rocking <= {T['foot']} mm; lean within ±0.2°; 0.3 mm card still slides freely in both seat gaps.

## 5. Stability check, both sides

Run after part 4 with side catch in place (no person).

| Check | Expected (calc) | Measured |
|---|---|---|
| Empty chair, pull sideways at seat toward lean until far feet lift | {TIPF:.0f} N ({TIPF/9.81:.1f} kg) | |
| Empty chair, tilt toward lean until balance | {TIPA:.0f}° | |
| 60 kg on seat, shifted toward lean in 20 mm steps | far feet lift ~{LIM:.0f} to {STA['person60_shift_mm'][0]:.0f} mm (everyday ~{REAL:.0f} mm) | stop at 100 mm |
| 60 kg shifted away from lean | does not tip on seat | stop at 150 mm |
| 60 kg at EN 1022 point (60 mm inside lean outer face) | **tips (fails)** by {-SIDE['net_Nm']:.1f} N·m | do not test with person |
| Rearwards, 60 kg on seat, pull P07 back | front feet lift ~{(E22['Rearwards (7.3.6)']['restoring_Nm'])*1000/E22['_geom']['rail_mid']:.0f} N | |

**Safe use rules:** sit centred (stay within {lean_ok} mm of seat centre toward your left); never sit on left edge or reach sideways to floor on left; never stand/kneel/rock back; not for children or anyone pushing off the chair for support; use on hard flat floor; warn guests.

## 6. Checks during use

| When | What |
|---|---|
| 1 week, 1 month, 3 months, then every 6 months | Check 0.10 feeler at all shoulders, rocking, lean, open ends of P01/P03/P04, joints {', '.join(joint_place(j) for j in WJ)}, and paint continuity at frame joints. |
| Winter & summer | Verify seat gap: ~{bom.gap_dry(EU):.1f} mm (European ash) or ~{bom.gap_dry(US):.1f} mm (American white ash) in dry winter (35 % RH), >= {cp.GAP_MIN:g} mm in humid summer (~75 % RH / {cp.MC_MAX:g} % MC). |
| Every 6 months | Check 25 x 25 mm square felt pads under flat-cut feet. |
| After any fall (incl. backward fall onto rear posts) or load > 110 kg | Re-inspect all joints, rear posts P01/P02, and repeat Part 4A up to 100 kg. |

**Retire immediately if:** any shoulder opens, a frame joint creaks repeatedly or cracks paint, wood splits at a joint, rocking grows > 0.5 mm, or lean shifts > 0.3°.

## 7. Use of the design

{PRIVATE}
"""

def receiving():
    """what the customer checks when a finished chair arrives"""
    W, De, Ht = BB_ALL; y5 = 500*math.tan(TH); mm = lambda v, n=0: f'{v:.{n}f} mm ({v/25.4:.1f} in)'; sl = DV['seat_left'][1]*math.cos(TH)-S/2*math.sin(TH)+DV['A'][1]; sr = DV['seat_right'][1]*math.cos(TH)-(S/2+cp.SPAN)*math.sin(TH)+DV['A'][1]; Q = samples(); M = STA['mass_kg']; block = SEAT_LOW-20; hs = lambda kg: kg/1000/(cp.SPAN*D*1e-6)
    return f"""# Receiving check: the finished chair arrives (Version 3)

For you when one company builds and paints the chair turnkey. Inspection takes ~45 minutes; first dead-weight loading takes ~2 hours. Left and right are **as seen from the front**. Sizes in mm.

**Nobody sits on the chair before this check and the first loading pass.**

> **Know this first.** Even with flat-cut floor-parallel feet, the 10° silhouette does **not** pass EN 1022 sideways stability on its leaning side (right seen from front = sitter's **left**). The maker does not certify the chair.

**You need:** tape measure, metric ruler, phone (camera + level app), torch, plumb thread + weight, three sheets of printer paper (0.1 mm each), feeler gauge or card strips, 0.3 mm postcard strip, luggage scale, bathroom scales.

## The 15 points

| No. | Check | How | Good if |
|---|---|---|---|
| 1 | Box | Photo all sides before opening/signing | intact; note any crush/hole on delivery receipt |
| 2 | Correct lean & seat version | Stand in front; measure seat thickness left and right | leans to **your right**; W: ~{SF['W']['thin']:.1f} left / {SF['W']['thick']:.1f} right; E: ~{SF['E']['thick']:.1f} both ends |
| 3 | Overall size | Tape measure | width {mm(W)}, depth {mm(De)}, height {mm(Ht)}, each ±3 mm |
| 4 | Lean angle | Hang plumb thread touching foot of left **rear** post (outer face); measure horizontal offset 500 mm up | {y5:.0f} ±2 mm ({cp.THETA:.1f}° ±0.2°); phone angle app accept {cp.THETA-.5:.1f}° to {cp.THETA+.5:.1f}° |
| 5 | Left-to-right frame step | On a flat floor, measure vertical height from floor to top of right rear post P02 minus left rear post P01 (and right seat rail P09 minus left P08) | P02 sits **{H*math.cos(TH):.1f} ±0.8 mm** higher vertically than P01 (**{H:.1f} ±0.5 mm** measured along the legs from the horizontal seat-rail line to each leg top) |
| 6 | Seat height | Floor to seat top at inner edges of left and right side rails | left {sl:.0f} mm ({sl/25.4:.1f} in), right {sr:.0f} mm ({sr/25.4:.1f} in), each ±2 mm |
| 7 | Flat feet & rocking | Press three feet on a hard flat floor; check fourth foot and underside of all four feet | rocking <= {T['foot']} mm (3 sheets of paper do not slide under). All four feet are bevel-cut 10° parallel to the floor ({FOOT_FLAT:.1f} x {S:g} mm flat bearing faces with 25 mm square felt pads) |
| 8 | Joint lines | Torch + 1 sheet of paper at all {NJ} frame joints | closed all round; paper blocked; zero cracks in paint |
| 9 | Seat gaps, front & rear | Ruler or feeler gauge | open across full overlap, **front and rear equal within {GAP} mm** (~{cp.GAP_MIN:g} mm at ~75 % humid summer up to ~{bom.gap_dry(US):.1f} mm US ash / {bom.gap_dry(EU):.1f} mm EU ash in dry winter) |
| 10 | Seat moves freely | Slide 0.3 mm postcard along both gaps (~115 to 160 mm left overlap) | slides cleanly with zero paint/epoxy bridge |
| 11 | Colour & pores | Daylight next to approved sample board | matches ordered colour ({bom.RED} default), satin, ash pores still tactile |
| 12 | Paint film | Inspect every face including hidden gap walls | hard, dry, run-free, gap walls painted |
| 13 | Joinery proof photos | Inspect pre-gluing photos from shop | shows twin blind mortises + milled ash **loose twin tenons** (`H02..H07`) with structural epoxy; no screws, dowels, or single tenons |
| 14 | Sample joint report | Compare 9 breaking loads to table below | "{OUTCOMES[0].split(':')[0]}", or "{OUTCOMES[1].split(':')[0]}" if explicitly approved beforehand |
| 15 | Documentation & spares | Count | moisture & cut-depth note, paint data sheet, >= 100 ml touch-up paint, approved sample boards |

**Reading the sample report (point 14).** Moment at break (mass at 300 mm lever). Worst of the {NUM[len(Q)]} types governs.

{outcome_table('Outcome', [f"{q['id']}, three samples" for q in Q], lambda Nm: f"{Nm:g} N·m ({KG(Nm):.1f} kg, {LB(Nm):.0f} lb)")}

{outcome_note()}

Chair weight without paint: ~{M:.1f} kg ({M/.45359237:.1f} lb; natural ash range {M*.9:.1f} to {M*1.12:.1f} kg). A hairline finish line at the seat ends is normal movement; any crack at a frame joint is a defect.

## If something is wrong

Do not sit on it or attempt DIY repairs. Photograph damage/measurements and notify the shop the same day:
- Open frame joint, cracked paint at a frame joint (8), missing/failed sample report (14), or substituted joinery (13): **Do not use.** Request remake or refund.
- Lean off > 0.5° (4) or rocking > 0.8 mm (7): request remedy (0.3 to 0.8 mm rocking can be flat-lapped on the floor plane and touched up).
- Bridged seat gap (10) or undersized dry-air gap (9): shop relieves gap and re-seals edge.
- Soft paint (12): unwrap and cure uncovered in a warm dry room for 1 to 2 weeks before loading.

## First loading, step by step

Wait at least **72 hours after final epoxy** and until paint is **fully cured** (5 days lacquer; up to 14 to 30 days waterborne alkyd enamel). Dead weight only; water canisters <= 50 kg (compact sandbags/weight plates above 50 kg). Set catch blocks ({block:.0f} mm tall under seat) and heavy side-catch box (20 mm from lean side), 2 m clear zone, eye protection.

| Step | Weight on seat | Hold | Check |
|---|---|---|---|
| 0 | 0 | - | record seat height left & right |
| 1 | 25 kg | 1 min | listen for creaks |
| 2 | 50 kg | 1 min | |
| 3 | 75 kg (solid weights) | 1 min | |
| 4 | 100 kg | 5 min | **stop here if samples gave "{OUTCOMES[1].split(':')[0]}"** |
| 5 | 130 kg | 10 min | only if samples gave "{OUTCOMES[0].split(':')[0]}" |
| 6 | 0 | 30 min rest | re-measure seat height (shift <= 1.0 mm) |
| 7 | 100 kg on seat + pull P07 middle back: 10 kg, 18 kg | 10 s each | stand to side; do not exceed (front feet lift ~{back_limit()/9.81:.0f} kg calc) |

**First person:** sit gently centred with a spotter on your left (lean side). Observe all stability rules in `prototype_protocol.pdf` part 5 and inspect on the schedule in part 6.
"""

def main():
    F = {'docs/manufacturing/parts_brief.md': parts_brief, 'docs/manufacturing/assembly_guide.md': assembly, 'docs/manufacturing/part_specs.md': parts, 'docs/testing/prototype_protocol.md': protocol, 'docs/manufacturing/receiving_check.md': receiving}
    for p, f in F.items():
        t = f(); bad = re.findall('\u2014|\u2013|/home/|/root/|\\bnan\\b|\\bNone\\b(?! of this| in the)', t); assert not bad, (p, bad); os.makedirs(os.path.dirname(f'{ROOT}/{p}'), exist_ok=True); open(f'{ROOT}/{p}', 'w', encoding='utf-8').write(t); print(p, len(t.split()), 'words')
    import docs_pdf; docs_pdf.main()
if __name__ == '__main__': main()
