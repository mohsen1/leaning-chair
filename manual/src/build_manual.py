"""Builds the self-contained offline manual: site/guide/index.html
Usage: python manual/src/build_manual.py [--strict]
Template expressions {{ ... }} are Python, evaluated against the same parameters as the CAD model."""
import base64, io, json, math, os, re, subprocess, sys, pathlib, html
ROOT = pathlib.Path(__file__).resolve().parents[2]; SRC, BLD = ROOT/'manual/src', ROOT/'manual/build'; sys.path.insert(0, str(ROOT/'src'))
import chair_params as cp
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
STRICT = '--strict' in sys.argv; missing = []
esc = html.escape
D = cp.derived(); H = D['h']; T = D['theta_deg']; t = math.radians(T); M = cp.members(); J = cp.joints()
W = lambda e, f, z=0: cp.to_world((e, f, z))
RHO = 0.69e-6

# ---------------------------------------------------------------- images
CACHE = {}
def datauri(path, width=1400, q=80, crop=None, fmt='WEBP'):
    p = ROOT/path
    if not p.exists(): missing.append(str(path)); return None
    k = (str(p), width, q, crop, fmt)
    if k not in CACHE:
        im = Image.open(p); im = im.convert('RGBA') if im.mode in ('P', 'LA', 'RGBA') else im.convert('RGB')
        if im.mode == 'RGBA': bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
        if crop: w, h = im.size; im = im.crop((int(crop[0]*w), int(crop[1]*h), int(crop[2]*w), int(crop[3]*h)))
        if im.width > width: im = im.resize((width, round(im.height*width/im.width)), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, fmt, quality=q, method=6); CACHE[k] = (f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode(), im.size)
    return CACHE[k]
def img(path, alt, width=1400, q=80, crop=None, cls='', lazy=True):
    r = datauri(path, width, q, crop)
    if not r: return '<div class="todo" style="aspect-ratio:4/3;background:#cfcec8;display:grid;place-items:center;color:#5b5d60;font-size:15px">Picture still to come</div>'
    u, (w, h) = r; return f'<img src="{u}" alt="{esc(alt, True)}" width="{w}" height="{h}"{" loading=lazy" if lazy else ""} decoding="async"{f" class={cls}" if cls else ""}>'
def fig(path, alt, cap='', **k): return f'<figure>{img(path, alt, **k)}{f"<figcaption>{cap}</figcaption>" if cap else ""}</figure>'
# ---------------------------------------------------------------- diagrams from the parameters
def poly(pts, **a): return '<polygon points="' + ' '.join(f'{x:.1f},{-y:.1f}' for x, y in pts) + '" ' + ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in a.items()) + '/>'
def line(x0, y0, x1, y1, **a): return f'<line x1="{x0:.1f}" y1="{-y0:.1f}" x2="{x1:.1f}" y2="{-y1:.1f}" ' + ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in a.items()) + '/>'
def text(x, y, s, size=26, anchor='middle', fill='currentColor', w=400): return f'<text x="{x:.1f}" y="{-y:.1f}" text-anchor="{anchor}" style="font-size:{size}px;fill:{fill};font-weight:{w}">{s}</text>'
def elevation(theta, step, seat, ang=None, tri=False, extra='', vb=(-330, -860, 700, 900), title=''):
    """front elevation. theta lean, step: right side slid up along its own axis, seat: 'rail' or 'level'"""
    a = math.radians(theta); h = 370*math.tan(a) if step else 0; R = lambda e, f: (-185*math.cos(a) + e*math.cos(a) + f*math.sin(a) - (0 if theta == 0 else 62), -e*math.sin(a) + f*math.cos(a) + 15*math.sin(a) + (0 if step or not theta else 370*math.sin(a)*0))
    box = lambda e0, e1, f0, f1: [R(e0, f0), R(e1, f0), R(e1, f1), R(e0, f1)]
    O = dict(fill='#17181a', stroke='#f7f7f4', stroke_width=2.2); s = ''
    s += line(-330, 0, 370, 0, stroke='currentColor', stroke_width=2)
    s += poly(box(-15, 15, 0, 800), **O) + poly(box(355, 385, h, 800+h), **O) + poly(box(15, 355, 770, 800), **O)
    s += poly(box(-15, 15, 0, 445), **O) + poly(box(355, 385, h, 445+h), **O) + poly(box(15, 355, 415, 445), **O)
    if seat == 'level': s += poly([R(15, 415+30), R(355, 445+0), R(355, 445+h)], fill='#a34a26', stroke='none') if tri else ''
    if seat == 'level': s += poly([R(15, 415), R(355, 415 + 340*math.tan(a)), R(355, 445+h), R(15, 445)], fill='#d9bf98', stroke='#17181a', stroke_width=2)
    if seat == 'rail': s += poly(box(15, 355, 415, 445), fill='#d9bf98', stroke='#17181a', stroke_width=2)
    if seat == 'level': s += poly([R(15, 445), R(355, 445), R(355, 415 + 340*math.tan(a)), R(15, 415)][:3] if False else [R(15, 415), R(355, 415), R(355, 415+340*math.tan(a))], fill='#a34a26' if tri else 'none', fill_opacity='.85', stroke='#a34a26' if tri else 'none') 
    if seat == 'level' and tri: s += poly(box(15, 355, 415, 445), fill='none', stroke='#17181a', stroke_width=2.2)
    return f'<svg viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" role="img" aria-label="{esc(title, True)}" style="width:100%">{s}{extra}</svg>'

XL = W(15, 0)[0]   # each foot stands on its lower right-hand edge
XR = W(370+15, H)[0]; seat_x = (W(15, 445)[0] + W(355, 445+H)[0])/2; share_r = (seat_x - XL)/(XR - XL)
def loadpath():
    a = t; s = line(-330, 0, 330, 0, stroke='currentColor', stroke_width=2); P = lambda b: [W(b[0][0], b[1][0])[:2], W(b[0][1], b[1][0])[:2], W(b[0][1], b[1][1])[:2], W(b[0][0], b[1][1])[:2]]
    for k in ('P01', 'P02', 'P07', 'P03', 'P04', 'P05'): s += poly(P(M[k]['box']), fill='#17181a', fill_opacity='.14', stroke='#17181a', stroke_width=1.6)
    sl, sr = W(15, 445)[:2], W(355, 445+H)[:2]; s += poly([W(15, 415)[:2], W(355, 415+340*math.tan(a))[:2], sr, sl], fill='#d9bf98', stroke='#17181a', stroke_width=1.6)
    ar = lambda x, y0, y1, c, w=6: line(x, y0, x, y1 + (14 if y1 < y0 else -14), stroke=c, stroke_width=w) + poly([(x-11, y1 + (20 if y1 < y0 else -20)), (x+11, y1 + (20 if y1 < y0 else -20)), (x, y1)], fill=c)
    s += ar(seat_x, 640, 446, '#a34a26') + text(seat_x, 655, 'your weight', 25, fill='#a34a26', w=600) + line(seat_x, 440, seat_x, -6, stroke='#a34a26', stroke_width=2, stroke_dasharray='9 8')
    s += ar(XL, -95, -4, '#17181a') + ar(XR, -130, -4, '#17181a', 9) + text(XL, -128, f'{(1-share_r)*100:.0f} %', 30, w=600) + text(XR, -163, f'{share_r*100:.0f} %', 30, w=600)
    s += line(XL, 28, seat_x, 28, stroke='#17181a', stroke_width=1.4) + line(seat_x, 28, XR, 28, stroke='#17181a', stroke_width=1.4) + text((XL+seat_x)/2, 38, f'{seat_x-XL:.0f} mm', 23) + text((XR+seat_x)/2-14, 38, f'{XR-seat_x:.0f} mm', 23)
    return f'<svg viewBox="-330 -840 660 1020" role="img" aria-label="Front view with the weight line landing between the feet" style="width:100%;max-height:760px">{s}</svg>'

# ---------------------------------------------------------------- part data
def cuts(p):
    ends = [f"{j['id']}: blind twin mortises (27 deep) for {j['loose_part']} ({j['T']-cp.FIT_T:g} x {j['TH']-cp.FIT_H:g} x {j['length']+j['lr']:g})" for j in J if j['rail'] == p]
    ms = [f"{j['id']} (pair, {j['mdepth']:g} deep) for {j['rail']}" for j in J if j['post'] == p]
    return ends, ms
def seat_spec(even):
    """the two seat versions; length over all measured along the board"""
    d = cp.derived(seat='even' if even else 'wedge'); (a0, a1), (b0, b1) = d['seat_left'], d['seat_right']; w = math.atan2(d['h'], cp.SPAN) if even else t
    u = [e*math.cos(w)+f*math.sin(w) for e, f in ((15, a0), (15, a1), (355, b0), (355, b1))]
    thick = f"{(a1-a0)*math.cos(w):.1f} mm thick everywhere" if even else f"{(a1-a0)*math.cos(w):.1f} mm thick at the left edge, {(b1-b0)*math.cos(w):.1f} mm at the right edge"
    vol = (json.loads((BLD/'chair.json').read_text()).get('altSeat', {}) if even else next(p for p in json.loads((BLD/'chair.json').read_text())['parts'] if p['id'] == 'P12')).get('vol', 0)
    return [('Version', 'E, even board' if even else 'W, wedge'), ('Finished size', f"{max(u)-min(u):.1f} x {340-2*cp.SEAT_GAP:.0f} mm over all, {thick}"), ('Ends', 'both ends are cut at an angle and left 100 % bare before closing'), ('Slots', 'three 8 x 22, 26 deep, in each end (DF 500: 25 deep, trim Domino to 38.5)'), ('Grain', 'left to right, flat sawn, arched figure on top, two or three wide boards'), ('Gap', f'in front and behind, sized for {cp.MC_MAX:g} % MC (~75 % RH) by the moisture table'), ('Weight', f"{vol*RHO*1e6/1000:.2f} kg")]
def part_specs():
    try: vol = {p['id']: p['vol'] for p in json.loads((BLD/'chair.json').read_text())['parts']}
    except Exception: vol = {}
    out = []
    grain = {'f': 'along the length, straight', 'e': 'along the length', 'z': 'along the length'}
    for k, m in M.items():
        L = {'e': 340, 'f': m['box'][1][1]-m['box'][1][0], 'z': 340}[m['axis']]; tn, ms = cuts(k)
        s = [('Finished size', f'{L:g} x 30 x 30 mm' + (' (plain square-ended rail with end mortises)' if tn else f' (foot bevel-cut {T:g}° flat, {D["foot_flat"]:.1f} x 30 mm floor face)'))]
        if tn: s.append(('Rail end mortises', '; '.join(tn)))
        if ms: s.append(('Post mortises', ', '.join(ms)))
        s += [('Ends', f'top square, foot bevel-cut {T:g}° parallel to floor' if m['axis'] == 'f' else 'cut square, 90°'), ('Grain', grain[m['axis']]), ('Weight', f"{vol.get(k, L*.9)*RHO*1e6:.0f} g")]; out.append(dict(id=k, name=m['name'], spec=s))
    out.append(dict(id='P12', name='Seat', spec=seat_spec(False), specE=seat_spec(True)))
    out.append(dict(id='H01', name='Seat loose tenons, 6 pieces', spec=[('Type', 'beech, 8 x 22 x 40 mm (Festool Domino 8x40, 494940; trim to 38.5 mm for DF 500)'), ('Position', 'three on each side of the seat, 115 mm apart'), ('Glue', 'all six glued into the seat; only the middle one on each side glued into the rail'), ('Why', 'the outer four slide dry in 30.0 x 8.30 mm rail slots so the seat moves up to 14 % MC')]))
    out.append(dict(id='H02_H07', name='Frame loose twin tenons, 28 pieces', spec=[('Types', 'H02 (16 pcs, 5.8x25.4x48), H03 (4 pcs, 5.8x19.4x48), H04 (2 pcs, 4.8x25.4x48), H05 (2 pcs, 4.8x19.4x48), H06 (2 pcs, 5.8x25.4x34), H07 (2 pcs, 5.8x19.4x34)'), ('Material', 'straight-grained kiln-dried ash, full-radius long edges (R2.90/R2.40), 0.8 tip chamfer'), ('Adhesive', 'slow-set structural toughened epoxy (West System G/flex 650 or 105/206 + silica); 0.20 mm nominal thickness clearance'), ('Why', 'eliminates unmachinable end-grain slots and PVAc open-time/creep risks; bench-epoxied 25 mm into rail ends first')]))
    return out

# ---------------------------------------------------------------- stability constants for the tool (read live from fea/global/stability.json)
def stab():
    sx = lambda e, f: W(e, f)[0]
    mj = ROOT/'fea/global/stability.json'
    st = json.loads(mj.read_text())['10']
    ct = st['contact']; e22 = st['en1022']
    m = round(float(st['mass_kg']), 2); cog = [round(float(st['cog'][0]), 1), round(float(st['cog'][2]), 1)]
    x0, x1 = round(float(ct['xL']), 1), round(float(ct['xR']), 1)
    z0, z1 = round(float(ct['z'][0]), 1), round(float(ct['z'][1]), 1)
    sc_x = round(float(st['seat_centre'][0]), 1)
    # Use the EXACT EN 1022 load points so both lean-side presets honestly report tipping, matching the EN 1022 table!
    p_right = [round(float(v), 1) for v in e22['Sideways, lean side (7.3.4)']['load_point_XZ']]
    p_corner = [round(float(v), 1) for v in e22['Corner front, lean side (7.3.3)']['load_point_XZ']]
    p_left = [round(float(v), 1) for v in e22['Sideways, other side (7.3.4)']['load_point_XZ']]
    return dict(mass=m, cog=cog, poly=dict(x0=x0, x1=x1, z0=z0, z1=z1),
        feet=[[x0 + 15, -200], [x0 + 15, 170], [x1 - 15, -200], [x1 - 15, 170]],
        seat=dict(x0=sx(15, 445), x1=sx(355, 445+H), z0=-170+cp.SEAT_GAP, z1=170-cp.SEAT_GAP),
        frame=dict(x0=sx(-15, 445), x1=sx(385, 445+H)), seatCentre=[sc_x, 0], pushHeight=860,
        presets=dict(centre=[sc_x, 0], right=p_right, left=p_left, corner=p_corner))

# ---------------------------------------------------------------- stress viewer: supplied by src/global_viewer (fea/viewer)
def fe():
    p = BLD/'fe.json'; return json.loads(p.read_text()) if p.exists() else (missing.append('fe.json') or None)

def film():
    p = BLD/'film.json'; return json.loads(p.read_text()) if p.exists() else (missing.append('film.json') or None)

def build():
    sys.modules.setdefault('build_manual', sys.modules[__name__]); import content as C
    ctx = {**{k: v for k, v in globals().items() if not k.startswith('__')}, **{k: v for k, v in vars(C).items() if not k.startswith('__')}}; tpl = (SRC/'template.html').read_text()
    subprocess.run([str(BLD/'node_modules/.bin/esbuild'), str(SRC/'main.js'), '--bundle', '--minify', '--format=iife', '--target=es2020', f'--outfile={BLD}/bundle.js', '--log-level=warning'], check=True, env={'NODE_PATH': str(BLD/'node_modules'), 'PATH': os.environ.get('PATH', '') + ':/usr/bin:/bin:/usr/local/bin:/opt/node22/bin'})
    font = base64.b64encode(next((BLD/'node_modules/@fontsource-variable/schibsted-grotesk/files').glob('*latin-wght-normal.woff2')).read_bytes()).decode()
    css = f"@font-face{{font-family:'Schibsted Grotesk Variable';src:url(data:font/woff2;base64,{font}) format('woff2');font-weight:400 900;font-display:swap}}" + (SRC/'style.css').read_text()
    chair = json.loads((BLD/'chair.json').read_text()); data = dict(chair=chair, parts=part_specs(), stab=stab(), fe=fe(), film=film(), colours=C._o.colours(), seats=C._o.SEATS); chair['seatTex'] = {k: datauri(f'renders/web/seat_top_{k}.jpg', 900, 74)[0] for k in ('natural', 'paint') if (ROOT/f'renders/web/seat_top_{k}.jpg').exists()}
    body = re.sub(r'\{\{(.+?)\}\}', lambda m: str(eval(m[1].strip(), ctx)), tpl, flags=re.S)
    js = (BLD/'bundle.js').read_text().replace('</script', '<\\/script')
    out = body.replace('/*CSS*/', css).replace('/*DATA*/', json.dumps(data, separators=(',', ':')).replace('</', '<\\/')).replace('/*JS*/', js)
    f = ROOT/'site/guide/index.html'; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(out); print(f, f'{f.stat().st_size/1e6:.1f} MB', 'missing:', sorted(set(missing)))
    if STRICT and missing: sys.exit(1)
if __name__ == '__main__': build()
