"""Colour section and 'Have it made' section of the manual. Colours come from research/colours.json."""
import json, html, re
import build_manual as B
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


SEATS = dict(wedge='Seat: version W, the wedge as in the 3D file, 29.5 mm thick on the left and 34.75 mm on the right (sheet C95-14).', even='Seat: version E, the even board, 29.5 mm thick (sheet C95-14E). Please use the files marked "even board".')
def mail():
    default = colours()[0]['order']
    body = f'''Subject: One solid ash chair, drawings ready, painted

Hello,

I would like to have one chair made for my own private use. The drawings, STEP files and cutting tables are finished. I am looking for one company that cuts, mills, glues and paints it.

The chair
- Solid ash, no plywood. Eleven square bars 30 x 30 mm (1.18 in), the longest 800 mm, and one solid seat board, about 351 x 337 mm, glued up from two or three wide flat-sawn boards.
- Hidden joints: twin mortise and tenon, two tenons side by side. Mortises 6 mm and 5 mm wide, 24 mm deep, at two joints 10 mm deep. Please do not replace them with dowels or a single tenon without asking me.
- Size 544 x 400 x 793 mm (21.4 x 15.7 x 31.2 in), weight about 5.5 kg (12 lb).
- The frame leans 10 degrees to one side. This is intended.
- Colour: <span id="mail-colour">{esc(default)}</span>
- <span id="mail-seat">{esc(SEATS['wedge'])}</span>

Please quote separately for
1. all wooden parts, plus nine sample joints from the same boards,
2. gluing and breaking the sample joints, and telling me the results. Please wait for my OK before you glue the chair,
3. gluing the chair, including the jigs,
4. painting, including two painted sample boards on ash,
5. packing and delivery.

Delivery: [city, and the dates that suit you]

Can you tell me
- whether you do all of this in house, and what you would give to a partner,
- the earliest date you can deliver,
- whether you can work from metric drawings,
- the price, and how much you need in advance? I would like to pay in two steps: parts and samples first, the rest after the samples pass.

Attached: the shop brief, drawings, STEP and DXF files, cutting tables, jigs and guides. Please start with the shop brief, two pages.

Thank you'''
    return f'''<div style="margin-top:44px"><h3>A message you can send</h3><p style="margin-top:10px">Attach the shop brief, <code>docs/manufacturing/shop_brief.pdf</code>, and the folders <code>cad</code>, <code>cnc</code>, <code>drawings</code> and <code>jigs</code>. Your colour and seat are already in the text. Add the place and date of delivery, and ask several shops at the same time.</p><div class="mail" id="mail-text">{body}</div><button class="js" type="button" data-copy="#mail-text">Copy the message</button></div>''' + judge() + arrive()


def judge():
    import content as C
    good = ['They will cut twin tenons with 5 and 6 mm metric cutters. “We will use dowels instead” is a no.', 'They glue and break the sample joints, and wait for your OK.', 'They spray with open pores and send two painted sample boards.', 'They give a delivery date in writing.', 'You pay in two steps, the second one after the samples pass. Be careful with large deposits you cannot get back.', 'The chair travels insured, in a box, to your door.']
    return f'''<div class="two" style="margin-top:64px"><div><h3>How to judge an answer</h3><ul class="plain" style="margin-top:12px">{"".join(f"<li>{x}</li>" for x in good)}</ul></div>
<div><h3>What might it cost?</h3><p style="margin-top:12px">We have no quote for this chair. One chair with test joints and a sprayed finish is slow handwork, so expect a price nearer to custom furniture than to a chair from a shop.</p><h3 style="margin-top:34px">May a shop copy this chair?</h3><p style="margin-top:12px">The shape belongs to its designer and to FRAMA, and the rules differ from country to country. In Germany, for example, the law allows some private copies, but it is not clear whether that covers a paid workshop. Ask the designer or a lawyer if you are unsure. This is not legal advice.</p></div></div>
<h3 style="margin-top:56px">Reading the sample joint results</h3><p style="margin-top:10px;max-width:80ch">The shop breaks nine sample joints with a bucket hung 300 mm from the joint and tells you the weights. Compare them here before the chair is glued.</p>{C.outcomes()}'''


def arrive():
    items = [('Does it stand on all four feet?', 'On a flat hard floor, no more than a thin card (0.3 mm) fits under the lifted foot'),
             ('Does it lean the right way?', 'Seen from the front to the right, by 10°. Each foot stands on one edge. That is correct'),
             ('Is the seat level?', 'About 438 mm high at the left inner edge, 443 mm at the right one'),
             ('Are all joint lines closed?', 'Look at all fourteen. No gap, no filler, no step under your fingertip'),
             ('Can the seat move?', 'There is an open gap in front of the seat and behind it, free of paint and glue. Its width depends on wood and air: about 0.2 mm in damp air, about 2 mm with American or 3 mm with European ash in dry air. Front and rear are equal within 0.4 mm'),
             ('Is the paint even?', 'You can still see and feel the wood pores. No runs, no bare edges'),
             ('Did you get the papers?', 'Strength of the nine sample joints, wood moisture on the day the seat was cut, paint name and colour code, a small bottle of paint'),
             ('Do not sit on it yet', 'First load it as described under “First loading” in the arrival check: at least 7 days after gluing, blocks under the seat, a heavy box on the leaning side, nobody underneath. Water only up to 50 kg, then sandbags, tiles or weight plates')]
    lis = ''.join(f'<li><label><input type="checkbox" data-k="arrive.{i}"><span>{a}<em>{b}</em></span></label></li>' for i, (a, b) in enumerate(items))
    return f'<div id="list-arrive" style="margin-top:64px"><h3>When the chair arrives</h3><p class="cap" data-count="#list-arrive" style="margin:6px 0 14px"></p><ul class="check">{lis}</ul><p class="cap" style="margin-top:14px">Print the full version with all limits and the first loading: <code>docs/manufacturing/receiving_check.pdf</code>.</p></div>'


def colour_more():
    P = {x['system']: x for x in COL.get('systems', [])}
    rows = [('Sprayed, open pores', 'Solid red, and you still see and feel the grain', 'Our advice. A workshop has to spray it'),
            ('Sprayed, pores filled', 'Smooth like painted metal, no grain', 'Hides the ash and moves away from the original. Fine cracks can show at the joints'),
            ('Red dye under clear lacquer', 'Transparent red, strong grain. More wood red than bright red', 'The method of the black original, but the least bright'),
            ('Red hard-wax oil', 'Translucent to nearly solid, open pores', 'Best way at home. For example Osmo 3104 Flame Red. Easy to repair, wears faster')]
    t = ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in rows)
    gal = [('hero_red', 'Traffic red, RAL 3020')] + [(f'colour_{k}', n) for k, n in (('yellow', 'Signal yellow, RAL 1003'), ('blue', 'Ultramarine blue, RAL 5002'), ('green', 'Mint green, RAL 6029'), ('pink', 'Light pink, RAL 3015'), ('cream', 'Cream, RAL 9001'))]
    g = ''.join(f'<figure data-col="{n.split(", ")[1]}">{B.img(f"renders/web/{f}.jpg", "The chair in " + n, 700, 80)}<figcaption>{n}</figcaption></figure>' for f, n in gal)
    return f'''<div class="three" style="margin-top:48px">{g}</div>
<div class="two" style="margin-top:56px"><div><h3>Which red?</h3><p style="margin-top:12px"><strong>RAL 3020</strong> is our pick: a full, clear signal red. <strong>RAL 3028</strong> is a little lighter and warmer, with a hint of orange. <strong>RAL 3000</strong> is darker and slightly brown, more brick than bright. Open pores throw tiny shadows, so the finished chair looks a touch darker than the colour card. Ask for painted samples of RAL 3020 and RAL 3028 on ash and decide in daylight.</p></div>
<div><h3>What to write in the order</h3><p style="margin-top:12px">“Solid ash, opaque finish with open pores, grain not filled, RAL 3020, satin, thin clear satin coat on top, no paint in the joints or in the gaps around the seat.”</p><p>Many paint shops outside Europe can mix by RAL number too. Ask them not to swap it for a colour with a similar name.</p></div></div>
<div class="scroll" style="margin-top:44px"><table class="stack"><thead><tr><th>Finish</th><th>What you see</th><th>What we think</th></tr></thead><tbody>{t}</tbody></table></div>'''
