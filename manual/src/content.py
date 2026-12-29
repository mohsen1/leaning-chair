"""Text blocks and tables of the manual. Geometry comes from chair_params; results come from fea/*.json."""
import json, math, html
import build_manual as B
import chair_params as cp
M, J, H, t, W, D = B.M, B.J, B.H, B.t, B.W, B.D
esc = html.escape
ROOT = B.ROOT
fx = lambda v, n=1: f'{v:.{n}f}'

def part_list():
    dims = lambda k: {'f': f"{M[k]['box'][1][1]-M[k]['box'][1][0]:.0f} mm", 'e': '340 mm', 'z': '340 mm'}[M[k]['axis']]
    r = [(k, m['name'], dims(k)) for k, m in M.items()] + [('P12', 'Seat', '351 x 337 mm'), ('H01', 'Loose tenons', '6 pieces')]
    return ''.join(f'<li><button type="button" data-id="{a}" aria-pressed="false"><span>{a}</span><span>{b}</span><span>{c}</span></button></li>' for a, b, c in r)
def joint_options():
    nm = {k: m['name'].lower() for k, m in M.items()}
    return ''.join(f'<option value="{j["id"]}">{j["id"]}: {nm[j["rail"]]} into {nm[j["post"]]}</option>' for j in J)
def checklist(key, items):
    return '<ul class="check">' + ''.join(f'<li><label><input type="checkbox" data-k="{key}.{i}"><span>{a}{f"<em>{b}</em>" if b else ""}</span></label></li>' for i, (a, b) in enumerate(items)) + '</ul>'
MEAS = [   # name, how, nominal, tolerance, decimals
 ('Side frame, left: width at the seat rail', 'outside of post to outside of leg', 400, .2, 1), ('Side frame, left: width at the feet', 'same, at the feet', 400, .2, 1),
 ('Side frame, left: difference of the diagonals', 'corner to corner of the opening between rail and stretcher, both ways, subtract', 0, .4, 1),
 ('Side frame, right: width at the seat rail', 'as on the left', 400, .2, 1), ('Side frame, right: width at the feet', 'as on the left', 400, .2, 1), ('Side frame, right: difference of the diagonals', 'as on the left', 0, .4, 1),
 ('Clear width between the front feet', 'measured square to the legs, not along the floor', 340, .3, 1), ('Back opening: difference of the diagonals', 'corner to corner between top rail, rear rail and posts, subtract', 0, .5, 1),
 ('Right front leg above the front rail', 'depth gauge, along the leg', H, .4, 1), ('Right rear post above the top rail', 'depth gauge, along the post', H, .4, 1),
 ('Gap between seat and front rail', 'cards or feeler gauge, at the left end. The target follows from wood and moisture, choose them above', None, .4, 1), ('Gap between seat and rear rail', 'same', None, .4, 1),
 ('Lean of the right front leg P04, in degrees', 'angle gauge G09 on the floor against its right face, or a digital one zeroed on the same floor', B.T, .2, 1), ('Seat height at the left edge', 'floor to seat top', W(15, 445)[1], 1.5, 1), ('Seat height at the right edge', 'floor to seat top', W(355, 445+H)[1], 1.5, 1),
 ('Rocking: gap under the highest foot', 'feeler gauge, on a flat table top or stone slab', 0, .3, 1)]
def gap(species, mc): return max(cp.seat_gap_at(mc, species=species), 0)
def gap_options():
    o = [(sp, mc) for sp in ('American white ash', 'European ash') for mc in (6, 7, 8, 9, 10)]
    return ''.join(f'<option value="{gap(sp, mc):.2f}"{" selected" if (sp, mc) == ("American white ash", 8) else ""}>{sp}, cut at {mc} % moisture</option>' for sp, mc in o)
def measure_rows():
    out = ''
    for a, b, n, tol, dp in MEAS:
        g = n is None; n = gap('American white ash', 8) if g else n
        out += f'<tr><td>{a}</td><td>{b}</td><td class="num"{" data-gap" if g else ""}>{n:.{dp}f}</td><td class="num">± {tol:g}</td><td><input type="number" step="0.1" inputmode="decimal" data-nom="{n:.3f}" data-tol="{tol}" data-dp="{dp}"{" data-gapin" if g else ""} aria-label="{esc(a, True)}"></td><td class="res" aria-live="polite"></td></tr>'
    return out
def principles():
    P = [('Visual balance', 'Everything leans by the same angle except the seat. One level line is enough to tell the eye that the rest is tilted. If the lines leaned by different amounts, the chair would look broken instead of tipping.', 'So we hold the lean to a few tenths of a degree, and let the jigs set it instead of the eye.'),
     ('Negative space', 'There is no bar between the left and right feet. The open gap under the seat is what makes the frame look unable to stand.', 'A bar there would help the corners a lot. We left it out, because it would end the illusion.'),
     ('Proportion', 'In plan the frame is an exact square, 400 x 400 mm. The low stretchers sit 280 mm up the leg, the seat rail 430 mm. One bar size, 30 x 30 mm, does everything.', 'Nothing was thickened for strength. All changes are inside the joints.'),
     ('Structural efficiency', f'Raising one end of the seat costs no extra part and makes the frame stiffer sideways, by about 10 to 50 % in our calculations. The right-hand joints also move {H:.0f} mm apart in height, which leaves room for full-length tenons.', 'We use that room. The right-hand tenons are full length, which is also where the load is highest.'),
     ('Material honesty', 'Solid ash, open grain, plain butt lines, leg ends showing their end grain. Nothing pretends to be something else.', 'Solid wood moves with the seasons. A 1.5 mm gap in front of and behind the seat, and tenons that can slide, let it move without splitting.'),
     ('Ergonomics', 'The seat is 340 mm square, 440 mm high and level to within one degree. The back is a single rail, 30 mm high, with no recline. It is a chair for a meal or a phone call, not for an evening.', 'We changed nothing here. Expect an upright, firm seat.'),
     ('Easy to make', 'The lean needs almost no angled cuts. Every bar is cut square, every frame joint is 90°. Only the two ends of the seat are cut at an angle.', f'The whole angle hides in one number: {H:.1f} mm between left and right joint heights. One jig sets it.'),
     ('Order of assembly', 'Because all frame joints are square, the chair can be glued flat on a table in two stages.', 'Stage one is flat and easy to measure. Stage two closes in one direction only, so four clamps are enough.')]
    return ''.join(f'<div><h3>{a}</h3><p style="margin-top:10px">{b}</p><p><strong>What it means for the build:</strong> {c}</p></div>' for a, b, c in P)
L = dict(shop=[('11 square bars, 30 x 30 mm, ash (P01 to P11)', 'tenons and mortises cut, part number in pencil'), ('Seat P12, the version you chose', 'two or three wide boards, grain left to right, arched grain on top. Depth cut to the moisture table'), ('9 sample joints, not glued', 'three each like J09, J01 and J03, from the same boards. You will break them'), ('Offcuts, sanded', 'to test the paint'), ('Wood moisture note', 'measured on the day the seat is cut. The seat depth follows from it')],
 tools=[('4 clamps, 600 mm opening', 'one of them with at least 85 mm reach, such as a parallel clamp, for the seat rail'), ('Steel ruler, 1 m, and calliper', ''), ('Engineer’s square', ''), ('Vice, strong bucket of about 20 litres, cord, dry sand, luggage scale, eye protection', 'for the sample joints. A 10 litre bucket is too light for J09'), ('Two blocks about 100 mm high, wood for stacks and thin stops, a strap, a plywood pad of about 200 mm with foam', 'to close the chair and for the load test'), ('Weights, 130 kg in all', 'sandbags, tiles or weight plates. Water only for the first 50 kg'), ('Scraper, waxed paper or cards of 0.3 to 3 mm', ''), ('Feeler gauge', ''), ('Mallet and a block of scrap wood', ''), ('Glue brush, 5 mm or less, thin wood sticks, damp cloths, a timer', 'the mortises are only 5 and 6 mm wide'), ('Sharp chisel, small plane, thin blade, flat paint brush', 'to fit the joints and the seat, and to paint the hidden faces'), ('Flat surface, about 60 x 50 cm', 'stone or glass worktop, or the back of the jig board'), ('Gloves, and P2 mask for sanding', '')],
 mat=[('Wood glue, D3 or D4', 'Titebond III, 473 ml, or Kleiberit 303.0'), ('6 beech loose tenons, 8 x 40', 'Festool Domino 494940. Smallest pack holds 130'), ('Red wood lacquer, RAL 3020, satin, and a clear satin lacquer', 'water-based, both from one maker, about 1 litre of red. For spraying'), ('Or: red hard-wax oil, 375 ml', 'Osmo 3104 Flame Red, for a brush at home. For the original look: black stain and clear matt lacquer'), ('Sandpaper P120, P150, P180 and P320', 'P120 for the feet, P320 between coats'), ('Paste wax, a strip of ash veneer', 'wax for sliding tenons and dummy tenons, veneer for a loose joint'), ('Plywood 18 mm, 2 pieces 1000 x 500, 3 mm cork, screws 4 x 30 (9) and 4 x 50 (8)', 'for the jigs'), ('Masking tape, packing tape', ''), ('4 felt discs, 1 mm thick, 26 to 28 mm', 'optional, they do not show')])
FRAG = {}
def F(k): 
    if k not in FRAG: B.missing.append('text:'+k); return '<p class="cap" style="border:1px dashed currentColor;padding:14px 16px;max-width:52ch">Still to come in the finished manual.</p>'
    v = FRAG[k]; return v() if callable(v) else v
R = dict(hero='renders/web/hero.webp', exploded='renders/web/exploded.webp')

# ---------------------------------------------------------------- fixed text blocks
def table(head, rows, num=(), cap='', cls='stack'):
    th = ''.join(f'<th{" class=num" if i in num else ""}>{h}</th>' for i, h in enumerate(head))
    tr = ''.join('<tr>' + ''.join(f'<td{" class=num" if i in num else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="scroll"><table class="{cls}">{f"<caption>{cap}</caption>" if cap else ""}<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
FRAG['measure_help'] = '''<div class="two" style="margin-top:44px"><div><h3>If a side frame is out of square</h3><p style="margin-top:10px">While the glue is wet, move the clamps a little so that they pull along the longer diagonal, and measure again. Once the glue has set, do not force it. A frame that is 1 mm out will rock, and the closing step will be tight.</p></div><div><h3>If the finished chair rocks</h3><p style="margin-top:10px">First check the floor. Then slide a feeler gauge under the lifted foot. Up to 0.3 mm settles by itself. From 0.3 to 0.8 mm, sand the two feet it rocks on, on P120 paper laid on the flat surface, a few strokes at a time, and keep the foot faces square to the legs. For more than 0.8 mm, find the cause first.</p></div></div>'''
def result(ok, txt): return f'<span class="{"pass" if ok else "fail"}">{txt}</span>'


def cost_table():
    c = json.loads((ROOT/'bom/material_cost.json').read_text()); e = lambda v: f'{v:.0f}'
    return ('<p style="margin:10px 0 14px">Prices seen on supplier pages on 28 December 2026, with VAT. They are from German shops.</p>' + table(['For one chair', 'EUR'], [
        ['Ash for the bars and the sample joints, glue, loose tenons, abrasives, jig plywood', e(c['must'])], ['Shipping, as far as published', e(c['shipping'])], ['<strong>Material</strong>', f"<strong>{e(c['total'])}</strong>"],
        ['Four clamps, angle rule, square and feeler gauge, if you own none', e(c['tools_hand'])], ['Renting a Domino machine, only if the shop does not cut the seat slots', e(c['tools_machine'])]], num=(1,), cls='')
        + '<p class="cap" style="margin-top:12px"><strong>Not included, because we found no price:</strong> the paint, the wide seat boards, the wood shop’s work, a vice, weights, and a few small tools. The shop’s work will probably be the largest cost. Ask for a quote first. The shop brief in <code>docs/manufacturing</code> is written for that.</p>')
FRAG['cost_table'] = cost_table
FRAG['fidelity_tables'] = lambda: '<div class="two" style="margin-top:56px"><div><h3>The sources disagree</h3><div style="margin-top:14px">' + table(['', '3D model', 'FRAMA page', 'Data sheet 2020', 'We build'], [['Height', '793', '790', '795', '793'], ['Width', '544', '450', '540', '544'], ['Depth', '400', '400', '400', '400'], ['Seat height', '438 to 443', '440', '450', '438 to 443'], ['Lean', '10.0°', '9.5° (name)', 'about 9.65° (drawing)', '10.0°']], cls='', cap='Millimetres') + '''</div><p style="margin-top:16px">The 450 mm width on the web page cannot be right for this shape. We measured the data sheet drawing: its width arrow is drawn too short, which may be where the wrong number comes from.</p></div>
<div><h3>FRAMA contradicts itself</h3><p style="margin-top:14px">The 3D file and the photographs on today’s product page do not show quite the same chair. In the photos the lean is about 9.1°, the low stretchers sit 12 to 14 mm higher, the seat about 7 mm higher, and the seat is a thinner, even board. The 2020 data sheet looks more like the photos.</p><p>We do not know why. FRAMA may have changed the chair at some point, or the 3D file may be a simplified model. We follow the 3D file, because it is the only source with every dimension. The seat is yours to choose, see <a href="#seat">The two seats</a>.</p></div></div>
<h3 style="margin-top:56px">Where our chair can look different</h3><div style="margin-top:14px">''' + table(['Point', 'We build', 'Compared with FRAMA’s photographs'], [
    ['Lean', '10.0° as in the 3D file', 'about 12 mm further over at the top of the back'],
    ['Seat board', 'your choice: wedge as in the 3D file, or even board as in the photos', 'the wedge looks up to 6 mm thicker at the right-hand end. The even board looks almost the same, about 2 mm thicker'],
    ['Seat and low stretchers', 'heights as in the 3D file', 'seat about 7 mm lower, stretchers 12 to 14 mm lower'],
    ['Seat grain', 'arched grain on top, as in one FRAMA photo', 'nothing intended'],
    ['Gap before and behind the seat', 'about 1.5 mm. Arched grain moves more than straight grain, so it needs more room', 'a shadow line near the left corners: almost closed in damp air, 2 to 3 mm in dry air'],
    ['Edges and feet', 'rounded by about 1 mm', 'FRAMA’s feet look rounder, about 2 to 4 mm. If you want that, ask the shop for 2 to 3 mm at the feet and the tops of the posts'],
    ['Joint lines', 'closed. The paint goes over them in one film', 'on the black chair you see them as fine dark lines. Under solid paint they almost disappear'],
    ['Colour', 'bright red with open pores', 'red instead of black stain under clear lacquer. You still see and feel the grain, but less strongly'],
    ['Maker’s plate under the seat', 'none, it carries the makers’ names', 'only from below']]) + '</div>'
FRAG['limits'] = lambda: '''<div class="two"><div><h3>What we assumed</h3><ul class="plain"><li>The 3D model on the product page is dimensionally right. We could not measure a real chair.</li><li>Ash with average strength, dried to 8 or 9 %, straight grain, no knots in the legs.</li><li>Joints cut to size and glued fully. A dry patch in one joint is not covered.</li><li>One sitter of up to 110 kg, sitting, on a flat floor.</li><li>The hidden joints are ours. How FRAMA joins its corners is not published.</li></ul></div><div><h3>What nobody knows yet</h3><ul class="plain"><li>The real strength of your joints. No published test uses 30 mm ash bars with these tenons. Tests by different laboratories differ by a factor of almost three, mostly because of fit and gluing. That is why the sample joints must be broken first. Nine samples show how good the gluing is. They cannot promise that every corner of the chair is equally good.</li><li>How the chair ages. We found no fatigue data for ash joints and used general wood data.</li><li>Whether a test house would pass or fail it. We read public parts of the standards, not the full paid text.</li><li>How the paint will look on your wood. Ask for painted samples or test it on offcuts.</li></ul></div></div>
<h3 style="margin-top:56px">Look after it</h3><p style="margin-top:12px">Check the corners after one week, one month and three months, then twice a year: hold the seat rail and the leg and push in all directions. If a corner clicks, opens a line, or moves, stop using the chair and have it repaired properly. Do not just run glue into the open line.</p>
<h3 style="margin-top:56px">What is in the repository</h3><div style="margin-top:14px">''' + table(['Folder', 'What it is for'], FILES, cls='') + '</div>'
FILES = [['cad/', 'STEP files: the whole chair and one file per part'], ['drawings/', 'Dimensioned drawings (PDF, A3) and full-size DXF outlines'], ['cnc/', 'Position and size of every cut, per part'], ['bom/', 'Parts list'], ['jigs/', 'Drawings and files for the three jigs'], ['docs/', 'Shop brief, assembly guide, arrival check, test plan, and the engineering reports'], ['export/', 'GLB and USDZ models'], ['src/, fea/', 'The programs and results, to repeat or change the calculations'], ['research/', 'Standards, wood data, joints and design history, with sources']]

_fe = json.loads((ROOT/'manual/build/fe.json').read_text()) if (ROOT/'manual/build/fe.json').exists() else dict(cases=[])
FRAG['fe_options'] = lambda: ''.join(f'<option value="{i}">{esc({x["id"]: x["plain_name"] for x in cases()}.get(c["id"], c["name"]))}</option>' for i, c in enumerate(_fe['cases']))
FRAG['fe_scale'] = 'Stress along the grain. Average ash fails at about 50 squeezed and 105 bent. Bright spots in inner corners are partly a side effect of the calculation.'
FRAG['fe_img'] = lambda: B.img('renders/web/stress_view.jpg', 'The chair under a strong push against the back, colours show the stress', 1000, 80)
def static_parts():
    return table(['Part', 'Name', 'Size and cuts'], [[p['id'], p['name'], '<br>'.join(f'<b>{k}:</b> {v}' for k, v in p['spec'])] for p in B.part_specs()], cls='')
def static_joints():
    return table(['Joint', 'Goes into', 'Two tenons, each', 'Two mortises, each'], [[j['id'], f"{j['rail']} into {j['post']}", f"{j['T']:g} x {j['TH']:g} x {j['length']:g} mm, {j['pitch']:g} mm apart", f"{j['mdepth']:g} mm deep"] for j in J], cls='')
FRAG.update(static_parts=static_parts, static_joints=static_joints)
import steps as _st

FRAG['n_samples'] = 'nine'

# ================================================================= results, read from the calculation files
def _load(p):
    f = ROOT/p
    if f.exists(): return json.loads(f.read_text())
    B.missing.append(p); return {}
SUM = _load('fea/summary.json')
if 'cases' not in SUM: B.missing.append('fea/summary.json: cases'); SUM = {}
STABJ = _load('fea/global/stability.json')
STABJ = STABJ.get('10', STABJ)
def pct(v): return f'{int(v+.5)} %'
def usecls(u): return 'pass' if u < 70 else ('' if u < 95 else 'fail')

# ---- jigs
FRAG['jig_lead'] = 'They come from two sheets of 18 mm birch plywood, 1000 x 500 mm each. The jigs hold the right angles and the 65.24 mm step, so your eye does not have to.'
def jigs():
    J = [('film_jig_board', 'Flat board with fences', 'G01 to G04', 'One board for both side frames. All feet push against the long fence, the first leg against the side fence. That makes every corner square. Its back is also the flat surface on which you check the feet.'),
         ('film_jig_closing', 'Closing jig', 'G05, G06', f'Two plates cut as one stack, joined by two spacers. The step of {H:.2f} mm between left and right feet creates the 10° lean. In the jig the legs stand upright. The chair leans only when it stands on the floor.'),
         ('film_jig_gauge', 'Angle gauge and pads', 'G07 to G11', 'A 10° gauge to check the lean, long pads that spread the clamps, small pads for each clamp jaw, and waxed dummy tenons that keep glue out of open mortises.')]
    r = ''.join(f'<div><figure class="jig">{B.img(f"renders/web/{f}.jpg", t, 900, 78)}</figure><h3 style="margin-top:16px">{t}</h3><p class="cap" style="margin:4px 0 8px">Parts {g}</p><p>{x}</p></div>' for f, t, g, x in J)
    tips = '''<details style="margin-top:40px"><summary>How to build the jigs</summary><div><ol class="plain"><li>All sizes are in <code>jigs/jig_drawings.pdf</code>. Print or plot the 1:1 outlines (<code>jigs/dxf</code>), or let the wood shop cut the parts together with the chair.</li><li>Cut both closing plates as one stack. Measure the step with a calliper: 65.24 mm, within 0.10.</li><li>Glue and screw everything: 4 x 30 for the fences, 4 x 50 for the spacers of the closing jig. Fix the long fence first. Set the side fence square to it with the 3-4-5 method: 300 mm along one, 400 mm along the other, 500 mm across.</li><li>Cover every place near a joint with packing tape. Glue does not stick to it.</li><li>Glue 3 mm cork to the pads.</li><li>Dummy tenons: two pieces from a 30 x 30 ash offcut, sizes on sheet J95-03. One has two long, thin tongues for P03, the other two short ones for P01. Wax them well.</li></ol></div></details>'''
    return f'<div class="three">{r}</div>{tips}'
FRAG['jigs'] = jigs

# ---- joints
FRAG['joint_figs'] = lambda: '<div class="two" style="margin-top:48px">' + B.fig('renders/web/detail_twin_tenon.jpg', 'A rail end with two thin tenons in front of a post with two mortises', 'Two thin tenons side by side. They have twice as much glued side area as one thick tenon.') + B.fig('renders/web/detail_section_front_left.jpg', 'Cut through the front left corner', 'Cut through the front left corner. The front rail’s pair runs deep, the side rail’s pair stops just in front of it.') + B.fig('renders/web/detail_front_left_exploded.jpg', 'Front left corner pulled apart', 'The same corner pulled apart, seen from inside the chair.') + B.fig('renders/web/detail_seat_tenons.jpg', 'The seat with its six loose tenons', 'The seat hangs on six loose tenons. The outer slots in the side rails are longer, so the seat can swell and shrink.') + '</div>'
def why_joint():
    t = table(['Solution', 'Why chosen or rejected'], [
        ['<strong>Two thin tenons side by side</strong>', 'Chosen. Twice the glued area of a single tenon, nothing visible, and the best strength we found with a kind of joint that has been tested'],
        ['Three 4 mm tenons at the short joint of the rear left corner', 'By calculation about 20 % stronger at the weakest spot, also invisible. Not taken, because we found no test of such a joint. An option if your J03 samples come out too weak'],
        ['One 10 mm tenon', 'Our first version. Easier to cut, but about 30 % weaker. In the hardest test five joints would have been overloaded, one of them by 40 %. With two tenons it is only the rear left corner, by 8 %'],
        ['Two loose tenons, 6 x 40, side by side', 'Fallback if the shop has no CNC machine. Weaker, because each tenon has two glue joints and is a little shorter'],
        ['Dowels', 'Weaker and less forgiving. The holes leave little wood in a 30 mm leg'],
        ['Hidden screws or cam fittings', 'Need a 10 to 15 mm hole through half the leg, and loosen under changing load'],
        ['Steel or carbon rods', 'No rod fits a 30 mm leg with the wood cover and glue length that the design rules ask for'],
        ['Tenon through the leg', 'Strong, but you would see its end. The original shows none']])
    return f'<details style="margin-top:48px"><summary>Why this joint, and what we rejected</summary><div>{t}<p style="margin-top:16px">The gain is partly confirmed by real tests. In a published study on beech corners, joints with two tenons held 1.5 to 1.7 times as much as joints with one. Our calculation was more optimistic than that, so we only count on 80 % of what it says. (Hajdarević and others, BioResources 15(4), 2020.)</p></div></details>'
FRAG['why_joint'] = why_joint

# ---- stability table from the engineering file
def stab_rows():
    e = STABJ.get('en1022', {}); names = [('Sideways, lean side (7.3.4)', 'Sideways to the right (the sitter’s left)'), ('Corner front, lean side (7.3.3)', 'Front corner on the same side'), ('Sideways, other side (7.3.4)', 'Sideways to the left (the sitter’s right)'), ('Corner front, other side (7.3.3)', 'Front corner on that side'), ('Forwards (7.3.1)', 'Forwards'), ('Rearwards (7.3.6)', 'Backwards')]
    rows = []
    for k, n in names:
        m = e[k]; ok = m['net_Nm'] > 0; rows.append([n, f"{abs(m['net_Nm']):.0f} N·m {'to spare' if ok else 'short'}", result(ok, 'would pass' if ok else 'would fail')])
    return rows
def stability_table():
    rows = stab_rows()
    fx = f'''<div class="two" style="margin-top:32px"><div><h4>Why that side fails</h4><p style="margin-top:8px">The frame leans out over its own feet. At seat height its face is {STABJ['en1022']['_geom']['outer_face_lean']-STABJ['contact']['xR']:.0f} mm further out than the edge the feet stand on. The test puts its load 60 mm in from that face, which is still {STABJ['en1022']['_geom']['outer_face_lean']-60-STABJ['contact']['xR']:.0f} mm outside the feet.</p><p>If a test house measured from the edge of the seat board instead, the chair would just pass. Read the result as “too close”, not as an exact number.</p></div><div><h4>What would fix it</h4><p style="margin-top:8px">Moving the right-hand feet out by about 20 mm, leaning the chair 7° instead of 10°, or about 3.4 kg of steel in the left feet. You would see the first two. The third does not fit inside 30 mm legs. So we changed nothing and warn you instead.</p></div></div>
    <div class="gate" style="background:var(--paper);padding:18px 20px;margin-top:32px;max-width:80ch"><b>In daily use:</b> keep your weight within 60 mm of the middle on that side, about the width of four fingers. Do not push yourself up on the left edge of the seat, do not reach far down to your left, and do not hang a heavy bag there. Placing that side next to a wall removes most of the risk.</div>'''
    return '<h3 style="margin-top:56px">What the European stability test would say</h3><p style="margin:12px 0 20px">EN 1022 puts 600 N (about 60 kg) close to the edge of the chair and adds a small outward push. We calculated the result for this shape. It was not tested.</p>' + table(['Test', 'Margin', 'Result'], rows, num=(1,)) + fx
FRAG['stability_table'] = stability_table

# ---- strength
def cases(): return SUM.get('cases', [])
def top(c):
    """highest use of the average strength: the larger of the two calculation models, all forces together"""
    return c.get('report_use_percent') or max(c['use_percent'], c['combined_worst_use_percent'], c.get('use_of_reduced_strength_percent') or 0)
def topj(c): return c.get('report_joint') or (c['worst_joint'] if c['use_percent'] > c['combined_worst_use_percent'] else c['combined_worst_joint'])
def weak(c): return c.get('report_use_percent_weak_joint') or top(c)/.57
def strength_lead():
    if not SUM: return 'Results are being recalculated.'
    d = {c['id']: c for c in cases()}; worst = max((c for c in cases() if c['id'][0] == 'S'), key=top)
    return f"When a 110 kg person sits still, the hardest-working corner uses about {pct(top(d['U1']))} of its average strength. When they lean back, about {pct(top(d['U2']))}. In the hardest single push of the laboratory tests it is {pct(top(worst))}, and after 25,000 repeated loads {pct(top(d['D1']))}. Both are too much. In sound, straight wood the glued corners give way first."
FRAG['strength_lead'] = strength_lead
def drop_rows(drop):
    out = []
    for x in drop:
        if x['height_mm'] not in (5, 10, 25, 50): continue
        u = [x['use_percent'], x.get('use_percent_second_assumption', x['use_percent'])]; f = [x['force_N']]; hi = max(u)
        out.append([f"{x['height_mm']:g} mm", (f"{min(f)/9.81:.0f} to {max(f)/9.81:.0f} kg" if len(f) > 1 else f"{f[0]/9.81:.0f} kg"), x['joint'], f'<span class="{usecls(hi)}">' + (f"{min(u):.0f} to {hi:.0f} %" if len(u) > 1 and round(min(u)) != round(hi) else pct(hi)) + '</span>'])
    return out
def strength_tables():
    if not SUM: return ''
    use = lambda u: f'<span class="{usecls(u)}">{pct(u)}</span>'
    rows = [[c['plain_name'], topj(c), f"{c['back_movement_mm']:.0f} mm", use(top(c)), use(weak(c))] for c in cases()]
    drop = SUM.get('drop', []); dr = drop_rows(drop)
    mc = SUM.get('monte_carlo_all_forces', {}); mc = mc.get('shares', mc) if isinstance(mc, dict) else {}; nm = {c['id']: c['plain_name'] for c in cases()}
    mr = [[nm[k], pct(v) if v >= 1 else 'under 1 %'] for k, v in mc.items() if k in nm and isinstance(v, (int, float))]
    sure = ('<div><h3>How sure are we?</h3><p style="margin:12px 0 16px">We calculated 2,000 chairs with random differences in wood, joints and load, with all forces acting together. This is the share with at least one overloaded joint.</p>' + table(['Load', 'Overloaded'], mr, num=(1,), cls='') + '</div>') if mr else ''
    return ('<h3 style="margin-top:56px">Each load, and the joint that works hardest</h3><p style="margin:12px 0 18px;max-width:80ch">The numbers compare the load with the strength of a joint. 100 % on an average joint means that about every second chair would fail. A weak joint is one that only 1 in 20 falls below: it holds a little more than half. Nobody has tested these exact joints.</p>'
        + table(['Load', 'Joint', 'Back moves', 'Average joint', 'Weak joint'], rows, num=(2, 3, 4)) + '<p class="cap" style="margin-top:12px;max-width:80ch">The repeated tests are counted against the strength that is left after 20,000 to 25,000 loads, about 65 %. We calculated with two models and show the higher value.</p>'
        + '<div class="open" style="max-width:80ch"><h3>Why the samples matter</h3><p style="margin-top:10px">An average chair is fine for careful sitting. But if the gluing is poor and one of the left corners or J09 turns out weak, a 110 kg person could break it within days of normal use. The sample joints are there to find that out before the chair is glued.</p></div>'
        + '<div class="two" style="margin-top:48px"><div><h3>If you drop into it</h3><p style="margin:12px 0 16px">A 110 kg person, falling freely onto the seat, with average joints. Sitting down hard is like a fall of 5 to 10 mm. A lighter person loads the joints less, about in proportion to their weight. J03 is the short joint at the rear left corner.</p>' + table(['Free fall', 'Peak load', 'Joint', 'Strength used'], dr, num=(1, 3), cls='') + '</div>' + sure + '</div>'
        + '<p style="margin-top:28px;max-width:80ch">What this means: the chair looks fine for normal, careful sitting if the samples are good. It is <strong>not shown</strong> to pass the European strength test EN 12520. The weak spot is the rear left corner, where two rails meet in one leg. Sit down gently. Do not drop into the chair, stand on it, or tip it back on two legs. A cracked or knotty leg can also split at a joint, so the wood for the legs must be sound and straight.</p>')
FRAG['strength_tables'] = strength_tables
def first_strength():
    if not SUM: return 'We calculated the load on every joint. The final figures are still being worked out.'
    d = {c['id']: c for c in cases()}; worst = max((c for c in cases() if c['id'][0] == 'S'), key=top)
    return f"In normal sitting the corners use about half of their estimated strength at most. In the hardest single push of the laboratory tests, against the back, it is {pct(top(worst))}, and in the test with 25,000 repeated loads {pct(top(d['D1']))}. So on paper the chair is fine for careful sitting, but it is not shown to pass the full European strength test. If a joint turns out weak, a heavy person could break it within days."
FRAG['first_strength'] = first_strength
ST = SUM.get('sample_test') or {}
KA = dict(joint='J03', expected_mean_Nm=25.5, go_mean_Nm=24, go_min_Nm=19, stop_below_Nm=21)
def outcomes(dark=False):
    """three outcomes of the sample test in kg and lb on the bucket, 300 mm from the joint"""
    if not ST.get('type_A'): return ''
    T_ = [('J09, side rail into rear post', ST['type_A']), ('J01, front rail into front leg', ST['type_CB']), ('J03, rear rail into rear post', ST.get('type_KA') or KA)]
    k = lambda m: f'{m/2.943:.1f} kg ({m/2.943*2.2046:.0f} lb)'
    rows = [['<strong>As strong as calculated.</strong> Build it, for normal careful sitting'] + [f"average at least {k(t['go_mean_Nm'])}, none below {k(t['go_min_Nm'])}" for _, t in T_],
            ['<strong>Weaker than calculated.</strong> Only for one calm adult, loading stops at 100 kg. Or improve the gluing and break three new samples'] + [f"average {k(t['stop_below_Nm'])} to {k(t['go_mean_Nm'])}, or one sample below {k(t['go_min_Nm'])}" for _, t in T_],
            ['<strong>Do not build</strong>'] + [f"average below {k(t['stop_below_Nm'])}" for _, t in T_],
            ['What we expect'] + [f"average about {k(t['expected_mean_Nm'])}" for _, t in T_]]
    return ('<div style="margin:18px 0 6px">' + table(['Result, weight on the bucket'] + [n for n, _ in T_], rows) + '<p class="cap" style="margin-top:12px;max-width:80ch"><strong>Expect the middle result.</strong> If the joints are exactly as strong as we calculated, about 1 set in 8 reaches the best line, about 3 in 4 land in the middle, and about 1 in 8 ends at “do not build” by bad luck. The worst of the three joints decides. Even the best result does not show that the chair passes the European strength test EN 12520.</p></div>')
FRAG['plan'] = lambda: _st.plan()
FRAG['steps'] = lambda: _st.render(dict(LEAN=f'{B.T:g}°', GATE_SAMPLE='The table “What the bucket tells you” says “as strong as calculated”, or you accept a chair for one calm adult only. If it says “do not build”, stop here.'), outcomes())

R.update(hero='renders/web/hero.jpg', exploded='renders/web/exploded.jpg')

# ================================================================= colour and suppliers
import order as _o
swatches, dots = _o.swatches, _o.dots
FRAG.update(order_mail=_o.mail, colour_more=_o.colour_more)
COL0 = _o.colours()[0]
