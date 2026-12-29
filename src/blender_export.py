"""Writes the 3D files for viewers and for placing the chair in a room.
  python src/blender_export.py red      export/chair_9p5_red.glb and .usdz: RAL 3020 sprayed with open pores, the colour that is ordered
  python src/blender_export.py black    export/chair_9p5.glb and .usdz: black stain, the original look
Without a word: both. Add a folder name to write somewhere else. Assembled chair, one named node per part (P01..P12, H01_D1..D6), metres, Y up,
real mortises and tenons, small grain texture; the red chair has its pores as relief too (normal map)
and the arched figure of the seat on top. Glue faces stay bare ash.
Both files are imported again and compared with the B-rep: node names, bounds, volume, and the texture colour (export/*_check.json)."""
import os, sys, json, math, tempfile
os.environ.setdefault('OMP_NUM_THREADS', '2'); os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR', '1')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, cv2, bpy, bmesh
import blender_build as bb, blender_render as br, blender_seat as bs, chair_params as cp, chair_cad as cc
MM = .001; TW, TH = .512, .128   # size of the texture patch in metres (grain along the width)
def red_plain(): return bb.paint(bb.red(), 'Red without studio gain', light=1.)      # the plain RAL colour, not brightened for our studio light
def normal_map(h, w, d, f, relief=.055):
    """relief height picture (relief in mm for height 1, as in the paint shader; w x d mm) -> tangent space normal map: this keeps the pores open to touch and light"""
    gy, gx = np.gradient(h.astype(float)); n = np.dstack([-gx*relief/(w/h.shape[1]), gy*relief/(d/h.shape[0]), np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(f, np.clip((n[..., ::-1]*.5+.5)*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92]); return f
def bake(tmp, finish='black'):
    """render a flat patch of the procedural wood (base colour only) for the three materials; for the painted chair also the pore relief and the whole seat top"""
    out = {}
    if finish == 'red':
        P = np.array(bs.seat_square()); w, d = np.ptp(P, 0)[:2]*1000; f = f'{tmp}/ash_red_seat_top.jpg'; out['top'] = f; out['top_n'] = normal_map(bs.bake_top(red_plain, grey='height')[..., 0], w, d, f'{tmp}/pores_seat_top.jpg')
        cv2.imwrite(f, np.clip(br.to_srgb(bs.bake_top(red_plain))[..., ::-1]*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    for key, mat in ((finish, bb.FINISHES[finish]), ('natural', 'Ash, unfinished'), ('beech', 'Beech, loose tenon')):
        for pas in ('colour', 'height')[:2 if key == 'red' else 1]:
            sc = br.load(); bb.render_settings(sc, 1024, 256, 8 if pas == 'colour' else 24, 2); sc.cycles.use_denoising = False; sc.render.film_transparent = False
            for o in bpy.data.objects: o.hide_render = True
            m = red_plain() if key == 'red' else bpy.data.materials[mat]; t = m.node_tree; b = t.nodes['Finish']; e = t.nodes.new('ShaderNodeEmission'); g = bb.G(t)
            g.link(b.inputs['Base Color'].links[0].from_socket if pas == 'colour' else g.m('ADD', 1., [n for n in t.nodes if n.type == 'GROUP'][0].outputs['Height']), e.inputs[0]); t.links.new(e.outputs[0], [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0])
            me = bpy.data.meshes.new('patch'); me.from_pydata([(x*TW*.52, y*TH*.52, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('patch', me); me.materials.append(m); sc.collection.objects.link(o); bb.add_wood(o, 3); c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = TW; co = bpy.data.objects.new('c', c); co.location = (0, 0, 1); sc.collection.objects.link(co); sc.camera = co
            px = br.render(sc, tmp)[..., :3]
            if key == 'red': px = np.hstack([px, px[:, ::-1]])      # patch plus its mirror image: no cross-grain line where the picture repeats on the long parts
            if pas == 'colour': f = f'{tmp}/ash_{key}.png'; br.save(br.to_srgb(px), f); out[key] = f
            else: out[key+'_n'] = normal_map(px[..., 0], 2*TW*1000, TH*1000, f'{tmp}/pores_{key}.jpg')
    return out
def materials(tex):
    M = {}
    for k, n, r in (('black', bb.FINISHES['black'], .5), ('red', bb.RED, .5), ('top', bb.RED+', seat top', .5), ('natural', 'Ash, unfinished', .7), ('beech', 'Beech, loose tenon', .7)):
        if k not in tex: continue
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = r; b.inputs['Specular IOR Level'].default_value = .35 if k in ('black', 'red', 'top') else .5; i = m.node_tree.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(tex[k]); i.image.name = f'ash_{k}'; i.image.pack(); m.node_tree.links.new(i.outputs[0], b.inputs['Base Color']); M[k] = m
        if k+'_n' in tex: q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = bpy.data.images.load(tex[k+'_n']); q.image.name = f'pores_{k}'; q.image.colorspace_settings.name = 'Non-Color'; q.image.pack(); nm = m.node_tree.nodes.new('ShaderNodeNormalMap'); m.node_tree.links.new(q.outputs[0], nm.inputs['Color']); m.node_tree.links.new(nm.outputs[0], b.inputs['Normal'])
    return M
def seat_top(me):
    """top and underside of the seat get the picture of the whole seat top (material slot 2, texture square of blender_seat.py)"""
    P = np.array(bs.seat_square()); lo, hi = P.min(0), P.max(0); u = me.uv_layers['UVMap']
    for p in me.polygons:
        if p.material_index == 0 and abs(p.normal.z) > .7:
            p.material_index = 2
            for l in p.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; u.data[l].uv = ((c.x-lo[0])/(hi[0]-lo[0]), (c.y-lo[1])/(hi[1]-lo[1]))
def uv(me, seed, double=False):
    """box mapping in local axes, grain (local X) along U; double = the finish picture (slot 0) is two patches long"""
    u = me.uv_layers.new(name='UVMap'); d = np.random.default_rng(seed).uniform(0, 1, 2)
    for p in me.polygons:
        n = p.normal; k = max(range(3), key=lambda i: abs(n[i]))
        for l in p.loop_indices:
            c = me.vertices[me.loops[l].vertex_index].co; q = {0: (c.y*.25, c.z), 1: (c.x, c.z), 2: (c.x, c.y)}[k]; u.data[l].uv = (q[0]/TW/(2 if double and p.material_index == 0 else 1)+d[0], q[1]/TH+d[1])
def bounds(objs): P = np.vstack([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in objs])*1000; return np.r_[P.min(0), P.max(0)]
def check(kind, path, ref):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path) if kind == 'glb' else bpy.ops.wm.usd_import(filepath=path); bpy.context.view_layer.update(); res = {}
    tx = {}
    for i in bpy.data.images:
        if i.size[0] and i.source == 'FILE': a = np.empty(i.size[0]*i.size[1]*i.channels, np.float32); i.pixels.foreach_get(a); a = a.reshape(-1, i.channels)[:, :3]; lin = np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4).mean(0); tx[i.name] = dict(size=list(i.size), mean_colour='#'+''.join('%02X' % round(255*float(q)) for q in br.to_srgb(lin)))
    for pid, (b, vol) in ref.items():
        L = [o for o in bpy.data.objects if o.type == 'MESH' and (o.name == pid or (o.parent and o.parent.name == pid))]
        if not L: res[pid] = 'MISSING'; continue
        bm = bmesh.new()
        for o in L: q = o.data.copy(); q.transform(o.matrix_world); bm.from_mesh(q)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-6); v = abs(bm.calc_volume())*1e9; bm.free(); res[pid] = dict(bound_error_mm=round(float(np.abs(bounds(L)-b).max()), 4), volume_error_pct=round(100*(v/vol-1), 3), matrix_scale=[round(x, 5) for x in L[0].matrix_world.to_scale()])
    ok = all(isinstance(v, dict) and v['bound_error_mm'] < .1 and abs(v['volume_error_pct']) < .5 for v in res.values()); return dict(file='export/'+os.path.basename(path), bytes=os.path.getsize(path), materials={k.name: len(k.node_tree.links) > 0 for k in bpy.data.materials if k.users}, textures=tx, nodes=len(res), max_bound_error_mm=max(v['bound_error_mm'] for v in res.values() if isinstance(v, dict)), max_volume_error_pct=max(abs(v['volume_error_pct']) for v in res.values() if isinstance(v, dict)), ok=ok, parts=res)
if __name__ == '__main__':
    if len(sys.argv) == 1: import subprocess; [subprocess.run([sys.executable, os.path.abspath(__file__), f], check=True) for f in ('black', 'red')]; sys.exit()
    fin = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else f'{ROOT}/export'; base = f"{out}/chair_9p5{dict(black='', red='_red')[fin]}"; os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp(); tex = bake(tmp, fin); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.unit_settings.system = 'METRIC'; M = materials(tex); ref = {}; names = {k: v['name'] for k, v in cp.members().items()}; names['P12'] = 'Seat'
    for i, (pid, w) in enumerate(cc.build().items()):
        s = cc.in_cad(w); L = bb.local_frame(pid); me = bb.solid_to_mesh(s, pid, L, .04, .35); o = bpy.data.objects.new(pid, me); o.matrix_world = L; sc.collection.objects.link(o); bpy.context.view_layer.update(); dom = pid.startswith('H01'); me.materials.append(M['beech' if dom else fin]); o['part'] = 'Loose tenon, beech 8 x 22 x 40' if dom else names[pid]; o['theta_deg'] = cp.THETA
        if not dom: me.materials.append(M['natural']); bb.joint_faces(o, pid)
        uv(me, i, fin == 'red' and not dom)
        if pid == 'P12' and 'top' in M: me.materials.append(M['top']); seat_top(me)
        b = s.BoundingBox(); ref[pid] = (np.array([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax]), s.Volume())
    print('triangles', sum(len(o.data.polygons) for o in sc.objects)); g, u = base+'.glb', base+'.usdz'
    bpy.ops.export_scene.gltf(filepath=g, export_format='GLB', export_yup=True, export_apply=False, export_extras=True, export_image_format='JPEG', export_jpeg_quality=88, export_tangents=False, export_animations=False)
    bpy.ops.wm.usd_export(filepath=u, export_materials=True, generate_preview_surface=True, export_textures_mode='NEW', convert_orientation=True, export_global_forward_selection='NEGATIVE_Z', export_global_up_selection='Y', export_normals=True, export_uvmaps=True, export_custom_properties=True, export_animation=False)
    R = dict(glb=check('glb', g, ref), usdz=check('usdz', u, ref)); import trimesh; t = trimesh.load(g); b = t.bounds*1000; r = np.array([v[0] for v in ref.values()]); lo, hi = r[:, :3].min(0), r[:, 3:].max(0)
    R['glb']['independent_check_trimesh_mm'] = dict(x=[round(q, 3) for q in b[:, 0]], y_up=[round(q, 3) for q in b[:, 1]], z_front=[round(q, 3) for q in b[:, 2]], expected=dict(x=[round(lo[0], 3), round(hi[0], 3)], y_up=[round(lo[2], 3), round(hi[2], 3)], z_front=[round(-hi[1], 3), round(-lo[1], 3)]), nodes=sorted(t.graph.nodes_geometry))
    if fin == 'red': R['colour'] = dict(code=cp.FINISH['code'], hex=bb.red(), source='research/colours.json')
    json.dump(R, open(base+'_check.json', 'w'), indent=1)
    for k in ('glb', 'usdz'): print(k, {q: R[k][q] for q in ('bytes', 'nodes', 'max_bound_error_mm', 'max_volume_error_pct', 'ok')})
    print(R['glb']['independent_check_trimesh_mm'])
