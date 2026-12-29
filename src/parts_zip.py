"""Packs everything a wood shop needs for the parts into site/parts_order.zip. Run it after src/build_all_cad.sh."""
import pathlib, re, zipfile
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R/'site/parts_order.zip'
FILES = ['docs/manufacturing/parts_brief.pdf', 'docs/manufacturing/part_specs.pdf', 'drawings/chair_drawings.pdf', 'drawings/marking_template_A3.pdf', 'cad/chair_assembly.step', 'cad/parts/*.step', 'cad/test_pieces/*.step', 'cad/options/*.step', 'drawings/dxf/*.dxf', 'cnc/cnc_tables.xlsx', 'cnc/options/*.csv', 'jigs/jig_drawings.pdf', 'jigs/cut_list.xlsx', 'jigs/dxf/*.dxf']
names = {}
for f in FILES:
    hit = sorted(R.glob(f)); assert hit, f
    for p in hit: names['START_HERE_parts_brief.pdf' if p.name == 'parts_brief.pdf' else str(p.relative_to(R))] = p
brief = (R/'docs/manufacturing/parts_brief.md').read_text()
for n in re.findall(r'`((?:cad|cnc|drawings|jigs)/[^`]+)`', brief): assert any(k == n or k.startswith(n.rstrip('/')+'/') for k in names), ('named in the brief, not in the ZIP', n)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for k in sorted(names):      # fixed time stamps, so that the same files give the same ZIP
        i = zipfile.ZipInfo('leaning_chair_parts/'+k, (2026, 1, 1, 0, 0, 0)); i.compress_type = zipfile.ZIP_DEFLATED; z.writestr(i, names[k].read_bytes())
(R/'site/parts_brief.pdf').write_bytes((R/'docs/manufacturing/parts_brief.pdf').read_bytes())
print(OUT.relative_to(R), len(names), 'files', f'{OUT.stat().st_size/1e6:.1f} MB')
