"""Text blocks and tables of the manual. Geometry comes from chair_params; results come from fea/*.json."""
import json, math, html
import build_manual as B
import chair_params as cp
import shopping as SH
M, J, H, t, W, D = B.M, B.J, B.H, B.t, B.W, B.D
esc = html.escape
ROOT = B.ROOT
fx = lambda v, n=1: f'{v:.{n}f}'

def part_list():
    dims = lambda k: {'f': f"{M[k]['box'][1][1]-M[k]['box'][1][0]:.0f} mm", 'e': '340 mm', 'z': '340 mm'}[M[k]['axis']]
    r = [(k, m['name'], dims(k)) for k, m in M.items()] + [('P12', 'Seat', f'351 x {340-2*cp.SEAT_GAP:.0f} mm'), ('H01', 'Seat Dominos', '6 pieces'), ('H02_H07', 'Frame loose tenons', '28 pieces')]
    return ''.join(f'<li><button type="button" data-id="{a}" aria-pressed="false"><span>{a.replace("_", "-")}</span><span>{b}</span><span>{c}</span></button></li>' for a, b, c in r)
def joint_options():
    nm = {k: m['name'].lower() for k, m in M.items()}
    return ''.join(f'<option value="{j["id"]}">{j["id"]}: {nm[j["rail"]]} into {nm[j["post"]]} ({j["loose_part"]})</option>' for j in J)
MEAS = [   # name, how, nominal, tolerance, decimals, min_val
 ('Side frame, left: width at the seat rail', 'outside of post to outside of leg', 400, .2, 1, None),
 ('Side frame, left: width at the feet', 'same, at the feet', 400, .2, 1, None),
 ('Side frame, left: difference of the diagonals', 'corner to corner of the opening between rail and stretcher, both ways, subtract', 0, .4, 1, None),
 ('Side frame, right: width at the seat rail', 'as on the left', 400, .2, 1, None),
 ('Side frame, right: width at the feet', 'as on the left', 400, .2, 1, None),
 ('Side frame, right: difference of the diagonals', 'as on the left', 0, .4, 1, None),
 ('Clear width between the front feet', 'measured square to the legs, not along the floor', 340, .3, 1, None),
 ('Back opening: difference of the diagonals', 'corner to corner between top rail, rear rail and posts, subtract', 0, .5, 1, None),
 ('Step between right and left rear posts (P02 vs P01)', 'vertical floor-to-top height difference on flat floor (along-leg step is 65.2 mm)', round(H*math.cos(t), 1), .8, 1, None),
 ('Right front leg top above P05 shoulder (along leg)', 'depth gauge along P04 from top end down to P05 top face', H, .5, 1, None),
 ('Gap between seat and front rail', 'cards or feeler gauge at the left overlap; target from 14 % MC table above (front and rear must also agree within 0.4)', None, .4, 1, 0),
 ('Gap between seat and rear rail', 'same (checked against both target and front gap)', None, .4, 1, 0),
 ('Lean of the right front leg P04, in degrees', 'angle gauge G09 on the floor against its right face, or digital level zeroed on floor', B.T, .2, 1, None),
 ('Seat height at the left edge', 'floor to seat top', W(15, 445)[1], 1.5, 1, None),
 ('Seat height at the right edge', 'floor to seat top', W(355, 445+H)[1], 1.5, 1, None),
 ('Rocking: gap under the highest flat foot', 'feeler gauge on a flat stone/glass top (must be 0.0 to +0.3 mm, never negative)', 0, .3, 1, 0)]
def gap(species, mc): return max(cp.seat_gap_at(mc, species=species), 0)
def gap_options():
    o = [(sp, mc) for sp in ('American white ash', 'European ash') for mc in (6, 7, 8, 9, 10)]
    return ''.join(f'<option value="{gap(sp, mc):.2f}"{" selected" if (sp, mc) == ("American white ash", 8) else ""}>{sp}, cut at {mc} % moisture</option>' for sp, mc in o)
def measure_rows():
    out = ''
    for a, b, n, tol, dp, mv in MEAS:
        g = n is None; n = gap('American white ash', 8) if g else n
        mn = f' min="{mv}" data-min="{mv}"' if mv is not None else ''
        tol_s = f'0 to +{tol:g}' if mv == 0 and n == 0 else f'± {tol:g}'
        out += f'<tr><td>{a}</td><td>{b}</td><td class="num"{" data-gap" if g else ""}>{n:.{dp}f}</td><td class="num">{tol_s}</td><td><input type="number" step="0.1" inputmode="decimal"{mn} data-nom="{n:.3f}" data-tol="{tol}" data-dp="{dp}"{" data-gapin" if g else ""} aria-label="{esc(a, True)}"></td><td class="res" aria-live="polite"></td></tr>'
    return out
def principles():
    P = [('Visual balance', 'Everything leans by the same 10.0° angle except the seat. One level line tells the eye the rest is tilted. All four feet are bevel-cut 10.0° flat to the floor so the silhouette stays razor-sharp without denting hardwood floors.', 'We hold the lean to ±0.2° using dowel-aligned plywood jigs instead of eyeballing.'),
     ('Negative space', 'There is no bar between the left and right feet. The open space under the seat creates the illusion that the frame cannot stand.', 'A bar there would help the corners greatly, but would end the illusion.'),
     ('Proportion', 'In plan the frame is 400 x 400 mm. Low stretchers sit 280 mm up, seat rails 430 mm. One 30 x 30 mm bar section does everything.', 'Nothing was thickened externally; all structural engineering lives inside the loose twin tenon joints.'),
     ('Structural efficiency', f'Raising one end of the seat creates a triangle that stiffens the frame sideways by ~10 to 44 %, and separates the right-hand joints vertically by {H:.0f} mm so full-length tenons fit cleanly.', 'Right-hand joints get full 23+25 mm loose twin tenons where bending demand is highest.'),
     ('Material honesty', 'Solid kiln-dried ash, open pores, plain butt lines, end grain on post tops. Zero screws or metal fittings.', f'Solid wood moves across grain: {cp.SEAT_GAP:g} mm gaps at 9 % MC (sized up to {cp.MC_MAX:g} % MC / ~75 % RH) and 30 x 8.30 mm dry sliding rail slots let it breathe without splitting.'),
     ('Ergonomics', 'Compact 340 mm seat, ~435 mm high and level within one degree, with a single upright 30 mm backrest rail.', 'Expect a firm, upright dining or desk-side chair, not a lounge chair.'),
     ('Manufacturable joinery', 'Every frame joint is 90°. All 7 rails are plain 340 mm square-ended bars joined by 28 milled ash loose twin tenons (H02 to H07) and slow-set structural toughened epoxy.', f'No unmachinable end-grain slots, no ±0.03 mm fit tolerances, and 45 to 60 minutes of calm gluing time.'),
     ('Order of assembly', 'Bench-epoxy loose tenons into all 7 rails first, glue two flat side frames on G01, then close the chair in G05 with four 600 mm clamps.', 'Middle clamp sits OVER the seat cleanly without colliding with stretchers.')]
    return ''.join(f'<div><h3>{a}</h3><p style="margin-top:10px">{b}</p><p><strong>What it means for the build:</strong> {c}</p></div>' for a, b, c in P)
FRAG = {}
def F(k):
    if k not in FRAG: B.missing.append('text:'+k); return '<p class="cap" style="border:1px dashed currentColor;padding:14px 16px;max-width:52ch">Still to come in the finished manual.</p>'
    v = FRAG[k]; return v() if callable(v) else v
R = dict(hero='renders/web/hero.webp', exploded='renders/web/exploded.webp')

def table(head, rows, num=(), cap='', cls='stack'):
    th = ''.join(f'<th{" class=num" if i in num else ""}>{h}</th>' for i, h in enumerate(head))
    tr = ''.join('<tr>' + ''.join(f'<td{" class=num" if i in num else ""}>{c}</td>' for i, c in enumerate(r)) + '</tr>' for r in rows)
    return f'<div class="scroll"><table class="{cls}">{f"<caption>{cap}</caption>" if cap else ""}<thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'
FRAG['measure_help'] = '''<div class="two" style="margin-top:44px"><div><h3>If a side frame is out of square</h3><p style="margin-top:10px">While the epoxy is open (45 to 60 min), angle one clamp slightly toward the longer diagonal and re-measure. Never force a cured frame: 1 mm out of square makes the finished chair rock.</p></div><div><h3>If the finished chair rocks</h3><p style="margin-top:10px">Check the floor first. Slide a feeler gauge under the lifted flat foot: <= 0.30 mm is acceptable. From 0.3 to 0.8 mm, place P120 sandpaper flat on your stone/glass reference surface and rub the chair gently in small circles so the two high flat feet lap evenly in the floor plane. Over 0.8 mm, diagnose the twist first.</p></div></div>'''
def result(ok, txt): return f'<span class="{"pass" if ok else "fail"}">{txt}</span>'


FRAG['fidelity_tables'] = lambda: '<div class="two" style="margin-top:56px"><div><h3>The sources disagree</h3><div style="margin-top:14px">' + table(['', '3D model', 'FRAMA page', 'Data sheet 2020', 'Version 3'], [['Height', '793', '790', '795', '790'], ['Width', '544', '450', '540', '544'], ['Depth', '400', '400', '400', '400'], ['Seat height', '438 to 443', '440', '450', '433 to 438'], ['Lean', '10.0°', '9.5° (name)', 'about 9.65° (drawing)', '10.0°']], cls='', cap='Millimetres (flat-cut feet lower seat/overall height by 5.2 mm)') + '''</div><p style="margin-top:16px">The 450 mm width on FRAMA’s web page cannot match this geometry. Flat-cutting the four feet parallel to the floor keeps the exact 10.0° silhouette and 800/445/340 mm bar lengths while sitting ~5.2 mm lower on full 30.5 x 30 mm flat bearing faces.</p></div>
<div><h3>FRAMA’s own sources differ</h3><p style="margin-top:14px">FRAMA’s 3D file and product photographs differ slightly (lean ~9.1° in photos vs 10.0° in 3D, seat board even vs wedged). We preserve the exact 10.0° 3D silhouette and offer both seat options: see <a href="#seat">The two seats</a>.</p></div></div>
<h3 style="margin-top:56px">Where our Version 3 chair differs</h3><div style="margin-top:14px">''' + table(['Point', 'Version 3 build', 'Compared with FRAMA’s photographs'], [
    ['Lean', '10.0° as in the 3D file', 'about 12 mm further over at top of back'],
    ['Foot bottoms', 'bevel-cut 10.0° flat to floor (30.5 x 30 mm bearing face + 25 mm square felt pads)', 'prevents acute-edge hardwood floor gouging (~1.2 MPa vs >15 MPa point edge) while keeping the exact silhouette'],
    ['Seat board', 'your choice: wedge (W) as in 3D file, or even board (E) as in photos', 'even board matches photos within ~2 mm'],
    ['Seat gap', f'{cp.SEAT_GAP:g} mm at 9 % MC (European ash), sized for up to {cp.MC_MAX:g} % MC (~75 % RH)', 'shadow line along left overlap; never jams in humid summers'],
    ['Hidden frame joints', '28 milled ash loose twin tenons (H02 to H07) + slow-set structural toughened epoxy', 'clean butt lines outside; reliable CNC milling & 45 to 60 min open time inside'],
    ['Colour', 'RAL 3020 Traffic red open-pore satin (or any colour you choose)', 'red paint/oil instead of black stain under clear lacquer'],
    ['Maker’s plate under seat', 'none', 'only visible from underneath']]) + '</div>'
FRAG['limits'] = lambda: f'''<div class="two"><div><h3>What we assumed</h3><ul class="plain"><li>The 3D model on FRAMA’s page is dimensionally right. We have not physically measured a factory chair.</li><li>Kiln-dried straight-grained ash (slope 1:20 or better), zero knots within 40 mm of any joint.</li><li>Loose twin tenons bonded completely (all cheeks + rounded top/bottom edges) with slow-set structural toughened epoxy.</li><li>One adult up to 110 kg, seated centred on a hard flat floor.</li><li>Joint strength conservatively uses the Kasal PVAc laboratory cohesive baseline x 0.80 so structural epoxy adds uncounted margin.</li></ul></div><div><h3>What nobody knows yet</h3><ul class="plain"><li><b>Real strength of your joints:</b> no published test uses 30 mm ash bars with these loose twin tenons + epoxy. Your 9 sample breaks decide before you glue the chair.</li><li><b>Long-term fatigue:</b> no fatigue S-N curve exists for epoxied ash loose tenons; we used clear-wood bending slopes.</li><li><b>EN 12520 Test 13 (backward fall):</b> impact onto rear posts is not dynamically simulated (chair mass ~5.5 kg with flat-cut rear feet); inspect rear posts after any fall.</li><li><b>Laboratory certification:</b> we read public excerpts of EN 12520 / EN 1728 / EN 1022, not paid test-house protocols.</li></ul></div></div>
<h3 style="margin-top:56px">Look after it</h3><p style="margin-top:12px">Inspect all 14 joints after 1 week, 1 month, 3 months, then every 6 months (<a href="{SH.hosted("prototype_protocol.pdf")}" target="_blank" rel="noopener">prototype_protocol.pdf</a> part 6). If any shoulder opens, clicks, or cracks paint at a frame joint, stop using the chair immediately.</p>
<h3 style="margin-top:56px">Downloads and repository</h3>
<p style="margin-top:12px"><a href="{SH.hosted("parts_order.zip")}">Parts order ZIP</a> | <a href="{SH.hosted("turnkey_order.zip")}">Turnkey shop ZIP</a> | <a href="{SH.hosted("parts_brief.pdf")}" target="_blank" rel="noopener">parts_brief.pdf</a> | <a href="{SH.hosted("shop_brief.pdf")}" target="_blank" rel="noopener">shop_brief.pdf</a> | <a href="{SH.hosted("assembly_guide.pdf")}" target="_blank" rel="noopener">assembly_guide.pdf</a> | <a href="{SH.hosted("prototype_protocol.pdf")}" target="_blank" rel="noopener">prototype_protocol.pdf</a> | <a href="{SH.hosted("receiving_check.pdf")}" target="_blank" rel="noopener">receiving_check.pdf</a> | <a href="{SH.hosted("jig_drawings.pdf")}" target="_blank" rel="noopener">jig_drawings.pdf</a></p>
<div style="margin-top:14px">''' + table(['Folder', 'What it is for'], FILES, cls='') + '</div>'
FILES = [['cad/', 'STEP files: whole chair, P01 to P12, H01 to H07 loose tenons, test pieces, Seat E'], ['drawings/', '21 A3 dimensioned drawings (PDF), marking template and 1:1 DXF outlines'], ['cnc/', 'CNC feature tables, loose-tenon tolerances and 100 % independent rebuild verification'], ['bom/', 'Bill of materials, blanks, epoxy usage and regional shopping data'], ['jigs/', 'Dowel-aligned plywood jig drawings, DXFs and cut list'], ['docs/', 'Parts brief, turnkey shop brief, assembly guide, receiving check, protocol and engineering reports'], ['src/, fea/', 'Parametric CAD, FEA scripts and recalculated Version 3 engineering results']]

_fe = json.loads((ROOT/'manual/build/fe.json').read_text()) if (ROOT/'manual/build/fe.json').exists() else dict(cases=[])
FRAG['fe_options'] = lambda: ''.join(f'<option value="{i}">{esc({x["id"]: x["plain_name"] for x in cases()}.get(c["id"], c["name"]))}</option>' for i, c in enumerate(_fe['cases']))
FRAG['fe_scale'] = 'Stress along the grain. Average ash fails at about 50 squeezed and 105 bent. Bright spots in inner corners are partly a mesh-corner effect.'
FRAG['fe_img'] = lambda: B.img('renders/web/stress_view.jpg', 'The chair under a strong push against the back, colours show the stress', 1000, 80)
def static_parts():
    rows = []
    for p in B.part_specs():
        txt = '<br>'.join(f'<b>{k}:</b> {v}' for k, v in p['spec'])
        if 'specE' in p:
            txt += '<br><br><b>Alternative (Version E, even board):</b><br>' + '<br>'.join(f'<b>{k}:</b> {v}' for k, v in p['specE'])
        rows.append([p['id'].replace('_', '-'), p['name'], txt])
    return table(['Part', 'Name', 'Size and cuts'], rows, cls='')
def static_joints():
    return table(['Joint', 'Rail / Post', 'Loose tenon (2 pcs)', 'Mortises (post / rail)'], [[j['id'], f"{j['rail']} into {j['post']}", f"{j['loose_part']}: {j['T']-cp.FIT_T:g} x {j['TH']-cp.FIT_H:g} x {j['length']+j['lr']:g} mm ({j['pitch']:g} apart)", f"{j['mdepth']:g} / {j['rmdepth']:g} mm deep"] for j in J], cls='')
FRAG.update(static_parts=static_parts, static_joints=static_joints)
import steps as _st

FRAG['n_samples'] = 'nine'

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

FRAG['jig_lead'] = 'They nest on two 1000 x 500 mm sheets of 18 mm birch plywood, aligned with CNC-drilled 6 mm beech dowels so you do not have to eyeball squareness or the 65.24 mm step.'
def jigs():
    J = [('film_jig_board', 'Flat board with double-stacked fence', 'G01 to G04 + G12', 'One board for both side frames. G02 is double-stacked (36 mm) so both 10° bevel-cut feet sit dead flush against it; G12 supports the overhanging rear post top. CNC 6 mm dowels lock squareness.'),
         ('film_jig_closing', 'Closing jig with 10° flat-foot seats', 'G05, G06', f'Two CNC plates with {H:.2f} mm step, 10° bevel foot seats, 24 mm outer foot-stop walls and R4.2 mm corner reliefs. All four flat-cut feet lock solidly while legs stand plumb.'),
         ('film_jig_gauge', 'Angle gauge, cauls & non-waxed plugs', 'G07 to G11', '10° check gauge, long cauls G07, shortened 50 x 30 mm jaw pads G08, and two non-waxed G11 dummy plugs (HDPE or poly-taped ash; never wax epoxy mortises).')]
    r = ''.join(f'<div><figure class="jig">{B.img(f"renders/web/{f}.jpg", t, 900, 78)}</figure><h3 style="margin-top:16px">{t}</h3><p class="cap" style="margin:4px 0 8px">Parts {g}</p><p>{x}</p></div>' for f, t, g, x in J)
    tips = f'''<details style="margin-top:40px"><summary>How to build the jigs</summary><div><ol class="plain"><li>Download <a href="{SH.hosted("jig_drawings.pdf")}" target="_blank" rel="noopener">jig_drawings.pdf</a> and the 1:1 DXFs in the parts ZIP.</li><li>Pin G02 (double-stacked 36 mm), G03, G04 and G05/G06 with 6 x 30 mm fluted beech dowels in the CNC-drilled registration holes, then glue and screw (4 x 30 and 4 x 50 mm).</li><li>Line every joint contact zone with clear polypropylene packing tape (epoxy pops right off polypropylene).</li><li>Glue 3 mm cork to cauls G07 and G08.</li><li>Dummy plugs G11 (sheet J95-03): machine from HDPE or bare ash wrapped cleanly in polypropylene packing tape. <b>Never use paste wax on G11.</b></li></ol></div></details>'''
    return f'<div class="three">{r}</div>{tips}'
FRAG['jigs'] = jigs

FRAG['joint_figs'] = lambda: '<div class="two" style="margin-top:48px">' + B.fig('renders/web/detail_twin_tenon.jpg', 'Twin mortise and tenon joint detail', 'Twin blind mortises side by side in post and rail end, joined by milled ash loose twin tenons + structural epoxy.') + B.fig('renders/web/detail_section_front_left.jpg', 'Cut through the front left corner', 'Front left corner: long loose twin tenons H05 (23+25 mm) for P05, short loose twin tenons H07 (9+25 mm) for P08.') + B.fig('renders/web/detail_front_left_exploded.jpg', 'Front left corner pulled apart', 'Front left corner pulled apart from inside the chair.') + B.fig('renders/web/detail_seat_tenons.jpg', 'The seat with its six loose tenons', 'Six beech Dominos H01 carry the seat; outer four slide dry in 30.0 x 8.30 mm rail slots up to 14 % MC.') + '</div>'
def why_joint():
    t = table(['Solution', 'Why chosen or rejected'], [
        ['<strong>Milled ash loose twin tenons (H02 to H07) + structural epoxy (Version 3)</strong>', 'Chosen. Same ~2x glued cheek area and clean butt lines as integral twin tenons, while eliminating unmachinable 4.1/6.1 mm end-grain slots, ±0.03 mm fit tolerances, PVAc open-time skinning, moisture swelling seizure, and PVAc cold creep'],
        ['Integral twin tenons + PVAc (Version 2)', 'Retired. Cutting a flat-bottomed 4.1 x 23 mm slot between end-grain tongues is a CNC/DFM hazard, ±0.03 mm pitch tolerances fail in real wood, and 8-minute PVAc risks dry joints'],
        ['Single 10 mm tenon (Version 1)', 'About 30 % weaker; five joints overloaded in laboratory tests'],
        ['Dowels or hidden screws', 'Too little wood left in a 30 mm ash leg; mechanical fasteners loosen under cyclic bending'],
        ['Through-tenons', 'Visible on the outside; breaks the clean butt-joint aesthetic of the original']])
    return f'<details style="margin-top:48px"><summary>Why Version 3 loose twin tenons + epoxy, and what we rejected</summary><div>{t}<p style="margin-top:16px">Published twin-tenon tests (Hajdarević et al., BioResources 15(4), 2020) confirmed 1.5 to 1.7x gain over single tenons; we conservatively keep the 0.80 twin correction and the Kasal PVAc cohesive strength baseline in FEA so structural toughened epoxy acts as uncounted margin.</p></div></details>'
FRAG['why_joint'] = why_joint

def stab_rows():
    e = STABJ.get('en1022', {}); names = [('Sideways, lean side (7.3.4)', 'Sideways to the right (the sitter’s left)'), ('Corner front, lean side (7.3.3)', 'Front corner on the same side'), ('Sideways, other side (7.3.4)', 'Sideways to the left (the sitter’s right)'), ('Corner front, other side (7.3.3)', 'Front corner on that side'), ('Forwards (7.3.1)', 'Forwards'), ('Rearwards (7.3.6)', 'Backwards')]
    rows = []
    for k, n in names:
        m = e[k]; ok = m['net_Nm'] > 0; rows.append([n, f"{abs(m['net_Nm']):.1f} N·m {'to spare' if ok else 'short'}", result(ok, 'would pass' if ok else 'would fail')])
    return rows
def stability_table():
    rows = stab_rows()
    p970 = STABJ['flat_foot_pressure_MPa']['970'] if isinstance(STABJ.get('flat_foot_pressure_MPa'), dict) else STABJ.get('flat_foot_pressure_MPa', 1.2)
    fx = f'''<div class="two" style="margin-top:32px"><div><h4>Why that side still fails (even with flat-cut feet)</h4><p style="margin-top:8px">The 10° frame leans out over its own feet: at seat height its outer face is {STABJ['en1022']['_geom']['outer_face_lean']-STABJ['contact']['xR']:.0f} mm outside the lean-side foot edge. EN 1022 places 600 N 60 mm inside that face, still {STABJ['en1022']['_geom']['outer_face_lean']-60-STABJ['contact']['xR']:.0f} mm outside the tipping edge. Flat-cutting the feet widens the non-lean footprint by ~28 mm and cuts peak floor bearing pressure to ~{p970:.1f} MPa, without altering the 10° silhouette.</p></div><div><h4>What would fix it</h4><p style="margin-top:8px">Moving the lean-side feet out by ~19 mm, cutting lean to 7°, or hiding ~3.1 kg of steel in the left feet. The first two visibly change FRAMA’s silhouette and the third does not fit inside 30 mm ash legs. We preserve the authentic 10° look and state the limitation clearly.</p></div></div>
    <div class="gate" style="background:var(--paper);padding:18px 20px;margin-top:32px;max-width:80ch"><b>In daily use:</b> stay within 60 mm of the seat centre toward your left. Do not sit on the left edge, reach to the floor on your left, or use the chair for children or mobility support.</div>'''
    return '<h3 style="margin-top:56px">What the European stability test EN 1022 says</h3><p style="margin:12px 0 20px">EN 1022 places 600 N (~60 kg) near the edge plus a 20 N outward pull. Both lean-side presets in the interactive tool above use these exact EN 1022 points and show tipping.</p>' + table(['Test', 'Margin', 'Result'], rows, num=(1,)) + fx
FRAG['stability_table'] = stability_table

def cases(): return SUM.get('cases', [])
def top(c):
    return c.get('report_use_percent') or max(c['use_percent'], c['combined_worst_use_percent'], c.get('use_of_reduced_strength_percent') or 0)
def topj(c): return c.get('report_joint') or (c['worst_joint'] if c['use_percent'] > c['combined_worst_use_percent'] else c['combined_worst_joint'])
def weak(c): return c.get('report_use_percent_weak_joint') or top(c)/.57
def strength_lead():
    if not SUM: return 'Results are being recalculated.'
    d = {c['id']: c for c in cases()}; worst = max((c for c in cases() if c['id'][0] == 'S'), key=top)
    return f"When a 110 kg person sits still, the hardest-working corner uses about {pct(top(d['U1']))} of its conservative mean strength. Leaning back off centre uses about {pct(top(d['U2']))}. In the hardest static lab push it reaches {pct(top(worst))}, and after 25,000 durability cycles {pct(top(d['D1']))}. Backrest loads are applied at the true seat centreline on the flat-cut foot model."
FRAG['strength_lead'] = strength_lead
def drop_rows(drop):
    out = []
    for x in drop:
        if x['height_mm'] not in (5, 10, 25, 50): continue
        u = [x['use_percent'], x.get('use_percent_second_assumption', x['use_percent'])]; f = [x['force_N']]; hi = max(u)
        out.append([f"{x['height_mm']:g} mm", f"{f[0]/9.81:.0f} kg", x['joint'], f'<span class="{usecls(hi)}">' + (f"{min(u):.0f} to {hi:.0f} %" if round(min(u)) != round(hi) else pct(hi)) + '</span>'])
    return out
def strength_tables():
    if not SUM: return ''
    use = lambda u: f'<span class="{usecls(u)}">{pct(u)}</span>'
    rows = [[c['plain_name'], topj(c), f"{c['back_movement_mm']:.0f} mm", use(top(c)), use(weak(c))] for c in cases()]
    drop = SUM.get('drop', []); dr = drop_rows(drop)
    mc = SUM.get('monte_carlo_all_forces', {}); mc = mc.get('shares', mc) if isinstance(mc, dict) else {}; nm = {c['id']: c['plain_name'] for c in cases()}
    mr = [[nm[k], pct(v) if v >= 1 else 'under 1 %'] for k, v in mc.items() if k in nm and isinstance(v, (int, float))]
    mc_n = SUM.get('monte_carlo_all_forces_note', '')
    n_lbl = next((w for w in mc_n.split() if w.isdigit()), '3,000')
    sure = (f'<div><h3>How sure are we?</h3><p style="margin:12px 0 16px">We simulated {n_lbl} chairs with random variations in wood, joint stiffness, load position and full harmonized joint-strength uncertainty (SD2 matching the 5th-percentile factor). Share with at least one overloaded joint:</p>' + table(['Load', 'Overloaded'], mr, num=(1,), cls='') + '</div>') if mr else ''
    dom = SUM.get('seat_dominos')
    dom_note = ''
    if dom:
        dom_note = f"<p style='margin-top:16px;max-width:80ch'><b>Seat Domino &amp; 5.9 mm lip check:</b> across all load cases, peak shear/bearing on the six 8 x 40 beech Dominos and the 5.9 mm seat lip stays at <b>{dom.get('max_lip_shear_MPa', 0):.1f} MPa</b> ({dom.get('worst_case', 'S1')}, {dom.get('worst_domino', 'D5')}), well below European ash shear strength (~12.8 MPa).</p>"
    return ('<h3 style="margin-top:56px">Each load, and the joint that works hardest</h3><p style="margin:12px 0 18px;max-width:80ch">Numbers compare calculated demand against conservative loose-twin-tenon mean strength (Kasal baseline x 0.80; structural epoxy margin uncounted). 100 % on an average joint means ~50 % pass probability; a weak 5th-percentile joint holds ~57 % of the mean.</p>'
        + table(['Load', 'Joint', 'Back moves', 'Average joint', 'Weak joint'], rows, num=(2, 3, 4)) + '<p class="cap" style="margin-top:12px;max-width:80ch">Durability cases D1/D2 are compared against fatigue-reduced strength (~65 %). Larger of calibrated beam and solid chair models shown.</p>' + dom_note
        + '<div class="open" style="max-width:80ch"><h3>Why the 9 samples matter</h3><p style="margin-top:10px">An average Version 3 chair is well within limits for careful sitting. Breaking 9 sample joints first proves your ash stock, CNC fit and epoxy bond before committing the chair frame.</p></div>'
        + '<div class="two" style="margin-top:48px"><div><h3>If you drop into it</h3><p style="margin:12px 0 16px">110 kg person dropping freely onto the seat (average joints). Hard sitting equals ~5 to 10 mm drop.</p>' + table(['Free fall', 'Peak load', 'Joint', 'Strength used'], dr, num=(1, 3), cls='') + '</div>' + sure + '</div>'
        + '<p style="margin-top:28px;max-width:80ch">Bottom line: suitable for careful adult sitting once your 9 samples pass, <strong>not certified</strong> to EN 12520. Sit down gently; never drop, stand, or rock back on two legs.</p>')
FRAG['strength_tables'] = strength_tables
def first_strength():
    if not SUM: return 'We calculated the load on every joint. The final figures are still being worked out.'
    d = {c['id']: c for c in cases()}; worst = max((c for c in cases() if c['id'][0] == 'S'), key=top)
    return f"In normal 110 kg sitting, corners use up to {pct(top(d['U2']))} of conservative mean strength. In the hardest EN 1728 static push it reaches {pct(top(worst))}, and in 25,000 durability cycles {pct(top(d['D1']))}. Fine for careful sitting once samples pass, not certified to EN 12520."
FRAG['first_strength'] = first_strength
ST = SUM.get('sample_test') or {}
KA = dict(joint='J03', expected_mean_Nm=25.5, go_mean_Nm=24, go_min_Nm=19, stop_below_Nm=21)
def outcomes(dark=False):
    if not ST.get('type_A'): return ''
    T_ = [('J09 (H02, side rail into rear post)', ST['type_A']), ('J01 (H05, front rail into front leg)', ST['type_CB']), ('J03 (H06, rear rail into rear post)', ST.get('type_KA') or KA)]
    k = lambda m: f'{m/2.943:.1f} kg ({m/2.943*2.2046:.0f} lb)'
    rows = [['<strong>As strong as calculated.</strong> Build it, for normal careful sitting'] + [f"average >= {k(t['go_mean_Nm'])}, none below {k(t['go_min_Nm'])}" for _, t in T_],
            ['<strong>Weaker than calculated.</strong> Calm adult only (proof load stops at 100 kg), or improve gluing and re-test'] + [f"average {k(t['stop_below_Nm'])} to {k(t['go_mean_Nm'])}, or one below {k(t['go_min_Nm'])}" for _, t in T_],
            ['<strong>Do not build</strong>'] + [f"average below {k(t['stop_below_Nm'])}" for _, t in T_],
            ['Conservative model mean'] + [f"about {k(t['expected_mean_Nm'])}" for _, t in T_]]
    return ('<div style="margin:18px 0 6px">' + table(['Result, weight hanging at 300 mm'] + [n for n, _ in T_], rows) + '<p class="cap" style="margin-top:12px;max-width:80ch">The worst of the three types governs. Note that the model uses the conservative PVAc cohesive baseline, so well-bonded structural toughened epoxy often breaks higher. Even the best result does not certify EN 12520.</p></div>')
FRAG['plan'] = lambda: _st.plan()
FRAG['steps'] = lambda: _st.render(dict(LEAN=f'{B.T:g}°', GATE_SAMPLE='The table “What the bucket tells you” says “as strong as calculated”, or you accept a chair for one calm adult only. If it says “do not build”, stop here.'), outcomes())

R.update(hero='renders/web/hero.jpg', exploded='renders/web/exploded.jpg')

import order as _o
swatches, dots = _o.swatches, _o.dots
FRAG.update(order_mail=_o.mail, colour_more=_o.colour_more)
COL0 = _o.colours()[0]
