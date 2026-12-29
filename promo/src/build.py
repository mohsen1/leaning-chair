"""Builds site/index.html, one file with all pictures inside. Pictures: python src/promo_render.py
usage: python promo/src/build.py [folder with the pictures, default promo/pictures]"""
import base64, io, json, pathlib, sys
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[2]; SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else R/'promo/pictures'
GUIDE = 'guide/index.html'
TONES = [('red', 'Traffic red', '#ab1519'), ('yellow', 'Signal yellow', '#e6b019'), ('blue', 'Ultramarine blue', '#193278'), ('green', 'Mint green', '#226c45'), ('pink', 'Light pink', '#cc9ea4'), ('cream', 'Cream', '#e5e1d4'), ('ash', 'Bare ash', '#d9bf98')]
def pic(n, w, q=84):
    im = Image.open(next(SRC.glob(n+'.*'))).convert('RGB')
    if im.width > w: im = im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=6); return 'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()
def edge(n, side):
    """mean colour along one edge, so that the field beside the picture continues it"""
    im = Image.open(next(SRC.glob(n+'.*'))).convert('RGB'); w, h = im.size; box = dict(top=(0, 0, w, 6), bottom=(0, h-6, w, h), left=(0, 0, 6, h))[side]; return '#%02x%02x%02x' % im.crop(box).resize((1, 1), Image.BOX).getpixel((0, 0))
def lum(h): c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]; c = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c]; return .2126*c[0]+.7152*c[1]+.0722*c[2]
def ink(h): return '#ffffff' if 1.05/(lum(h)+.05) >= 4.5 else '#000000'
t = (R/'promo/src/page.html').read_text(); font = base64.b64encode(next((R/'manual/build/node_modules/@fontsource-variable/schibsted-grotesk/files').glob('*latin-wght-normal.woff2')).read_bytes()).decode()
D = [dict(bg=edge('tone_'+k, 'left')) for k, *_ in TONES]
for d in D: d['ink'] = ink(d['bg'])
rep = dict(guide=GUIDE, hero=pic('hero', 2400, 86), hero_tall=pic('hero_tall', 1100, 84), row=pic('row', 2400, 86), front=pic('front', 1500), parts=pic('parts', 2200), joint=pic('joint', 1500), tone_red=pic('tone_red', 1200), dots=''.join(f'<button type="button" aria-pressed="{"true" if i == 0 else "false"}"><i style="background:{h}"></i>{n}</button>' for i, (_, n, h) in enumerate(TONES)),
           tones=''.join(f'<img src="{pic("tone_"+k, 1200)}"{" class=on" if i == 0 else ""} alt="The chair in {n.lower()}">' for i, (k, n, _) in enumerate(TONES)))
t = t.replace('/*FONT*/', f"@font-face{{font-family:'Schibsted Grotesk Variable';src:url(data:font/woff2;base64,{font}) format('woff2');font-weight:400 900;font-display:swap}}\n:root{{--row:{edge('row', 'top')};--parts:{edge('parts', 'top')};--joint:{edge('joint', 'top')};--end:{edge('tone_red', 'left')};--hero:{edge('hero_tall', 'bottom')}}}").replace('/*TONES*/', json.dumps(D))
t = t.replace('<section class="paint" id="paint">', f'<section class="paint" id="paint" style="background:{D[0]["bg"]};color:{D[0]["ink"]}">')
for k, v in rep.items(): t = t.replace('{'+k+'}', v)
h = Image.open(next(SRC.glob('hero.*'))).convert('RGB'); k = round(h.width*630/1200); y = (h.height-k)//2+40; (R/'site').mkdir(exist_ok=True); h.crop((0, y, h.width, y+k)).resize((1200, 630), Image.LANCZOS).save(R/'site/preview.jpg', quality=88)      # picture for link previews
o = R/'site/index.html'; o.parent.mkdir(exist_ok=True); o.write_text(t); print(o, f'{len(t)/1e6:.1f} MB', {k: d for (k, *_), d in zip(TONES, D)}, edge('row', 'top'), edge('parts', 'top'), edge('joint', 'top'))
