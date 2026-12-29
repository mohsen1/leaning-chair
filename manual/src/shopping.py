"""Section 'What you need': the order for the workshop, tools, materials, paint and jig material. Data: bom/shopping.json."""
import base64, hashlib, json, html
import build_manual as B
import chair_params as cp
S = json.loads((B.ROOT/'bom/shopping.json').read_text()); esc = lambda t: html.escape(str(t or ''), True); REG = S['regions']
ORDER = [('11 ash bars, 30 x 30 mm, flat-cut 10° feet & blind twin mortises', f'2 rear posts ({cp.H_POST:g} mm), 2 front legs ({cp.H_LEG:g} mm), 7 plain square-ended rails ({cp.SPAN:g} mm) with 27 mm end mortises'),
         ('28 chair + 30 test milled ash loose twin tenons (H02 to H07)', '5.80 or 4.80 mm thick, full-radius long edges, straight grain along length; replaces fragile integral end-grain slots'),
         ('The seat board P12 (cut to 14 % MC table, ends left bare)', '2 or 3 wide flat-sawn boards; tell the shop whether you want the <a href="#seat">wedge (W) or even board (E)</a>'),
         ('The pieces for 9 sample joints (TP1 to TP8)', 'from the same ash boards; glue and break before gluing the chair'),
         ('The jigs G01 to G10 + G12 (18 mm birch ply) + 2 non-waxed G11 plugs', 'CNC-drilled 6 mm dowel holes, double-stacked G02, G05 with 10° flat-foot seats. Or <a href="#need-jigs">cut them yourself</a>'),
         ('6 beech Domino 8 x 40 loose tenons (H01) + colour offcuts + moisture note', 'ask the shop for 6 Dominos instead of buying a 130-pack; offcuts test your finish')]
EXACT = [('Bars', '30.00 mm square', '±0.10'), ('Rails, square ends', f'{cp.SPAN:.2f} mm', '±0.10, all seven within 0.10'),
         ('Mortises (post & rail)', '6.00 or 5.00 mm wide (contour-milled)', '+0.06 / -0.02'),
         ('Loose tenons (H02..H07)', '5.80 or 4.80 mm thick (0.20 mm epoxy play)', '±0.04 (0.14 to 0.30 clearance)'),
         ('Pair centre distance', '12.00 or 9.00 mm', '±0.08'),
         ('Step in closing jig G05', f"{B.H:.2f} mm (10° flat-foot seats)", '±0.20'),
         ('Wood moisture', '8 to 9 % EU ash, 6 to 8 % US ash', 'measured on cutting day')]

PIC_FALLBACK = dict(roller='paint', alcohol='glue', ral='paint', dowels='domino', lt='domino')


def hosted(f):
    p = B.ROOT/'site'/f
    v = f'?v={hashlib.sha256(p.read_bytes()).hexdigest()[:8]}' if p.exists() else ''
    return f'../{f}{v}'


def pic(n):
    p = B.ROOT/'renders/thumbs'/(n+'.webp')
    if not p.exists(): p = B.ROOT/'renders/thumbs'/(PIC_FALLBACK.get(n, 'small')+'.webp')
    return f'<img class="th" width="64" height="64" alt="" src="data:image/webp;base64,{base64.b64encode(p.read_bytes()).decode()}">'


PICS = ['bars', 'domino', 'seat', 'samples', 'jigs', 'offcuts']
def can(b): n = b['name'].lower(); return 'primer' if 'primer' in n else 'clear' if 'clear coat' in n else 'additive' if 'retarder' in n else 'paint'
def prod(x):
    if 'url' not in x: return f'<span>{esc(x["name"])}</span>'
    tail = ', '.join(t for t in (x.get('price'), x.get('note')) if t); return f'<span><a href="{esc(x["url"])}" target="_blank" rel="noopener">{esc(x["name"])}</a>{f"<em>{esc(tail)}</em>" if tail else ""}</span>'
def by_region(f): return ''.join(f'<div class="rg" data-r="{k}"><b class="static">{n}</b>{f(k)}</div>' for k, n in REG)


def items(group, key):
    r = ''
    for i in S[group]:
        why = f'<em>{esc(i["why"])}</em>' if i.get('why') else ''
        r += f'<li><label><input type="checkbox" data-k="{key}.{i["id"]}">{pic(i["id"])}<span>{esc(i["what"])}{why}</span></label>' + (f'<div class="buy">{by_region(lambda k: prod(i["r"][k]))}</div>' if 'r' in i else '') + '</li>'
    return f'<ul class="check goods" id="list-{key}">{r}</ul>'


def order():
    li = ''.join(f'<li><label><input type="checkbox" data-k="shop.{n}">{pic(PICS[n])}<span>{a}<em>{b}</em></span></label></li>' for n, (a, b) in enumerate(ORDER))
    ex = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in EXACT)
    find = by_region(lambda k: (lambda s: f'<p>{esc(s)}</p>' if isinstance(s, str) else f'<p>{esc(s["text"])} <a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["name"])}</a></p>')(S['shops'][k]))
    sz = (B.ROOT/'site/parts_order.zip').stat().st_size/1e6 if (B.ROOT/'site/parts_order.zip').exists() else 0.
    return f'''<div class="gate" style="background:var(--ground);padding:18px 20px;margin:0 0 28px;max-width:80ch"><b>Realistic total cost vs buying the original:</b> one CNC-cut DIY chair with 9 sample joints, plywood jigs, epoxy, paint and clamps typically costs <b>~$1,150 to $1,950 USD</b> (or <b>~€950 to €1,650 EUR</b>) if you buy tools from scratch, or <b>~$750 to $1,250</b> if you already own clamps and measuring tools. A custom turnkey maker typically quotes <b>$1,800 to $3,200+</b>. The original FRAMA 9.5° Chair sells retail for roughly <b>€935 to €1,025 / $1,235 to $1,395</b>. Build this for the craft, custom colour or learning, not to beat retail price.</div>
<div class="two"><div><ul class="check" id="list-shop">{li}</ul></div><div><h4>These sizes have to be exact</h4><table class="exact"><tbody>{ex}</tbody></table><p class="cap">Millimetres. Version 3 loose twin tenons + structural epoxy relax shop tolerances from ±0.03 mm to ±0.08 mm pair pitch and 0.14 to 0.30 mm clearance.</p></div></div>
<h4>What the workshop cuts</h4><p>All frame joints are blind twin mortises in BOTH post and rail end (joined by 28 milled ash loose tenons H02 to H07). All four feet are bevel-cut 10° parallel to the floor. Every cut is in the ZIP below.</p><div class="cuts">{B.img("renders/web/cuts_posts.jpg", "The two rear posts and two front legs with all mortises in red and their distance from the foot end", 1500, 80, lazy=False)}{B.img("renders/web/cuts_rails.jpg", "The seven rails and the seat with its red slots", 1500, 80, lazy=False)}</div><p class="cap"><span class="swipe">Swipe the picture sideways to see all of it. </span>Millimetres. On the posts, the number is the distance from the foot long-edge datum to the middle of the mortise.</p>
<div class="order"><p><a class="btn fill" href="{hosted("parts_order.zip")}">Download parts order ZIP</a> <a class="plainlink" href="{hosted("parts_brief.pdf")}" target="_blank" rel="noopener">Read parts brief (PDF)</a></p><p class="cap">ZIP ({sz:.1f} MB): parts brief PDF, full A3 drawings, STEP files (including H02 to H07 loose tenons), DXFs, CNC tables and jigs. Send it with your seat version (W or E) to several shops. Want a single maker to build and paint the whole chair? See <a href="#order">Have it made for you</a> for the turnkey ZIP.</p></div>
<h4>How to find a workshop</h4>{picker()}{find}'''


def paint():
    def one(k):
        p = S['paint'][k]; alt = f'<p>{esc(p["alt"])}{" " + prod(p["altlink"]) if p.get("altlink") else ""}</p>' if p.get('alt') else ''
        return f'<ul class="paint">{"".join(f"<li>{pic(can(b))}{prod(b)}</li>" for b in p["buy"])}</ul><p>{esc(p["how"])}</p>{alt}<p class="oil">Fastest DIY finish (Path B, oil): {prod(p["oil"])}. Two thin brushed/wiped coats without primer (darker RAL 3000 red, open grain, cures in ~7 days).</p>'
    return f'''<p id="paint-colour-banner" class="gate" hidden style="background:var(--ground);padding:14px 18px;margin-bottom:20px;max-width:80ch"></p>
<div class="two"><div>{by_region(one)}</div><div><h4>Before you paint (three paths)</h4><ul class="plain"><li><b>Path A (best DIY):</b> brush and 100 mm foam-roll waterborne enamel from the list on the left. Respect true full-cure times (5 days for EM6500/Hesse lacquer; 14 to 30 days for waterborne alkyd enamels like Advance or Helmi 30).</li><li><b>Path B (easiest DIY):</b> hard-wax oil (Osmo 3104 red or black stain + oil). Dry oily rags flat outdoors (fire hazard).</li><li><b>Path C (factory finish):</b> hand the assembled bare chair to a local spray finisher.</li><li>Always test on an ash offcut first. Keep thin paper strips in the seat gaps; leave BOTH seat end faces 100 % bare before gluing.</li><li>If spraying or using epoxy indoors, wear an <b>OV / A1P2 organic-vapour + particulate respirator</b>, not a dust mask alone.</li></ul></div></div>'''


def picker(): return '<p class="js region"><label>Shops in <select data-region>' + ''.join(f'<option value="{k}">{n}</option>' for k, n in REG) + '</select></label></p>'
def seen(): return f'<p class="cap">Shop links checked {S["seen"]}. Prices exclude shipping and fluctuate. No affiliate links; any equivalent product works.</p>'
