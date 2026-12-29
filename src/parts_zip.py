"""Packs CNC/woodshop order ZIPs and copies standalone PDFs into site/ for direct download. Run after src/build_all_cad.sh."""
import pathlib, re, zipfile
R = pathlib.Path(__file__).resolve().parents[1]


def pack(out_path, prefix, files, check_brief=None):
    names = {}
    for f in files:
        hit = sorted(R.glob(f))
        assert hit, f
        for p in hit:
            if p.name == 'parts_brief.pdf' and prefix.startswith('leaning_chair_parts'):
                k = 'START_HERE_parts_brief.pdf'
            elif p.name == 'shop_brief.pdf' and prefix.startswith('leaning_chair_turnkey'):
                k = 'START_HERE_shop_brief.pdf'
            else:
                k = str(p.relative_to(R))
            names[k] = p
    if check_brief:
        brief = (R/check_brief).read_text()
        for n in re.findall(r'`((?:cad|cnc|drawings|jigs)/[^`]+)`', brief):
            assert any(k == n or k.startswith(n.rstrip('/')+'/') for k in names), ('named in brief, not in ZIP', n)
    with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for k in sorted(names):
            i = zipfile.ZipInfo(f'{prefix}/{k}', (2026, 1, 1, 0, 0, 0))
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, names[k].read_bytes())
    print(out_path.relative_to(R), len(names), 'files', f'{out_path.stat().st_size/1e6:.1f} MB')


PARTS_FILES = [
    'docs/manufacturing/parts_brief.pdf', 'docs/manufacturing/part_specs.pdf',
    'drawings/chair_drawings.pdf', 'drawings/marking_template_A3.pdf',
    'cad/chair_assembly.step', 'cad/parts/*.step', 'cad/test_pieces/*.step', 'cad/options/*.step',
    'drawings/dxf/*.dxf', 'cnc/cnc_tables.xlsx', 'cnc/options/*.csv',
    'jigs/jig_drawings.pdf', 'jigs/cut_list.xlsx', 'jigs/dxf/*.dxf',
]
TURNKEY_FILES = [
    'docs/manufacturing/shop_brief.pdf', 'docs/manufacturing/assembly_guide.pdf',
    'docs/testing/prototype_protocol.pdf', 'docs/manufacturing/receiving_check.pdf',
    'docs/manufacturing/part_specs.pdf', 'drawings/chair_drawings.pdf', 'drawings/marking_template_A3.pdf',
    'cad/chair_assembly.step', 'cad/parts/*.step', 'cad/test_pieces/*.step', 'cad/options/*.step',
    'drawings/dxf/*.dxf', 'cnc/cnc_tables.xlsx', 'cnc/options/*.csv',
    'jigs/jig_drawings.pdf', 'jigs/cut_list.xlsx', 'jigs/dxf/*.dxf',
]
HOSTED_PDFS = [
    'docs/manufacturing/parts_brief.pdf',
    'docs/manufacturing/shop_brief.pdf',
    'docs/manufacturing/assembly_guide.pdf',
    'docs/testing/prototype_protocol.pdf',
    'docs/manufacturing/receiving_check.pdf',
    'jigs/jig_drawings.pdf',
    'drawings/chair_drawings.pdf',
]

(R/'site').mkdir(parents=True, exist_ok=True)
pack(R/'site/parts_order.zip', 'leaning_chair_parts', PARTS_FILES, check_brief='docs/manufacturing/parts_brief.md')
pack(R/'site/turnkey_order.zip', 'leaning_chair_turnkey', TURNKEY_FILES)
for rel in HOSTED_PDFS:
    src = R/rel
    assert src.exists(), rel
    dst = R/'site'/src.name
    dst.write_bytes(src.read_bytes())
    print('site/' + src.name, f'{dst.stat().st_size/1e3:.0f} KB')
