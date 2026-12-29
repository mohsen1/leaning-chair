"""Makes a PDF next to each document that a customer or a shop has to read. The text comes from the Markdown files, so both always say the same.
  docs/manufacturing/assembly_guide.pdf (with pictures from renders/web), receiving_check.pdf (with the measured front view), part_specs.pdf (landscape)
  docs/testing/prototype_protocol.pdf
A4, page numbers, bookmarks. main() reads every PDF back: no table wider than the page, no Markdown signs left, no missing glyph.
Run:  python src/docs_pdf.py          (python src/drawings_docs.py writes the Markdown files first and then calls this)"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily, stringWidth
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Table, TableStyle, Spacer, Image, KeepTogether, CondPageBreak, PageBreak, Flowable
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PIC = f'{ROOT}/renders/web'; MM = 72/25.4
def _font_paths():
    lin = '/usr/share/fonts/truetype/liberation/LiberationSans-'
    if os.path.exists(lin+'Regular.ttf'):
        return dict(L=lin+'Regular.ttf', LB=lin+'Bold.ttf', LI=lin+'Italic.ttf', LBI=lin+'BoldItalic.ttf')
    mac = '/System/Library/Fonts/Supplemental/Arial'
    if os.path.exists(mac+'.ttf'):
        return dict(L=mac+'.ttf', LB=mac+' Bold.ttf', LI=mac+' Italic.ttf', LBI=mac+' Bold Italic.ttf')
    raise FileNotFoundError('Neither LiberationSans nor macOS Arial TTF fonts found')
_FP = _font_paths()
for n in ('L', 'LB', 'LI', 'LBI'): pdfmetrics.registerFont(TTFont(n, _FP[n]))
registerFontFamily('L', normal='L', bold='LB', italic='LI', boldItalic='LBI')
INK, GREY, PALE, LINE, RED, ROSE = (HexColor(c) for c in ('#1B1B1B', '#666666', '#F1EFEC', '#C9C5BF', '#BE1622', '#FBECEC'))
MARGIN = 17*MM; TOP = 17*MM; BOTTOM = 17*MM
P = ParagraphStyle('p', fontName='L', fontSize=10.5, leading=14.6, textColor=INK, spaceAfter=6, bulletFontName='L', bulletFontSize=10.5)
H1 = ParagraphStyle('h1', parent=P, fontName='LB', fontSize=23, leading=27, spaceAfter=9)
H2 = ParagraphStyle('h2', parent=P, fontName='LB', fontSize=14.5, leading=18, spaceBefore=13, spaceAfter=5, keepWithNext=1)
H3 = ParagraphStyle('h3', parent=P, fontName='LB', fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4, keepWithNext=1)
LEAD = ParagraphStyle('lead', parent=P, keepWithNext=1)
LI1 = ParagraphStyle('li1', parent=P, leftIndent=17, bulletIndent=3, spaceAfter=3.6); LI2 = ParagraphStyle('li2', parent=LI1, leftIndent=32, bulletIndent=20, spaceAfter=2.4)
NUM = ParagraphStyle('num', parent=LI1, leftIndent=19, bulletIndent=0, bulletFontName='LB', bulletFontSize=10.5)
CAP = ParagraphStyle('cap', parent=P, fontSize=9, leading=12, textColor=GREY, spaceAfter=9)
QUOTE = ParagraphStyle('quote', parent=P, spaceAfter=0)

# picture for a heading: (file in renders/web, caption, width in mm)
PICTURES = {
 'parts_brief': {'What gets cut': ('cuts', 'Red: every cut. Posts and legs are turned so that you see both faces with mortises. The numbers are millimetres from the foot end to the middle of the mortise, with the rail that goes in. All mortises are 24 deep unless marked. The rails are seen from above, so that both tenons show. Exact sizes: drawing sheets C95-04 to C95-18 and the cutting tables.', 168)},
 'assembly_guide': {
  'Step 1.': ('step_01_parts', 'The eleven bars, the seat and the six loose tenons.', 100),
  'Step 2.': ('detail_twin_tenon', 'One joint, open: two thin tenons and their two mortises.', 92),
  'Step 3.': ('step_03_left_frame_open', 'Left side frame on the board G01, outer face down.', 100),
  'Step 4.': ('step_04_left_frame_clamped', 'Left side frame with the two clamps. The two darker blocks are the waxed dummy tenons. The clamp over them needs at least 85 mm reach.', 100),
  'Step 5.': ('step_07_seat_tenons', 'The six loose tenons go into the seat ends. The paint on the hidden faces is not shown here.', 100),
  'Step 6.': ('step_09_seat', 'Stage 2: left frame on blocks, rails in place, the seat goes in between them.', 100),
  'Step 7.': ('step_11_clamped_in_jig', 'The closed chair stands upright in the closing jig, clamped from left to right.', 94),
  'Step 8.': ('step_12_level', 'The finished frame leans to the right, seen from the front. The angle gauge G09 checks it.', 84),
  'Step 10.': ('hero_red', 'The colour that is ordered: RAL 3020, open pores. Shown with seat version W.', 78)},
 'prototype_protocol': {'2.': ('detail_sample_joint', 'A sample joint in the vice. The bucket hangs 300 mm from the shoulder.', 96)}}


def rich(t):
    """inline Markdown to reportlab markup"""
    t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'); code = []
    t = re.sub(r'`([^`]+)`', lambda m: code.append(m.group(1)) or f'\x00{len(code)-1}\x00', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t); t = re.sub(r'(?<![\w*])\*([^*\n]+?)\*(?![\w*])', r'<i>\1</i>', t); t = re.sub(r'\[([^\]]+)\]\((https?://[^)]+)\)', r'<link href="\2"><u>\1</u></link>', t)
    return re.sub('\x00(\\d+)\x00', lambda m: f'<font color="#4A4A4A"><i>{code[int(m.group(1))]}</i></font>', t)
bare = lambda t: re.sub(r'<[^>]+>', '', rich(t)).replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')


class Table_:
    """a table whose columns follow the text: no word is cut, no table is wider than the page"""
    PAD = 4.
    def __init__(s, rows, width):
        s.rows = rows; s.n = len(rows[0]); assert all(len(r) == s.n for r in rows), [r for r in rows if len(r) != s.n][:2]; s.width = width
        for size in (9.4, 9., 8.6, 8.2, 7.8, 7.4, 7.):
            s.size = size; s.w = s.columns(size)
            if s.w: break
        assert s.w, ('table too wide', rows[0])
    def columns(s, size):
        lo, hi = [], []
        for c in range(s.n):
            cells = [r[c] for r in s.rows]; w = lambda t, f: stringWidth(t, f, size); f = lambda i, t: 'LB' if i == 0 or '**' in t else 'L'
            word = max([w(x, f(i, t)) for i, t in enumerate(cells) for x in re.split(r'\s+', bare(t))] or [0]); full = max(w(bare(t), f(i, t)) for i, t in enumerate(cells)); empty = sum(not t.strip() for t in cells[1:]) > .6*len(cells[1:])
            lo.append(max(word, 58 if empty else 14)+2*s.PAD+1); hi.append(max(full, 74 if empty else 14, word)+2*s.PAD+1)      # empty columns are for writing by hand
        if sum(lo) > s.width: return None
        if sum(hi) <= s.width: return hi if sum(hi) < .72*s.width else [h*s.width/sum(hi) for h in hi]
        w = lo[:]; rest = s.width-sum(lo); want = [min(h, 3.2*s.width/s.n)**.75-l**.75*.6 for l, h in zip(lo, hi)]; want = [max(0., q) for q in want]; tot = sum(want) or 1.
        w = [min(h, l+rest*q/tot) for l, h, q in zip(lo, hi, want)]; left = s.width-sum(w)
        open_ = [i for i in range(s.n) if w[i] < hi[i]-1]; return [q+(left/len(open_) if i in open_ else 0) for i, q in enumerate(w)] if open_ else w
    def flow(s):
        st = ParagraphStyle('tc', parent=P, fontSize=s.size, leading=s.size*1.27, spaceAfter=0); hd = ParagraphStyle('th', parent=st, fontName='LB'); write = any(sum(not r[c].strip() for r in s.rows[1:]) > .6*len(s.rows[1:]) for c in range(s.n))
        head = any(c.strip() for c in s.rows[0]); T = Table([[Paragraph(rich(v), hd if i == 0 else st) for v in r] for i, r in enumerate(s.rows)], colWidths=s.w, repeatRows=1 if head else 0, hAlign='LEFT', spaceBefore=3, spaceAfter=9)
        sty = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), s.PAD), ('RIGHTPADDING', (0, 0), (-1, -1), s.PAD), ('TOPPADDING', (0, 0), (-1, -1), 2.6), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.6), ('LINEBELOW', (0, 0), (-1, -1), .5, LINE), ('LINEABOVE', (0, 0), (-1, 0), .5, LINE), ('BACKGROUND', (0, 0), (-1, 0), PALE)]
        if write: sty += [('BOTTOMPADDING', (0, 1), (-1, -1), 7), ('TOPPADDING', (0, 1), (-1, -1), 5), ('LINEAFTER', (0, 0), (-2, -1), .5, LINE)]
        T.setStyle(TableStyle(sty)); return T


class FrontView(Flowable):
    """the measured front view of the US shop brief, drawn from the CAD solids"""
    def __init__(s, width): super().__init__(); s.width = width; s.k = width/544.; s.height = 292*s.k
    def wrap(s, *a): return s.width, s.height
    def draw(s):
        import shop_brief as us
        c = s.canv; c.saveState(); c.scale(s.k, s.k); c.translate(-us.MX, 34); us.drawings(c, 0.); c.restoreState()


def split_row(l):
    c = l.strip(); assert c[0] == c[-1] == '|', l; return [q.strip() for q in c[1:-1].split('|')]


def blocks(text):
    """Markdown to a list of (kind, ...)"""
    out = []; L = text.split('\n'); i = 0
    while i < len(L):
        l = L[i]
        if not l.strip(): i += 1; continue
        m = re.match(r'(#{1,4}) (.*)', l)
        if m: out.append((f'h{len(m.group(1))}', m.group(2).strip())); i += 1
        elif re.fullmatch(r'-{3,}\s*', l): out.append(('rule',)); i += 1
        elif l.startswith('|'):
            R = []
            while i < len(L) and L[i].startswith('|'):
                if not re.fullmatch(r'\|(\s*:?-{3,}:?\s*\|)+', L[i].strip()): R.append(split_row(L[i]))
                i += 1
            out.append(('table', R))
        elif l.startswith('>'):
            q = []
            while i < len(L) and L[i].startswith('>'): q.append(L[i].lstrip('> ')); i += 1
            out.append(('quote', q))
        elif re.match(r'\s*(-|\d+\.) ', l):
            while i < len(L) and (re.match(r'\s*(-|\d+\.) ', L[i])):
                m = re.match(r'(\s*)(-|\d+\.) (.*)', L[i]); out.append(('li', len(m.group(1)) >= 2, m.group(2), m.group(3))); i += 1
        else:
            q = [l]; i += 1
            while i < len(L) and L[i].strip() and not re.match(r'(#|\||>|\s*- |\s*\d+\. |-{3,}$)', L[i]): q.append(L[i]); i += 1
            out.append(('p', ' '.join(q)))
    return out


class Numbered(canvas.Canvas):
    """writes 'Page 2 of 9' when the number of pages is known"""
    def __init__(s, *a, title='', **k): super().__init__(*a, **k); s.pages = []; s.t = title
    def showPage(s): s.pages.append(dict(s.__dict__)); s._startPage()
    def save(s):
        n = len(s.pages)
        for i, d in enumerate(s.pages, 1):
            s.__dict__.update(d); w, h = s._pagesize; s.setFillColor(RED); s.rect(0, h-7, w, 7, stroke=0, fill=1); s.setFillColor(GREY); s.setFont('L', 8.5); s.drawString(MARGIN, 24, s.t); s.setFont('LB', 8.5); s.drawRightString(w-MARGIN, 24, f'Page {i} of {n}'); super().showPage()
        super().save()


def make(md, land=False, title=None, view=False):
    """one Markdown file to one PDF"""
    src = f'{ROOT}/{md}'; key = os.path.basename(md)[:-3]; B = blocks(open(src, encoding='utf-8').read())
    size = landscape(A4) if land else A4; W = size[0]-2*MARGIN; name = title or next(b[1] for b in B if b[0] == 'h1'); out = src[:-3]+'.pdf'; F = []; pics = dict(PICTURES.get(key, {})); used = []
    class Doc(BaseDocTemplate):
        def afterFlowable(s, f):
            if isinstance(f, Paragraph) and f.style.name in ('h1', 'h2'): q = f'b{s.page}_{id(f)}'; s.canv.bookmarkPage(q); s.canv.addOutlineEntry(f.getPlainText(), q, 0 if f.style.name == 'h1' else 1, closed=False)
    D = Doc(out, pagesize=size, leftMargin=MARGIN, rightMargin=MARGIN, topMargin=TOP, bottomMargin=BOTTOM, title=name, author='', subject='9.5° Chair, one private copy, ash')
    D.addPageTemplates([PageTemplate(id='a', frames=[Frame(MARGIN, BOTTOM, W, size[1]-TOP-BOTTOM, 0, 0, 0, 0)])]); H = size[1]-TOP-BOTTOM
    fl = {j: Table_(b[1], W).flow() for j, b in enumerate(B) if b[0] == 'table'}; tall = {j for j, t in fl.items() if t.wrap(W, 9999)[1] >= .5*H}      # a tall table may start on any page and run on; a small one stays in one piece
    loose = lambda st: ParagraphStyle(st.name, parent=st, keepWithNext=0)
    for j, b in enumerate(B):
        nx = B[j+1][0] if j+1 < len(B) else ''; free = j+1 in tall
        if b[0] == 'h1': F.append(Paragraph(rich(b[1]), H1))
        elif b[0] == 'h2':
            F += [CondPageBreak(165 if {j+1, j+2} & tall else 95), Paragraph(rich(b[1]), loose(H2) if free else H2)]
            for p in [p for p in pics if b[1].startswith(p)]:
                f, cap, mm = pics.pop(p); path = f'{PIC}/{f}.jpg'
                if not os.path.exists(path): print('   picture missing:', path); continue
                from PIL import Image as I
                w, h = I.open(path).size; F[-2] = CondPageBreak(mm*MM*h/w+75); F.append(KeepTogether([Image(path, mm*MM, mm*MM*h/w, hAlign='LEFT'), Spacer(1, 3), Paragraph(rich(cap), CAP)])); used.append(f)
        elif b[0] in ('h3', 'h4'): F += [CondPageBreak(150 if free else 80), Paragraph(rich(b[1]), loose(H3) if free else H3)]
        elif b[0] == 'p': F.append(Paragraph(rich(b[1]), LEAD if nx in ('table', 'li') and len(b[1]) < 260 and not free else P))
        elif b[0] == 'li':
            st = LI2 if b[1] else (NUM if b[2] != '-' else LI1); st = ParagraphStyle(st.name, parent=st, keepWithNext=1) if nx == 'table' and not free else st; F.append(Paragraph(rich(b[3]), st, bulletText=b[2].rstrip('.') if b[2] != '-' else '•'))
            if nx not in ('li', 'table'): F.append(Spacer(1, 4))
        elif b[0] == 'quote':
            q = Table([[Paragraph('<br/>'.join(rich(x) for x in b[1]), QUOTE)]], colWidths=[W], hAlign='LEFT', spaceBefore=2, spaceAfter=9); q.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), ROSE), ('LINEBEFORE', (0, 0), (0, -1), 3, RED), ('LEFTPADDING', (0, 0), (-1, -1), 11), ('RIGHTPADDING', (0, 0), (-1, -1), 9), ('TOPPADDING', (0, 0), (-1, -1), 7), ('BOTTOMPADDING', (0, 0), (-1, -1), 8)])); F.append(q)
        elif b[0] == 'rule':
            if nx and j > .3*len(B): F.append(PageBreak())      # the first line only closes a short introduction
        elif b[0] == 'table':
            F.append(fl[j] if j in tall or getattr(getattr(F[-1], 'style', None), 'keepWithNext', 0) else KeepTogether([fl[j]]))
    if view: i = next(k for k, f in enumerate(F) if isinstance(f, Paragraph) and f.style.name == 'h2'); F[i-1:i-1] = [FrontView(W), Spacer(1, 6)]
    D.build(F, canvasmaker=lambda *a, **k: Numbered(*a, title=name, **k)); assert not pics or not PICTURES.get(key), ('no heading for the picture', list(pics)); return out, used


def check(path):
    """reads the PDF back: text inside the page, no Markdown signs, no missing glyphs"""
    import pdfplumber
    n = 0
    with pdfplumber.open(path) as d:
        for i, pg in enumerate(d.pages, 1):
            for w in pg.extract_words(): assert w['x0'] > MARGIN-2 and w['x1'] < pg.width-MARGIN+3 and w['bottom'] < pg.height-15, (path, i, w['text'], w['x0'], w['x1'])
            t = pg.extract_text() or ''; bad = re.findall(r'\*\*|`|^\s*#{1,4} |\|\s*-{3}|\]\(|\u25a0|\ufffd|\(cid:', t, re.M); assert not bad, (path, i, bad); n += 1
    return n


FILES = [dict(md='docs/manufacturing/parts_brief.md'), dict(md='docs/manufacturing/assembly_guide.md'), dict(md='docs/manufacturing/receiving_check.md', view=True), dict(md='docs/manufacturing/part_specs.md', land=True), dict(md='docs/testing/prototype_protocol.md')]
def main():
    for f in FILES:
        out, used = make(**f); n = check(out); print(f"{os.path.relpath(out, ROOT)}: {n} pages, {os.path.getsize(out)//1024} KB"+(f", pictures: {', '.join(used)}" if used else ''))
if __name__ == '__main__': main()
