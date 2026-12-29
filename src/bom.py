"""Bill of materials for one chair (csv, xlsx). Sizes come from chair_params.py, masses from the CAD volumes."""
import os, sys, json, csv, shutil, subprocess, tempfile, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chair_params as cp, chair_cad as cc, export_cad as ex, cnc_tables as ct
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as gl
ROOT = ex.ROOT; OUT = f'{ROOT}/bom'; RHO = 690.; RHO_B = 720.   # ash: research/03_material_ash.md; beech: general handbook value
SHEET = {**{f'P{i:02d}': i+3 for i in range(1, 11)}, 'P11': 13, 'P12': 14, 'H01': 14,
         **{k: 18 for k in ex.LT}}
GLUE = 230.   # g/m2 of structural toughened epoxy (wet-out + thickened 0.20 mm bondline, ~1.12 g/cm3)
def glue_g(): return ct.glue_area()*2*GLUE      # post mortises, rail mortises, loose tenon cheeks and shoulders coated

# ---- finish and seat depth: shared by the drawings, the documents and the shop brief ----
RED = f"{cp.FINISH['code']} {cp.FINISH['name']}"
FINISH_LINE = f"{RED}, {cp.FINISH['how']}"; BLACK_LINE = 'black stain and clear matt lacquer, the look of the original'
WOODS = (('European ash', 'Europäische Esche'), ('American white ash', 'Amerikanische Weißesche')); MCS = (6, 7, 8, 9, 10)
WOOD_LINE = 'ash, kiln-dried: American white ash (Fraxinus americana), usually 6 to 8 % wood moisture, or European ash (Fraxinus excelsior), 8 to 9 %'
PAINT_GAP = (0.1, 0.2)      # mm that paint on the seat edge and on the rail together takes from EACH gap (at most three thin colour coats)
FILM_MAX = PAINT_GAP[1]/2   # max film on one hidden gap face
GAP_COATS = 'at most three thin colour coats and no clear coat'
GAP_TOL = 0.4               # mm; gap is table value +/-0.4, front and rear equal within 0.4
CUT_LESS = 2*PAINT_GAP[1]   # bare seat is cut 0.4 mm shallower than painted depth


def seat_row(mc, wood):
    "gap per side after painting, painted seat depth, depth to cut the bare wood to (sized for MC_MAX = 14 % / ~75 % RH)"
    q = cp.seat_gap_at(mc, species=wood); return round(q, 1), round(cp.SPAN-2*q, 1), round(cp.SPAN-2*q-CUT_LESS, 1)


def seat_forms():
    """the two versions of P12, both with the painted depth at the default moisture."""
    out = {}; D = cp.SPAN-2*cp.SEAT_GAP
    for k, form in (('W', 'wedge'), ('E', 'even')):
        d = cp.derived(seat=form); a = math.radians(cp.THETA if form == 'wedge' else d['seat_top_vs_rail_deg']); s = ex.solid(cc.build(seat=form)['P12']); v = s.Volume()/1000
        tl = (d['seat_left'][1]-d['seat_left'][0])*math.cos(a); L = cp.SPAN/math.cos(a)+tl*math.tan(a) if form == 'even' else ex.local_shape('P12', parts=cc.build()).BoundingBox(1e-5).xlen
        zr = ex.local_shape('P12', parts=cc.build()).BoundingBox(1e-5).zlen if form == 'wedge' else tl
        out[k] = dict(form=form, length=L, depth=D, thin=tl, thick=zr, tilt=math.degrees(a), volume=v, mass=v*RHO/1e6)
    return out


SEAT_NAME = dict(W="W, a wedge, as in the manufacturer's 3D file", E="E, an even board, close to the manufacturer's product photos")
SAMPLES = {'J09': None, 'J01': 'J08', 'J03': 'J07'}


def pieces(joint):
    "names of the test pieces (leg, stub or None, rail), read from the CAD list"
    X = ex.TEST; leg = [k for k, v in X.items() if joint in v['name'] and v['part'] <= 'P04']; rail = [k for k, v in X.items() if joint in v['name'] and v['part'] > 'P04']; st = SAMPLES[joint]; stub = [k for k, v in X.items() if st and st in v['name']]
    assert len(leg) == len(rail) == 1 and (not st or len(stub) == 1), (joint, leg, stub, rail); return leg[0], (stub[0] if st else None), rail[0]


plen = lambda k: ex.TEST[k]['x'][1]-ex.TEST[k]['x'][0]
ROUGH = {'post': (35, 35, 30), 'leg': (35, 35, 30), 'rail': (35, 35, 30)}
gap_dry = lambda wood: cp.GAP_MIN+(cp.MC_MAX-cp.MC_MIN)*cp.MOVE[wood][0]*cp.SPAN/2      # gap in dry winter air, 35 % humidity


def rows():
    P = cc.build(); M = cp.members(); J = cp.joints(); out = []; S = cp.S; D = cp.SPAN-2*cp.SEAT_GAP
    for p in ex.PARTS+ex.LOOSE:
        if p == 'H01':
            s = ex.solid(P['H01_D1']); v = s.Volume()/1000
            fin = f'{cp.DOM_T:g} x {cp.DOM_W:g} x {cp.DOM_L:g}'; ro = 'bought part (trim to 38.5 mm for DF 500)'; gr = 'along the length'; jo = [q['id'] for q in cp.dominos()]; q = 6; rho = RHO_B
            mat = 'beech, loose tenon 8 x 40 (Domino format)'
        elif p in ex.LT:
            lt = ex.LT[p]; j0 = next(j for j in J if j['loose_part'] == p)
            s = ex.solid(P[f"{p}_{j0['id']}a"]); v = s.Volume()/1000
            fin = f"{lt['T']:.2f} x {lt['H']:.2f} x {lt['L']:g} (full-radius long edges R{lt['T']/2:.2f}, 0.8 tip chamfer)"; ro = 'milled ash strip'; gr = 'straight grain along length (X), slope 1:20 or better'; jo = lt['joints']; q = lt['qty']; rho = RHO
            mat = 'kiln-dried ash, straight grain (milled loose twin tenon)'
        elif p <= 'P04':
            s = ex.solid(P[p]); v = s.Volume()/1000
            L = M[p]['box'][1][1]-M[p]['box'][1][0]; fin = f'{S:g} x {S:g} x {L:g} (foot bevel-cut {cp.THETA:g}° flat)'; ro = f'35 x 35 x {L+30:g}'; gr = 'along the length, straight, slope 1:20 or better'; jo = [j['id'] for j in J if j['post'] == p]; q = 1; rho = RHO
            mat = WOOD_LINE
        elif p <= 'P11':
            s = ex.solid(P[p]); v = s.Volume()/1000
            t = sorted((j for j in J if j['rail'] == p), key=lambda j: j['side'])
            fin = f'{S:g} x {S:g} x {cp.SPAN:g} (square ends, blind twin end mortises)'; ro = '35 x 35 x 370'; gr = 'along the length, straight, slope 1:20 or better'; jo = [j['id'] for j in t]; q = 1; rho = RHO
            mat = WOOD_LINE
        elif p == 'P12':
            s = ex.solid(P[p]); v = s.Volume()/1000
            F_ = seat_forms(); fin = f"{F_['W']['length']:.1f} x {D:g} x {F_['W']['thick']:.2f} (thin end {F_['W']['thin']:.2f}). Version W (wedge). Version E (even board): {F_['E']['length']:.1f} x {D:g} x {F_['E']['thick']:.2f}. Customer chooses"; ro = '400 x 355 x 40, glued from 2 or 3 boards'; gr = 'left to right (along the 400); flat sawn, arched figure on top'; jo = [q['id'] for q in cp.dominos()]; q = 1; rho = RHO
            mat = WOOD_LINE
        out.append(dict(part_id=p, name='Seat, version W or E' if p == 'P12' else ex.NAME_EN[p], benennung='Sitzplatte, Fassung W oder E' if p == 'P12' else ex.NAME_DE[p], qty=q, material=mat, finished_mm=fin, rough_mm=ro, grain=gr, joints=' '.join(jo), volume_cm3=round(v, 1), density_kg_m3=rho, mass_kg=round(v*rho/1e6, 3),
                        finish='none' if p.startswith('H') else FINISH_LINE, drawing=f'C95-{SHEET[p]:02d}', step=f'cad/parts/{p}.step'))
    return out


HEAD = PatternFill('solid', fgColor='2F3640'); SUB = PatternFill('solid', fgColor='E6E8EA'); th = Side(style='thin', color='C8CCD0'); BOX = Border(top=th, bottom=th, left=th, right=th); F = lambda **k: Font(name='Arial', size=k.pop('size', 9), **k)
def head(ws, r, names):
    for c, n in enumerate(names, 1): x = ws.cell(r, c, n); x.font = F(bold=True, color='FFFFFF'); x.fill = HEAD; x.border = BOX; x.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
def put(ws, r, vals, fmt=None, bold=False, fill=None):
    for c, v in enumerate(vals, 1):
        x = ws.cell(r, c, v); x.font = F(bold=bold, color='0000FF' if isinstance(v, (int, float)) and fmt == 'in' else '000000'); x.border = BOX; num = isinstance(v, (int, float)) or isinstance(v, str) and v.startswith('='); x.alignment = Alignment(wrap_text=not num, vertical='top', horizontal='right' if num else 'left'); (setattr(x, 'fill', fill) if fill else None)
def page(ws, w):
    for i, v in enumerate(w, 1): ws.column_dimensions[gl(i)].width = v
    ws.page_setup.orientation = 'landscape'; ws.page_setup.paperSize = 8; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
def lines(ws, r, txt, cols):
    for t in txt: ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=cols); x = ws.cell(r, 1, t); x.font = F(); x.alignment = Alignment(wrap_text=True, vertical='top'); ws.row_dimensions[r].height = 13*(1+len(t)//175); r += 1
    return r
def recalc(path):
    so = shutil.which('soffice') or shutil.which('libreoffice')
    if not so: print('  LibreOffice not found: totals appear when the file is opened in Excel'); return False
    with tempfile.TemporaryDirectory() as t: subprocess.run([so, '--headless', f'-env:UserInstallation=file://{t}/prof', '--convert-to', 'xlsx', '--outdir', t, path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120); shutil.copy(f'{t}/{os.path.basename(path)}', path)
    return True


def bom(R):
    with open(f'{OUT}/bom.csv', 'w', newline='', encoding='utf-8-sig') as fh: w = csv.DictWriter(fh, R[0].keys()); w.writeheader(); w.writerows(R)
    wb = Workbook(); ws = wb.active; ws.title = 'BOM one chair'; ws['A1'] = 'Bill of materials, one 9.5° chair (built lean 10.0°, flat-cut feet, loose twin tenons)'; ws['A1'].font = F(size=13, bold=True); ws['A2'] = 'All sizes in mm. Left and right as seen from the front.'; ws['A2'].font = F()
    head(ws, 4, ['Part', 'Name', 'Benennung', 'Qty', 'Material', 'Finished size', 'Rough size (blank)', 'Grain', 'Joints', 'Volume, cm³', 'Density, kg/m³', 'Mass each, kg', 'Mass total, kg', 'Finish', 'Drawing', 'STEP file']); r = 5
    for x in R:
        put(ws, r, [x['part_id'], x['name'], x['benennung'], x['qty'], x['material'], x['finished_mm'], x['rough_mm'], x['grain'], x['joints'], x['volume_cm3'], x['density_kg_m3'], f'=J{r}*K{r}/1000000', f'=D{r}*L{r}', x['finish'], x['drawing'], x['step']]); ws.cell(r, 10).number_format = '0.0'; ws.cell(r, 12).number_format = ws.cell(r, 13).number_format = '0.000'; r += 1
    put(ws, r, ['Total', '', '', f'=SUM(D5:D{r-1})', '', '', '', '', '', f'=SUMPRODUCT(D5:D{r-1},J5:J{r-1})', '', '', f'=SUM(M5:M{r-1})', '', '', ''], bold=True, fill=SUB); ws.cell(r, 10).number_format = '0.0'; ws.cell(r, 13).number_format = '0.00'
    D = cp.SPAN-2*cp.SEAT_GAP
    lines(ws, r+2, [
        'Volumes are measured on the CAD solids with loose twin tenon joinery and flat-cut 10.0° floor-parallel feet. Ash density 690 kg/m³ at 12 % moisture is a mean value; single boards differ by 10 % and more.',
        f'Seat depth {D:g} mm is the PAINTED size (sized for {cp.MC_MAX:g} % MC / ~75 % RH summer humidity), for European ash cut at {cp.SEAT_MC:g} % moisture. Measure moisture on the day of cutting and cut BARE wood to the "Seat depth" sheet.',
        'Seat P12: only one is made, version W (wedge, listed here) or version E (even board, cad/options). Do not cut P12 before the customer has chosen. Version E weighs about '+f"{seat_forms()['E']['mass']*1000:.0f} g, version W about {seat_forms()['W']['mass']*1000:.0f} g. All other parts and joints are identical.",
        f'Finish ordered: {FINISH_LINE}. Before gluing pre-paint ONLY the front and rear edge of the seat (plus 3-5 mm wrap onto the rounded arris) and the inner faces of P05 and P06 ({GAP_COATS}). Leave BOTH seat ends completely BARE before assembly so the centre 70 mm glue joint closes flush.',
        f'P10 and P11 are identical parts. All 14 frame joints use milled ash loose twin tenons (H02 to H07, 28 pcs) bonded with slow-set structural toughened epoxy (e.g. West System G/flex 650 or 105/206 + colloidal silica): about {glue_g():.0f} g net, {2.5*glue_g():.0f} g with mixing waste (one 236 ml / 8 oz kit). No metal parts.',
        f'Not listed here: the test pieces {min(ex.TEST)} to {max(ex.TEST)} plus 30 test loose tenons (6 each of H02, H04, H05, H06, H07) for the nine sample joints (sheets C95-19 and C95-20), the jigs (jigs/cut_list.xlsx), felt pads, and the finish.'], 16)
    ws.freeze_panes = 'C5'; page(ws, [7, 24, 25, 6, 40, 34, 26, 32, 20, 10, 10, 10, 10, 38, 10, 20])
    # blanks
    ws = wb.create_sheet('Blanks to order'); head(ws, 1, ['Blank', 'For', 'Qty', 'Width', 'Thickness', 'Length', 'Total length, m', 'Note']); B = blanks()
    for i, b in enumerate(B, 2): put(ws, i, [b[0], b[1], b[2], b[3], b[4], b[5], f'=C{i}*F{i}/1000' if b[3] == 35 else None, b[6]]); ws.cell(i, 7).number_format = '0.00'
    n = len(B)+2; put(ws, n, ['Total 35 x 35', '', '', '', '', '', f'=SUM(G2:G{n-1})', 'If strips are bought finished at 30 x 30, the same lengths apply'], bold=True, fill=SUB); ws.cell(n, 7).number_format = '0.00'; page(ws, [24, 30, 7, 9, 10, 9, 14, 72])
    # seat depth by wood and moisture
    ws = wb.create_sheet('Seat depth'); head(ws, 1, ['Wood', 'Moisture on the day of cutting, %', 'Gap front and rear after painting, mm', 'Painted seat depth, mm', 'Cut the bare wood to, mm']); i = 2
    for w, _ in WOODS:
        for m in MCS: put(ws, i, [w, m, *seat_row(m, w)]); [setattr(ws.cell(i, c), 'number_format', '0.0') for c in (3, 4, 5)]; i += 1
    lines(ws, i+1, [f'Sized for {cp.MC_MAX:g} % wood moisture (~75 % RH humid summer) with at least {cp.GAP_MIN:g} mm clearance remaining. Paint on seat edge and rail takes about {PAINT_GAP[0]:g} to {PAINT_GAP[1]:g} mm per gap, so bare wood is cut {CUT_LESS:g} mm shallower.', 'Clear lacquer builds a similar film: use the same bare-wood size. Hard-wax oil builds almost no film: cut to the painted size.', 'Slots are measured from the MIDDLE of the seat depth: 0 and ±115 mm at every depth. Outer rail slots are 30.0 x 8.30 mm to clear movement up to 14 % MC.', f'Target gap after finishing: table value ±{GAP_TOL:g} mm, front and rear equal within {GAP_TOL:g} mm. Leave both seat ends completely BARE before assembly.', 'Between two lines take the value in the middle.'], 5)
    page(ws, [24, 22, 26, 22, 24]); [ws.row_dimensions.__getitem__(q).__setattr__('height', 27) for q in range(i+1, i+6)]; ws.row_dimensions[1].height = 40
    p = f'{OUT}/bom.xlsx'; wb.save(p); recalc(p)


def blanks():
    J = [pieces(j) for j in SAMPLES]; legs = [a for a, _, _ in J]; rails = [c for _, _, c in J]; stubs = [b for _, b, _ in J if b]; up = lambda v: 10.*math.ceil(v/10-1e-9)
    small = up(sum(ex.TEST[k]['qty']*(plen(k)+6) for k in stubs)+100)      # single long stick: mill stub mortises safely before crosscutting to 50 mm
    return [('Rear posts', 'P01, P02', 2, 35, 35, cp.H_POST+30, 'leave +30 mm at top on P01 until open mortise is cut, then trim; bevel-cut foot end 10.0°'),
            ('Front legs', 'P03, P04', 2, 35, 35, cp.H_LEG+30, 'leave +30 mm at top until open mortises are cut, then trim; bevel-cut foot end 10.0°'),
            ('Rails and stretchers', 'P05 to P11', 7, 35, 35, 370., 'finished 30 x 30 x 340.0 square bars with twin end mortises'),
            ('Spare post', 'spare', 1, 35, 35, cp.H_POST+30, ''),
            ('Spare rail', 'spare', 1, 35, 35, 370., ''),
            ('Loose frame tenons', 'H02 to H07 (28 chair + 30 test)', 1, 35, 35, 1600., 'straight-grained clear ash; resaw and plane to 5.80 and 4.80 mm strips, full-radius edges, crosscut to 48 and 34 mm'),
            ('Test joints, legs', ', '.join(sorted(legs)), sum(ex.TEST[k]['qty'] for k in legs), 35, 35, up(max(plen(k) for k in legs)+30), 'leave +30 mm at top on TP1 until open mortises are cut, then trim to 200 mm; sheets C95-19, C95-20'),
            ('Test joints, rails', ', '.join(sorted(rails)), sum(ex.TEST[k]['qty'] for k in rails), 35, 35, up(max(plen(k) for k in rails)+20), 'load hangs 300 mm from shoulder'),
            ('Test stubs stick', ', '.join(sorted(stubs)), 1, 35, 35, small, 'mill end mortises on full-length stick BEFORE safely crosscutting off 50 mm stubs (3 x TP3, 3 x TP8)'),
            ('Seat blank', 'P12', 1, 355, 40, 400., '2 or 3 flat-sawn boards, grain along 400, arched figure on top. Thick enough for both seat versions')]


def main():
    os.makedirs(OUT, exist_ok=True); R = rows(); bom(R); mass = sum(r['qty']*r['volume_cm3']*r['density_kg_m3']/1e6 for r in R)
    v = [c.value for c in load_workbook(f'{OUT}/bom.xlsx', data_only=True)['BOM one chair'][5+len(R)]]; print(f'bom: {len(R)} lines, mass {mass:.2f} kg (file: {v[12]})')
    for ws in load_workbook(f'{OUT}/bom.xlsx', data_only=True):
        for row in ws.iter_rows():
            for c in row: assert not (isinstance(c.value, str) and c.value.startswith('#')), (ws.title, c.coordinate, c.value)


if __name__ == '__main__': main()
