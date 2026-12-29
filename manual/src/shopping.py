"""Section 'What you need': the order for the workshop, tools, materials, paint and jig material. Data: bom/shopping.json."""
import json, html
import build_manual as B
import chair_params as cp
S = json.loads((B.ROOT/'bom/shopping.json').read_text()); esc = lambda t: html.escape(str(t or ''), True); REG = S['regions']; SITE = 'https://azimi.me/leaning-chair/'
ORDER = [('11 ash bars, 30 x 30 mm, with all joints cut', f'2 rear posts of {cp.H_POST:g} mm, 2 front legs of {cp.H_LEG:g} mm and 7 rails that measure {cp.SPAN:g} mm between the shoulders'),
         ('The seat board, about 351 x 337 mm', 'glued up from two or three wide boards. Tell the shop whether you want the <a href="#seat">wedge or the even board</a>'),
         ('The pieces for 9 sample joints', 'from the same boards. You glue and break them before you glue the chair'),
         ('The jigs, cut from 18 mm birch plywood', 'parts G01 to G10, and two small dummy tenons of ash. You can also <a href="#need-jigs">cut them yourself</a>'),
         ('6 beech loose tenons, 8 x 22 x 40 mm', 'most joiners have them, and the smallest pack in shops holds 130'),
         ('A few sanded offcuts, and a note with the wood moisture', 'the offcuts are for testing the paint. The moisture decides how deep the seat is cut')]
EXACT = [('Bars', '30.00 mm square', '±0.10'), ('Rails between the shoulders', f'{cp.SPAN:.2f} mm', '±0.10, all seven equal within 0.10'), ('Mortises, two side by side', '6.00 or 5.00 mm wide', '+0.03 / -0.02'), ('Tenons, two side by side', '5.90 or 4.90 mm thick', '+0.03 / -0.02'), ('Distance between the two', '12 or 9 mm', '±0.03'), ('Step in the closing jig', f"{B.H:.2f} mm", '±0.10'), ('Wood moisture', '8 to 9 %, American ash 6 to 8 %', 'measured on the day the seat is cut')]


def prod(x):
    if 'url' not in x: return f'<span>{esc(x["name"])}</span>'
    tail = ', '.join(t for t in (x.get('price'), x.get('note')) if t); return f'<span><a href="{esc(x["url"])}" target="_blank" rel="noopener">{esc(x["name"])}</a>{f"<em>{esc(tail)}</em>" if tail else ""}</span>'
def by_region(f): return ''.join(f'<div class="rg" data-r="{k}"><b class="static">{n}</b>{f(k)}</div>' for k, n in REG)


def items(group, key):
    r = ''
    for i in S[group]:
        why = f'<em>{esc(i["why"])}</em>' if i.get('why') else ''
        r += f'<li><label><input type="checkbox" data-k="{key}.{i["id"]}"><span>{esc(i["what"])}{why}</span></label>' + (f'<div class="buy">{by_region(lambda k: prod(i["r"][k]))}</div>' if 'r' in i else '') + '</li>'
    return f'<ul class="check goods" id="list-{key}">{r}</ul>'


def order():
    li = ''.join(f'<li><label><input type="checkbox" data-k="shop.{n}"><span>{a}<em>{b}</em></span></label></li>' for n, (a, b) in enumerate(ORDER))
    ex = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in EXACT)
    find = by_region(lambda k: (lambda s: f'<p>{esc(s)}</p>' if isinstance(s, str) else f'<p>{esc(s["text"])} <a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["name"])}</a></p>')(S['shops'][k]))
    return f'''<div class="two"><div><ul class="check" id="list-shop">{li}</ul></div><div><h4>These sizes have to be exact</h4><table class="exact"><tbody>{ex}</tbody></table><p class="cap">Millimetres. They need a CNC router, so this is a job for a workshop. The two-page order explains every joint.</p></div></div>
<div class="order"><p><a class="btn fill" href="{SITE}parts_order.zip">Download the order for the workshop</a> <a class="plainlink" href="{SITE}parts_brief.pdf" target="_blank" rel="noopener">Read the two pages first</a></p><p class="cap">ZIP, 2.4 MB: the order as a PDF, drawings, one STEP file per part, DXF outlines, cutting tables and the jigs. Send it with your seat version and ask several shops for a price.</p></div>
<h4>How to find a workshop</h4>{picker()}{find}'''


def paint():
    def one(k):
        p = S['paint'][k]; alt = f'<p>{esc(p["alt"])}{" " + prod(p["altlink"]) if p.get("altlink") else ""}</p>' if p.get('alt') else ''
        return f'<ul class="paint">{"".join(f"<li>{prod(b)}</li>" for b in p["buy"])}</ul><p>{esc(p["how"])}</p>{alt}<p class="oil">If you want to see the grain, use a red oil instead: {prod(p["oil"])}. Two thin coats with a brush or cloth, without a primer. It is a darker red, RAL 3000, and not opaque.</p>'
    return f'''<div class="two"><div>{by_region(one)}</div><div><h4>Before you paint</h4><ul class="plain"><li>Test everything on an offcut from the workshop first: primer, colour, clear coat.</li><li>Take a RAL 3020 card with you, or have one sent. A tinted can cannot be returned.</li><li>Keep primer and paint thin, or they fill the wood pores and close the gaps around the seat. Mask the joints.</li><li>Buy a small foam roller and a soft 25 mm brush. The chair has about 0.9 m² to paint, so the smallest can is enough for three coats.</li><li>If you spray, do it outdoors or in a booth, with a mask that filters vapour and particles. The can’s safety sheet names the filter.</li><li>Rags with oil on them can catch fire by themselves. Dry them flat outdoors.</li></ul></div></div>'''


def picker(): return '<p class="js region"><label>Shops in <select data-region>' + ''.join(f'<option value="{k}">{n}</option>' for k, n in REG) + '</select></label></p>'
def seen(): return f'<p class="cap">We looked at these shop pages on {S["seen"]}. Prices are without shipping, and both prices and stock change. No shop pays us, and any product with the same size will do.</p>'
