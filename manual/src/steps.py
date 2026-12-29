"""Build steps of the manual. Same order and numbers as docs/manufacturing/assembly_guide.md (Version 3: loose twin tenons + structural epoxy + flat-cut 10 deg feet)."""
import build_manual as B, chair_params as cp, shopping as SH
H = B.H
G = f'{cp.SEAT_GAP:g}'
STEPS = [
 dict(k='check', title='Check what the wood shop sent', time='30 minutes', who='one person', parts='all',
  imgs=[('film_check', 'All parts laid out in rows with their numbers', '')],
  body='''<ol><li>Let the parts rest for a week in the room where you will glue: 18 to 22 °C, 40 to 55 % humidity.</li><li>Lay out all 12 ash parts, 28 chair loose tenons (H02 to H07), 30 test loose tenons, and 6 seat Dominos (H01). Only P10 and P11 are identical. Confirm all four foot ends are bevel-cut 10.0° flat to the floor.</li><li>Sight down every bar. Reject any bowed more than 0.3 mm or with a knot within 40 mm of a joint.</li><li>Mark part IDs in pencil inside a mortise (never on a face you will oil) and tag outer faces with tape.</li><li>Measure all seven rails: 340.0 mm within 0.1. Between its bare angled ends, the seat must be 0 to 0.2 mm shorter than P05 and P06. Check the shop’s moisture and cut-depth note against the 14 % MC table.</li></ol>''',
  gate='All bars measure 30.0 mm within 0.1 and feet are cleanly bevel-cut 10.0°. With a steel rule from the foot long-edge datum to mortise centres: P01 at 280, 430 and 783 mm; P02 at 280, 364.8, 430 and 719.8 mm. Ask the shop for its CNC check sheet.'),
 dict(k='test', title='Epoxy loose tenons and break nine sample joints', time='2 hours across 2 days, then 72 h epoxy cure', who='one person', parts='sample pieces TP1 to TP8 + 30 loose tenons',
  imgs=[('film_test', 'A sample joint in the vice with a bucket hanging 300 mm from the joint', '')],
  body=f'''<p>This is the most important step in the guide. Your 9 samples verify real-world ash + epoxy strength before you glue the chair.</p><div class="how"><h4>How to glue with slow-set structural toughened epoxy</h4><ul><li>Use West System G/flex 650 (or 105/206 + 406 colloidal silica): 45 to 60 minutes open time, zero water swell, zero PVAc creep.</li><li><b>Bench prep first:</b> glue all loose tenons 25 mm deep into every sample and chair rail end at leisure (zero time pressure), wipe shoulders flush with alcohol, cure 24 h.</li><li>Coat ALL mortise walls, loose-tenon cheeks AND rounded top/bottom tenon edges (about 5 g mixed epoxy per joint). Never flood mortise bottoms.</li><li>Cure 24 h between stages; 72 h at 21 °C before breaking samples or proof-loading.</li></ul></div><ol><li>Three samples each of J09, J01 and J03. After bench-epoxying tenons into the sample rails/stubs, glue J01 and J03 in two stages: insert a <b>polypropylene-taped or HDPE G11 plug (NEVER wax!)</b> into the open mortises, epoxy the short stub first, pull G11 at gel stage (2 to 3 h), then epoxy the long rail next day. Cure 72 h at 21 °C.</li><li>Clamp the leg piece upright in a vice (J01 with the <b>open 7 mm end UP</b>). Hang a 20 L bucket 300 mm from the shoulder with a <b>solid catch pad <= 30 mm below the bucket bottom</b>. Wear eye protection; keep feet clear.</li><li>Add 1 kg every 10 s up to half expected load, then 0.5 kg steps (0.25 kg for J03). Use dry sand or weight plates above 10 kg.</li><li>Weigh total hanging mass at break. Moment (N·m) = mass (kg) x 2.943.</li></ol><p>Full test sheet: <a href="{{PROTO_PDF}}" target="_blank" rel="noopener">prototype_protocol.pdf</a>, part 2.</p>{{OUTCOMES}}''',
  gate='{GATE_SAMPLE}'),
 dict(k='dry', title='Dry-fit every loose tenon and bench-glue into rail ends', time='1 to 2 hours', who='one person, a helper helps', parts='all parts, loose tenons H02 to H07, jigs',
  imgs=[('film_dry_a', 'Checking a loose tenon fit beside its mortise', ''), ('film_dry_b', 'Left side frame clamped on the jig board, 400 mm across, diagonals equal', '')],
  body='''<ol><li><b>Functional slip-fit check (no ±0.03 mm lab pins needed):</b> push each loose tenon pair (H02 to H07) by hand into its rail end mortises first, then push the rail into its post mortises.</li><li>Target epoxy fit is 0.20 mm total thickness clearance (5.80 in 6.00; 4.80 in 5.00 on J01/J07; accept 0.14 to 0.30 mm). Verify with feeler gauges: a <b>0.10 mm feeler</b> slips beside one cheek and a <b>0.35 mm feeler</b> does NOT enter.</li><li>Too tight: sand loose-tenon cheeks evenly with P180 on a block. Never sand a rail shoulder.</li><li>Over 0.35 mm: toughened epoxy still holds strongly up to 0.50 mm, or bond an ash veneer shim to one cheek.</li><li>Assemble jigs G01 to G04 on their CNC 6 mm beech dowels (notice double-stacked G02 and rear overhang support G12), test-clamp both side frames (400.0 mm width, diagonals equal within 0.4 mm), and dry-assemble the whole chair. Then bench-epoxy all 28 chair loose tenons 25 mm into the 7 rail ends and cure 24 h.</li></ol>''',
  gate='Every shoulder blocks a 0.10 mm feeler gauge, every loose tenon pair slips smoothly by hand (0.10 feeler enters, 0.35 blocked), and all 28 chair tenons are bench-epoxied into their rail ends.'),
 dict(k='left', title='Epoxy the left side frame', time='30 minutes work, overnight cure', who='one person', parts='P01, P03, P08, P10',
  imgs=[('film_left_a', 'Epoxy coated onto the loose twin tenons of the stretcher', ''), ('film_left_b', 'Left frame clamped on G01 with poly-taped G11 dummy plugs in place', '')],
  body='''<p><b>Slow-set structural epoxy gives 45 to 60 minutes open time at 21 °C</b>, so work calmly and accurately. Line G01/G02/G03 with clear polypropylene packing tape first.</p><ol><li>Wrap both G11 dummy plugs smoothly in <b>polypropylene packing tape</b> (or use bare HDPE). <b>NEVER apply wax to G11</b>, because wax ruins stage-2 epoxy bonds. Push the long thin plug into P03 (J01) and the short plug into P01 (J03).</li><li>Coat all post mortise walls and projecting loose-tenon cheeks AND rounded top/bottom edges with mixed structural epoxy (~35 g batch).</li><li>Slide P10 (stretcher) and P08 (seat rail) into rear post P01, then slide front leg P03 onto both evenly.</li><li>Lay the frame <b>outer face down</b> on G01, P01 against fence G03, both flat-cut feet pressed squarely against double-stacked fence G02.</li><li>Apply two 600 mm screw clamps with cork pads G08. At the seat rail use a clamp with <b>>= 90 mm throat depth</b> to bridge cleanly over the G11 plugs. Firm hand turn closes the shoulders.</li><li><b>Measure immediately:</b> 400.0 mm at feet and seat rail, opening diagonals equal within 0.4 mm.</li><li>Wipe squeeze-out with 99 % isopropyl or denatured alcohol. Pull both G11 plugs straight out at gel stage (2 to 3 hours) and verify the four crossing mortises are spotless.</li></ol>''',
  gate='Width and diagonals checked before gel, no shoulder takes a 0.10 mm feeler gauge, and all four crossing mortises are completely clean.'),
 dict(k='right', title='Epoxy the right side frame', time='30 minutes work, 24 h cure', who='one person', parts='P02, P04, P09, P11',
  imgs=[('film_right_a', 'Right frame clamped on G01', ''), ('film_right_b', 'Both frames side by side: right mortises sit 65 mm lower', '')],
  body='''<p><b>45 to 60 minutes open time with slow-set structural epoxy.</b> Same tape-lined board G01, no dummy plugs needed.</p><ol><li>Lay P02, P04, P09 and P11 <b>outer face down</b> on G01, this time with front leg P04 against side fence G03 (mirror image of left frame).</li><li>Coat all four joints (post mortises, cheeks and rounded tenon edges) with ~35 g mixed epoxy.</li><li>Slide P11 (stretcher) and P09 (seat rail) into P04, then rear post P02 onto both.</li><li>Seat both flat-cut feet firmly against double-stacked G02, fit two 600 mm clamps with cork cauls, check 400.0 mm width and diagonals (<= 0.4 mm), and wipe squeeze-out with alcohol.</li><li>Cure both side frames 24 hours before stage 2, then compare them side by side with feet aligned.</li></ol>''',
  gate=f'Standing side by side on their flat feet, the front/rear rail mortises sit {H:.0f} mm lower on the right frame than on the left frame.'),
 dict(k='seat', title='Pre-paint ONLY the gap edges and prepare the seat', time='1 hour work, then cure', who='one person', parts='P12, six H01, P05, P06',
  imgs=[('film_seat_a', 'Seat masked with BOTH end faces bare, front/rear gap edges painted', ''), ('film_seat_b', 'Six H01 Dominos in seat: outer four lightly waxed, centre two dry', '')],
  body='''<p>Steps 1 to 4 can run during the 72 h sample cure. Verify seat bare length against P05/P06 first.</p><ol><li>Verify bare seat depth against wood moisture on cutting day using the 14 % MC table below (sized so >= 0.3 mm remains even at ~75 % humid summer RH).</li><li>Ease the 4 long arrises of P12 (R0.8) and inner long arrises of P05/P06 (R1, stopping at joint lines). Sand P180, raise grain, smooth.</li><li>Mask all shoulders, tenons, seat slots, <b>BOTH ENTIRE SEAT END FACES (keep both ends 100 % bare wood before closing!)</b>, and top/underside up to 5 mm from front and rear edges. Leave P08 and P09 bare and keep paint out of their 30.0 x 8.30 mm sliding slots.</li><li>Pre-paint <b>ONLY</b> the front/rear edges of P12 (+5 mm wrap) and inner faces of P05/P06 (at most three thin colour coats, <= 0.10 mm/face, no clear coat).</li><li>Remove tape once dry, feather the 5 mm border with P320, and epoxy all six H01 Dominos 25 mm deep into the seat (15 mm projecting; DF 500 users trim Dominos to 38.5 mm). Cure 24 h.</li><li>Rub a tiny smear of silicone-free paste wax ONLY on the protruding wood of the <b>4 outer Dominos (D1, D3, D4, D6)</b>. Zero wax on D2, D5 or bare wood faces.</li></ol>''',
  gate='All six Dominos project 15 mm, both seat ends are completely bare wood, and only the 4 outer Dominos are waxed.'),
 dict(k='rehearse', title='Rehearse stage 2 in closing jig G05', time='20 minutes', who='two people', parts='everything',
  imgs=[('film_rehearse_a', 'Right frame lowered onto the three rails and bare-ended seat', ''), ('film_rehearse_b', 'Chair in closing jig G05 with four 600 mm clamps', '')],
  body=f'''<p>Structural epoxy gives 45 to 60 minutes of open time, so there is no frantic 8-minute race, but one calm dry run verifies every clamp and spacer.</p><ol><li>Rest the left frame on two ~100 mm blocks, inner face up. Insert P05, P06, P07 and bare-ended seat P12.</li><li>Lower the right frame onto all tenons and tap home evenly over scrap wood.</li><li>Lift the chair upright into closing jig G05 (assembled on CNC 6 mm dowels). All four flat-cut feet lock cleanly onto G05’s <b>10° flat-foot seats</b> ({H:.2f} mm step, 24 mm outer stop walls).</li><li>Slip spacer cards of your table gap value into both front and rear seat gaps and test-fit all four 600 mm clamps. <b>Place the middle seat clamp OVER THE TOP OF THE SEAT</b> across P08 and P09 (with cork pads) so it never collides with the low stretchers underneath.</li></ol>''',
  gate='All four flat feet seat dead flush in G05, all four 600 mm clamps fit smoothly (middle clamp over the seat), and every shoulder closes.'),
 dict(k='close', title='Close the chair with structural epoxy', time='30 minutes, overnight in jig', who='two people', parts='both frames, P05, P06, P07, P12',
  imgs=[('film_close_a', 'Epoxy on rail ends and 70 mm centre strip of bare seat end', ''), ('film_close_b', 'Back opening diagonals measured from behind', '')],
  body=f'''<ol><li>Mix ~50 g of slow-set structural epoxy. Coat the left post mortises, projecting tenons of P05/P06/P07, the <b>centre Domino slot D2 in P08</b>, and a 70 mm strip centred on D2 on the bare left seat end (<b>zero epoxy on outer slots D1/D3!</b>). Seat rails and P12.</li><li>Repeat for the right frame (mortises, right tenons, centre slot D5 in P09, 70 mm strip around D5; zero epoxy on D4/D6). Lower the right frame and tap home evenly.</li><li>Lift upright into tape-lined closing jig G05 and tap all four flat-cut feet solidly onto their 10° pads.</li><li>Insert gap cards and fit four 600 mm clamps: two on long pads G07 at P05/P06, one light clamp <b>OVER THE TOP OF THE SEAT</b> across P08/P09, and one at top rail P07. No clamp at the feet.</li><li>Confirm both front and rear gaps match your 14 % MC table (±0.4 mm) and are equal to each other within 0.4 mm, then pull the gap cards.</li><li>Check back opening diagonals (equal within 0.5 mm), wipe squeeze-out cleanly with alcohol, and leave clamped overnight (>= 16 h). Allow 72 h total cure before proof-loading.</li></ol>''',
  gate=f'All four flat feet sit flush in G05, P02 stands {H:.1f} mm higher than P01 along the leg axis, and back diagonals match within 0.5 mm.'),
 dict(k='stand', title='Check the flat-cut feet and the 10° lean', time='20 minutes', who='one person', parts='the chair',
  imgs=[('film_stand_a', 'Flat-cut 10° foot sitting flush on a flat reference surface', ''), ('film_stand_b', '10° gauge G09 against front leg P04', '')],
  body='''<ol><li>Remove clamps, lift the chair straight out of G05, and place it on a dead-flat stone/glass top or the flat back of G01.</li><li>It leans 10.0° to the right (front view) and rests <b>flat on all four bevel-cut feet</b> (30.5 x 30 mm floor-parallel bearing face per foot, ready for 25 mm square felt pads after proof-loading).</li><li>Slide 10° angle gauge G09 against the right face of front leg P04.</li><li>Press down on three feet and slide a feeler gauge under the fourth.</li></ol>''',
  gate='Lean {LEAN} ± 0.2°. Rocking gap under the fourth flat foot <= 0.30 mm (0.3 to 0.8 mm can be flat-lapped on P120 paper; see <a href="#check">Measure</a>).'),
 dict(k='sand', title='Clean up epoxy and round free edges', time='2 hours', who='one person', parts='the chair',
  imgs=[('film_sand_a', 'Sanding seat top to P180 without cutting through pre-painted edge', ''), ('film_sand_b', 'R1 rounding stops sharply at every joint line', '')],
  body='''<ol><li>Pare cured epoxy squeeze-out flush with a sharp chisel or cabinet scraper. Wipe with alcohol to spot hidden smudges before finishing.</li><li>Flush minor joint steps with scraper + P150 on a hard block, then sand all bare faces P180 along the grain (stop short of the pre-painted 5 mm seat-gap wrap).</li><li>Hand-round all free visible arrises (including flat-cut foot perimeters and post tops) to R1, <b>stopping cleanly at every joint line</b> so butt joints stay crisp.</li></ol>''',
  gate='Fingertip feels zero steps at any joint, zero shiny epoxy smudges remain, and all 14 joint lines stay sharp and closed.'),
 dict(k='finish', title='Finish it (choose one of three paths)', time='2 to 3 coats + true full cure (5 to 30 days)', who='DIY brush/roll, oil, or spray booth', parts='the chair',
  imgs=[('film_finish_a', 'Applying thin open-pore coats with paper strips in seat gaps', ''), ('film_finish_b', 'The finished chair', '')],
  body='''<ol><li>Test your finish sequence on the shop’s ash offcuts first.</li><li><b>Do not fill the grain</b> so ash pores stay visible and tactile. Raise grain once and scuff smooth before first coat.</li><li>Tuck thin paper strips into both seat gaps (along the ~115 to 160 mm left overlap) so finish never bridges P12 to P05/P06.</li><li>Apply 2 to 3 thin coats (scuffing lightly with P320 between coats): <b>Path A (best DIY):</b> brush + 100 mm foam-roll waterborne enamel from <a href="#need-paint">What you need</a>; <b>Path B (easiest DIY):</b> hard-wax oil (Osmo 3104 red or black stain + oil; dry oily rags flat outdoors, fire hazard); <b>Path C (factory finish):</b> pro spray booth with open-pore satin lacquer + thin clear satin coat.</li><li>Pull paper strips before the final coat hardens and verify a 0.3 mm card slides cleanly through both gaps.</li><li><b>Respect true full cure before proof-loading:</b> 5 days for EM6500/Hesse lacquer; <b>14 to 30 days</b> for waterborne alkyd enamels (Benjamin Moore Advance, Tikkurila Helmi 30); ~7 days for Osmo oil. Keep 100 ml touch-up paint.</li></ol>''',
  gate='Ash grain remains tactile, finish is fully cured, and a 0.3 mm card slides freely along both seat gaps.'),
 dict(k='load', title='Proof-load safely, fit felt pads, then sit', time='2 hours (>= 72 h after epoxy AND after full paint cure)', who='two people', parts='sandbags/plates, catch blocks, 25 mm square felt pads',
  imgs=[('film_load_a', '100 kg dead weight on seat, side catch box, blocks under seat', ''), ('film_load_b', 'The finished chair', '')],
  body=f'''<ol><li>Measure left and right seat heights. Place two solid wooden catch stacks 20 mm below the seat underside and a heavy catch box 20 mm from the leaning side (right seen from front).</li><li>Load dead weight centred on a 200 x 200 mm pad: 25, 50 and 75 kg (1 min each), then 100 kg (5 min). <b>Stop at 100 kg if samples gave “Weaker than calculated”.</b> Only if “As strong as calculated”, continue to 115 kg (5 min) and 130 kg (10 min).</li><li>Water canisters ONLY up to 50 kg; use compact sandbags, tiles or weight plates above 50 kg. Eye protection; never reach under the seat.</li><li><b>Horizontal &amp; settlement checks (all values inline):</b> keep 100 kg centred on seat with <= 12 mm foot stops. Pull middle of top rail P07 backwards with a luggage scale at <b>100, 175 and 250 N</b> (10, 18, 25 kg; 10 s each, 5 pulls at 250 N; front feet lift near ~300 N; do not exceed). Then strap legs just below seat rails and pull sideways (away from lean, then toward lean) at <b>50, 100, 150, 200 N</b> (stop if far feet lift). Finish with <b>5 gentle 100 kg load/unload cycles</b> (30 s hold each; do NOT attempt 50 manual 100 kg lifts, which risks back injury without proving EN 1728 fatigue). Full checklist: <a href="{{PROTO_PDF}}" target="_blank" rel="noopener">prototype_protocol.pdf</a>.</li><li>Unload, rest 30 min, re-measure seat height (<= 1.0 mm shift), check 0.10 mm feeler at all 14 shoulders, rocking <= 0.30 mm, lean ±0.2°, and stick <b>four 25 x 25 mm square felt pads</b> flat under the bevel-cut feet.</li><li>Sit down gently in the centre with a spotter on your left (the leaning side). Stay within 60 mm of seat centre toward your left.</li></ol>''',
  gate='Zero cracks or recurring creaks, permanent seat shift <= 1.0 mm, all 14 shoulders block 0.10 mm feeler, rocking <= 0.30 mm, and 25 mm square felt pads fitted flat.'),
]


TROUBLE = dict(
    dry=['Loose tenon too tight', 'One tenon binds', 'Loose tenon clearance', 'Shoulder open', 'Seat too long'],
    left=['G11 dummy plug', 'Diagonals of a side frame'],
    stand=['Fourth foot rocks'],
    load=['Paint crack at any frame joint', 'Seat gap closes'],
)
SHEET = ('dry', 'left', 'right', 'close', 'stand')


def trouble():
    md = (B.ROOT/'docs/manufacturing/assembly_guide.md').read_text()
    t = md[md.index('## When something is off'):]
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in t.splitlines() if l.startswith('|')][2:]; used = set(); out = {}
    for k, names in TROUBLE.items():
        for n in names:
            r = [x for x in rows if x[0].startswith(n)]; assert len(r) == 1, (n, len(r), [x[0] for x in rows]); used.add(r[0][0]); out.setdefault(k, []).append(r[0])
    assert len(used) == len(rows), [r[0] for r in rows if r[0] not in used]; return out


def moisture():
    md = (B.ROOT/'docs/manufacturing/assembly_guide.md').read_text()
    t = md[md.index('**Depth'):]
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in t[:t.index('Paint takes')].splitlines() if l.startswith('|')]
    head, body = rows[0], rows[2:]; assert len(body) == 4, body
    r = ''.join(f'<tr><td>{x[0]}</td>' + ''.join(f'<td class="num">{c}</td>' for c in x[1:]) + '</tr>' for x in body)
    return f'<details class="line"><summary>Seat depth and gap for your wood (14 % MC / ~75 % RH)</summary><div><div class="scroll"><table class="moist"><thead><tr><th>{head[0]}</th>' + ''.join(f'<th class="num">{h}</th>' for h in head[1:]) + f'</tr></thead><tbody>{r}</tbody></table></div><p class="cap">Gap is per side (front and rear) after painting, sized so >= 0.3 mm remains even at 14 % MC (~75 % summer humidity).</p></div></details>'


def render(tokens, outcomes=''):
    out = []; T = trouble()
    all_tok = {**tokens, 'PROTO_PDF': SH.hosted('prototype_protocol.pdf'), 'ASM_PDF': SH.hosted('assembly_guide.pdf')}
    for i, s in enumerate(STEPS, 1):
        k = s['k']; figs = ''.join(f'<figure>{B.img(f"renders/web/{f}.jpg", alt, 1100, 78)}{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>' for f, alt, cap in s['imgs'])
        body, gate = s['body'].replace('{OUTCOMES}', '').replace(' — ', ': ').replace('—', ': '), s['gate'].replace(' — ', ': ')
        for a, v in all_tok.items(): body, gate = body.replace('{'+a+'}', v), gate.replace('{'+a+'}', v)
        extra = f'<details class="line"><summary>What the bucket tells you</summary><div>{outcomes}</div></details>' if '{OUTCOMES}' in s['body'] else ''
        extra += moisture() if k == 'seat' else ''
        tr = ''.join(f'<dt>{a}</dt><dd><span>{b[0].upper()+b[1:]}.</span> {c}</dd>' for a, b, c in T.get(k, []))
        extra += f'<details class="line"><summary>If something is off</summary><div><dl class="off">{tr}</dl></div></details>' if tr else ''
        sheet = ' <a href="#check">Open the measuring sheet</a>' if k in SHEET else ''
        out.append(f'''<article class="step" id="step-{k}" data-step="{k}"><p class="n">Step {i} of {len(STEPS)}</p><h3>{s['title']}</h3><p class="meta"><span>{s['time']}</span><span>{s['who']}</span><span>Parts: {s['parts']}</span></p><div class="pics">{figs}</div><div class="do">{body}</div>{extra}<div class="gate"><p><b>Go on only if:</b> {gate}{sheet}</p><label class="tick"><input type="checkbox" data-k="step.{k}"><span>Done and checked</span></label></div></article>''')
    return ''.join(out)


PLAN = [((('Check parts', 'check'), ('assemble jigs on dowels', 'jigs')), (1, 2, 'work'), (3, 7, 'wait')),
        ((('Bench-glue tenons, glue & break 9 samples', 'test'),), (8, 10, 'work'), (11, 13, 'wait'), (14, 14, 'work')),
        ((('Meanwhile: dry fit', 'dry'), ('pre-paint gap edges', 'seat')), (11, 13, 'short')),
        ((('Epoxy side frames', 'left'), ('and seat Dominos', 'seat')), (15, 15, 'work'), (16, 16, 'wait')),
        ((('Rehearse, close chair in G05, check feet', 'rehearse'),), (17, 18, 'work')),
        ((('Clean up, sand, apply finish', 'sand'),), (19, 21, 'work')),
        ((('Finish cures (5 d lacquer; 14 to 30 d alkyd)', 'finish'),), (22, 29, 'wait')),
        ((('Proof load, fit 25 mm felt pads, sit', 'load'),), (30, 30, 'work'))]


TO = lambda k: k if k == 'jigs' else 'step-'+k


def plan():
    n = 35; w = ''.join(f'<span>Week {i}</span>' for i in range(1, 6)); r = ''
    for names, *bars in PLAN:
        b = ''.join(f'<i class="{c}" style="left:{(a-1)/n*100:.2f}%;width:{(z-a+1)/n*100:.2f}%"></i>' for a, z, c in bars); d = f"day {bars[0][0]}" + (f" to {bars[-1][1]}" if bars[-1][1] != bars[0][0] else '')
        r += f'<li><span>{", ".join(f"<a href=#{TO(k)}>{t}</a>" for t, k in names)}</span><span class="days">{d}</span><div class="lane">{b}</div></li>'
    return f'<div class="plan"><div class="weeks" aria-hidden="true">{w}</div><ol>{r}</ol><p class="cap"><i class="work"></i> days with work <i class="short"></i> short jobs in between <i class="wait"></i> waiting. Days count from arrival of parts. Full calendar: <a href="{SH.hosted("assembly_guide.pdf")}" target="_blank" rel="noopener">assembly_guide.pdf</a>.</p></div>'
