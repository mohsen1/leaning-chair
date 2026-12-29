"""Colour section and 'Have it made' section of the manual. Colours come from research/colours.json."""
import json, html
import build_manual as B
import shopping as SH
ROOT = B.ROOT
esc = lambda s: html.escape(str(s or ''), True)


def _load(p, default):
    f = ROOT/p
    if f.exists(): return json.loads(f.read_text())
    B.missing.append(p); return default


COL = _load('research/colours.json', dict(colours=[dict(code='RAL 3020', name_en='Traffic red', name_de='Verkehrsrot', hex='#BB1F11', character='')]))


def colours():
    """list for the 3D picker: fin = what the viewer needs, order = words for the enquiry"""
    out = []
    for c in COL['colours']:
        n = c['name_en'][0].upper() + c['name_en'][1:]; code = c['code']
        kind = 'natural' if 'natural' in n.lower() or 'natural' in code.lower() else 'black' if c.get('original') else c['hex']
        n = 'Black, like the original' if kind == 'black' else 'Natural ash' if kind == 'natural' else n; code = 'stain and lacquer' if kind == 'black' else code
        label = n if kind in ('natural', 'black') else f'{n}, {code}'
        swap = ' This colour replaces RAL 3020 in the shop brief and the drawings.'; order = ('no colour, natural ash with clear matt lacquer.' + swap if kind == 'natural' else 'black stain with clear matt lacquer, like the original.' + swap if kind == 'black' else f"{c['name_en'].lower()} {code}, sprayed, satin, open pores (the wood grain stays visible)." + ('' if code == 'RAL 3020' else swap))
        out.append(dict(fin=kind, label=label, text=c['character'], order=order, hex=c['hex'], short=n, code=code))
    return out


def swatches():
    r = ''
    for c in colours():
        r += f'<button type="button" data-colour="{c["fin"]}" aria-pressed="false" aria-label="{esc(c["label"])}"><i style="background:{c["hex"]}"></i><span>{esc(c["short"])}<br><small>{esc(c["code"]) if c["fin"] != "natural" else "clear lacquer"}</small></span></button>'
    return r


def dots():
    return ''.join(f'<button type="button" data-colour="{c["fin"]}" aria-pressed="false" aria-label="{esc(c["label"])}" style="--d:{c["hex"]}"></button>' for c in colours())


SEATS = dict(wedge='Seat: version W, the wedge as in the 3D file, 29.5 mm thick on the left and 34.75 mm on the right (sheet C95-14; please note any extra setup charge for the taper).', even='Seat: version E, the even board, 29.5 mm thick (sheet C95-14E). Please use the files marked "even board".')
def mail():
    default = colours()[0]['order']
    sz = (ROOT/'site/turnkey_order.zip').stat().st_size/1e6 if (ROOT/'site/turnkey_order.zip').exists() else 0.
    body = f'''Subject: Turnkey quote: one solid ash chair (Version 3 loose twin tenons, drawings ready)

Hello,

I would like to have one chair made for my own private use. Complete drawings, STEP/DXF files and CNC cutting tables are ready. I am looking for one company to machine, test, epoxy-glue, finish and deliver it.

The chair (Version 3)
- Solid kiln-dried ash (European or American white ash). Eleven 30 x 30 mm bars (longest 800 mm), feet bevel-cut 10 degrees flat to the floor, and one solid flat-sawn seat board (~351 x 333 mm painted, cut to the 14 % MC table).
- Hidden joints: blind twin mortises in BOTH post and rail end (6 mm and 5 mm wide, contour-milled, +/-0.08 mm pair pitch), joined by 28 milled ash loose twin tenons (H02 to H07) + slow-set structural toughened epoxy (West System G/flex 650 or 105/206 + silica). Please do not substitute dowels, single tenons or PVAc without asking.
- Size ~544 x 400 x 790 mm (21.4 x 15.7 x 31.1 in), weight about 5.5 kg (12 lb).
- The frame leans 10.0 degrees sideways by design (feet cut 10 degrees parallel to the floor).
- Colour: <span id="mail-colour">{esc(default)}</span>
- <span id="mail-seat">{esc(SEATS['wedge'])}</span>

Please quote separately for
1. wood, CNC parts and 58 milled ash loose tenons (28 chair + 30 test) + 9 sample joint pieces,
2. epoxy-gluing and breaking the 9 sample joints and sending results (please wait for my OK before gluing the chair),
3. plywood jigs (or shop fixture) and epoxy assembly,
4. open-pore finishing + two painted ash sample boards + 100 ml touch-up paint,
5. insured packing and delivery (plus any extra charge if Seat W taper is chosen over Seat E).

Delivery: [city, and dates that suit you]

Can you confirm: whether all work stays in-house (or name finishing partner), earliest delivery date, metric CNC capability, milestone payment (parts + samples first; balance after samples pass), and that local copyright/design law permits paid fabrication of a private copy?

Attached: turnkey order ZIP (start with START_HERE_shop_brief.pdf).

Thank you'''
    return f'''<div style="margin-top:44px"><h3>A message and turnkey package you can send</h3>
<p style="margin-top:10px">Download the turnkey package below and attach it to your email. Your colour and seat choice are already filled into the template.</p>
<p style="margin:18px 0"><a class="btn fill" href="{SH.hosted("turnkey_order.zip")}">Download turnkey order ZIP ({sz:.1f} MB)</a> <a class="plainlink" href="{SH.hosted("shop_brief.pdf")}" target="_blank" rel="noopener">Read shop brief (PDF)</a></p>
<div class="mail" id="mail-text">{body}</div><button class="js" type="button" data-copy="#mail-text">Copy the message</button></div>''' + judge() + arrive()


def judge():
    import content as C
    good = ['They will contour-mill 5 and 6 mm blind twin mortises (±0.08 mm pitch), mill full-radius ash loose tenons (H02 to H07), and bond with structural toughened epoxy.', 'They glue and break all 9 sample joints first and wait for your written OK.', 'They spray open-pore satin finish and send two ash sample boards + touch-up paint.', 'They quote Seat E and any Seat W taper setup cleanly, with a written delivery date.', 'Milestone payment: parts + samples first; balance only after samples pass.', 'The finished chair travels upright, cured and insured.']
    return f'''<div class="two" style="margin-top:64px"><div><h3>How to judge an answer</h3><ul class="plain" style="margin-top:12px">{"".join(f"<li>{x}</li>" for x in good)}</ul></div>
<div><h3>What might it cost?</h3><p style="margin-top:12px">A one-off chair with 58 milled loose tenons, 9 destructive sample breaks, custom jigs and booth spraying typically runs <strong>$1,800 to $3,200+ USD</strong> (or <strong>€1,500 to €2,800+ EUR</strong>) from a bespoke furniture shop, compared with roughly <strong>€935 to €1,025 / $1,235 to $1,395</strong> for the original FRAMA 9.5° Chair. DIY assembly from CNC-cut parts typically runs $1,150 to $1,950 including tools.</p>
<h3 style="margin-top:34px">May a paid shop copy this chair?</h3><p style="margin-top:12px">The design belongs to Rasmus Bækkel Fex and FRAMA, and intellectual-property rules vary by country. In Germany, for example, <strong>Sec. 53(1) sentence 2 UrhG explicitly limits third-party private copies to unpaid (<em>unentgeltlich</em>) fabrication</strong>, meaning paying a commercial workshop to reproduce a copyright-protected design is generally not covered by the private-copy exception. Check local law or ask the rights holder before commissioning paid fabrication. This is not legal advice.</p></div></div>
<h3 style="margin-top:56px">Reading the sample joint results</h3><p style="margin-top:10px;max-width:80ch">The shop breaks nine sample joints with a bucket hung 300 mm from the joint and sends you the breaking weights and fracture photos. Compare them here before approving chair assembly.</p>{C.outcomes()}'''


def arrive():
    items = [('Does it sit flat on all four bevel-cut feet?', 'On a hard flat floor, no more than 0.30 mm rocking under the fourth foot; all four feet are bevel-cut 10° parallel to the floor with 25 mm square felt pads'),
             ('Does it lean the right way?', 'Seen from the front to the right by 10.0° ±0.2°; right rear post P02 stands 64.2 ±0.8 mm higher vertically than P01'),
             ('Is the seat level?', 'About 433 mm high at the left inner edge, 438 mm at the right inner edge (±2 mm)'),
             ('Are all 14 joint lines closed?', 'A sheet of 0.1 mm printer paper does not enter any shoulder; zero cracks in paint at frame joints'),
             ('Can the seat move freely?', 'Open gap front and rear along the left overlap, equal within 0.4 mm, sized for up to 14 % MC (~75 % RH); 0.3 mm card slides freely'),
             ('Is the paint cured and open-pore?', 'Grain texture still visible and tactile; no runs, no soft/tacky paint'),
             ('Did you get the papers and pre-glue photos?', 'Pre-glue photos showing twin mortises & loose ash tenons, 9 sample breaking weights, moisture/cut-depth note, paint data sheet, >= 100 ml touch-up paint'),
             ('Do not sit on it yet', 'Complete dead-weight proof loading first (72 h after epoxy AND after full paint cure; catch blocks under seat, side box on lean side, water <= 50 kg)')]
    lis = ''.join(f'<li><label><input type="checkbox" data-k="arrive.{i}"><span>{a}<em>{b}</em></span></label></li>' for i, (a, b) in enumerate(items))
    return f'<div id="list-arrive" style="margin-top:64px"><h3>When the chair arrives</h3><p class="cap" data-count="#list-arrive" style="margin:6px 0 14px"></p><ul class="check">{lis}</ul><p class="cap" style="margin-top:14px">Print the full 15-point checklist and first loading steps: <a href="{SH.hosted("receiving_check.pdf")}" target="_blank" rel="noopener">receiving_check.pdf</a>.</p></div>'


def colour_more():
    rows = [('Path C: Sprayed, open pores', 'Solid red, grain still visible and tactile', 'Factory look. Best done in a spray booth (EM6500 / Hesse)'),
            ('Path A: Brushed & foam-rolled waterborne enamel', 'Solid satin colour, subtle grain, no spray booth', 'Best DIY painted finish. Respect 5 to 30 day full-cure time'),
            ('Path B: Hard-wax oil (e.g. Osmo 3104)', 'Translucent to nearly solid, open pores', 'Easiest & fastest DIY finish. Easy to spot-repair; oily rags are a fire hazard'),
            ('Black stain + clear matt lacquer', 'Transparent black wood grain', 'Look of the original FRAMA chair')]
    t = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    gal = [('hero_red', 'Traffic red, RAL 3020')] + [(f'colour_{k}', n) for k, n in (('yellow', 'Signal yellow, RAL 1003'), ('blue', 'Ultramarine blue, RAL 5002'), ('green', 'Mint green, RAL 6029'), ('pink', 'Light pink, RAL 3015'), ('cream', 'Cream, RAL 9001'))]
    g = ''.join(f'<figure data-col="{n.split(", ")[1]}">{B.img(f"renders/web/{f}.jpg", "The chair in " + n, 700, 80)}<figcaption>{n}</figcaption></figure>' for f, n in gal)
    return f'''<div class="three" style="margin-top:48px">{g}</div>
<div class="two" style="margin-top:56px"><div><h3>Which red?</h3><p style="margin-top:12px"><strong>RAL 3020</strong> is our pick: a full, clear signal red. <strong>RAL 3028</strong> is a little lighter and warmer. <strong>RAL 3000</strong> is darker brick red. Open pores cast tiny shadows, so the finished chair looks slightly darker than a glossy swatch. Test on ash offcuts in daylight.</p></div>
<div><h3>What to write in the order</h3><p style="margin-top:12px">“Solid ash, opaque finish with open pores, grain not filled, RAL 3020, satin, thin clear satin coat on top, no paint in the joints, seat ends left bare before closing, and paper strips in the seat gaps.”</p><p>Many paint shops outside Europe can tint by RAL code or scan a physical RAL K7 swatch card.</p></div></div>
<div class="scroll" style="margin-top:44px"><table class="stack"><thead><tr><th>Finish path</th><th>What you see</th><th>What we think</th></tr></thead><tbody>{t}</tbody></table></div>'''
