"""Pictures for the promo page (promo/). Colour sets with hard sunlight, Cycles on the CPU.
usage: python src/promo_render.py name ... [--scale .3] [--samples 64] [--threads 4]   -> promo/pictures/<name>.png"""
import os, sys, math, json, time, argparse
os.environ.setdefault('OMP_NUM_THREADS', '2'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import blender_build as bb, blender_render as br, chair_params as cp
OUT = f'{br.ROOT}/promo/pictures'; MM = .001
RAL = {c['code']: c['hex'] for c in json.load(open(f'{br.ROOT}/research/colours.json'))['colours']}
RED, YEL, BLU, GRN, PNK, CRM, ORG = (RAL['RAL '+n] for n in ('3020', '1003', '5002', '6029', '3015', '9001', '2004'))
CHAIR = br.P_ALL

def flat(name, hexv, rough=.85, bump=.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = bb.srgb(hexv); b.inputs['Roughness'].default_value = rough
    if bump:   # a little life in the plaster
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 8; q = t.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = bump; q.inputs['Distance'].default_value = .01; t.links.new(n.outputs[0], q.inputs['Height']); t.links.new(q.outputs[0], b.inputs['Normal'])
    return m
def mesh(name, V, F, mat, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], F); me.update(); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [smooth]*len(F)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def cyclo(mat, back=1.7, r=.35, w=14, front=-8, top=7):
    """floor that bends up into the wall"""
    P = [(front, 0)]+[(back-r+r*math.sin(a), r-r*math.cos(a)) for a in [i/24*math.pi/2 for i in range(25)]]+[(back, top)]
    V = [(x, y, z) for y, z in P for x in (-w, w)]; F = [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(P)-1)]; return mesh('Set', V, F, mat, True)
def box(name, lo, hi, mat): V = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]; return mesh(name, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
def sun(az, el, e=4.2, soft=.6, col=(1, .95, .88)):
    """az: where the light comes from, degrees from the front (viewer), + = right"""
    L = bpy.data.lights.new('Sun', 'SUN'); L.energy = e; L.angle = math.radians(soft); L.color = col; o = bpy.data.objects.new('Sun', L); bpy.context.scene.collection.objects.link(o); a, b = math.radians(az), math.radians(el)
    d = Vector((math.sin(a)*math.cos(b), -math.cos(a)*math.cos(b), math.sin(b))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return d
def window(d, at, w, h, nx, ny, bar=.05, dist=4.5):
    """frame with panes between the sun and the point `at`: only light through the panes reaches the set"""
    m = flat('Black', '#000000', 1); X = Vector((0, 0, 1)).cross(d).normalized(); Y = d.cross(X); c = Vector(at)+d*dist; B = 7; R = []
    R += [(-B, -B, -w/2, B), (w/2, -B, B, B), (-w/2, -B, w/2, -h/2), (-w/2, h/2, w/2, B)]; R += [(-w/2+w*i/nx-bar/2, -h/2, -w/2+w*i/nx+bar/2, h/2) for i in range(1, nx)]+[(-w/2, -h/2+h*i/ny-bar/2, w/2, -h/2+h*i/ny+bar/2) for i in range(1, ny)]
    for a, b, e, f in R: o = mesh('Gobo', [c+X*x+Y*y for x, y in ((a, b), (e, b), (e, f), (a, f))], [(0, 1, 2, 3)], m); o.visible_camera = o.visible_diffuse = o.visible_glossy = False
def world(hexv, s):
    w = bpy.data.worlds.new('Promo'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = bb.srgb(hexv); b.inputs[1].default_value = s
def cam(pos, look, lens, w, h, sx=0., sy=0.):
    sc = bpy.context.scene; c = bpy.data.objects['Hero']; c.location = pos; c.rotation_euler = (Vector(look)-Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); c.data.type = 'PERSP'; c.data.lens = lens; c.data.sensor_width = 36; c.data.sensor_fit = 'HORIZONTAL'; c.data.shift_x, c.data.shift_y = sx, sy; c.data.dof.use_dof = False; sc.camera = c; sc.render.resolution_x, sc.render.resolution_y = w, h
def start(scale, samples, threads):
    sc = br.load(); bb.render_settings(sc, 100, 100, samples, threads); sc.render.resolution_percentage = round(scale*100); sc.render.film_transparent = False; sc.cycles.use_denoising = True; sc.cycles.adaptive_threshold = .02; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4
    sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
    for o in bpy.data.objects:
        if o.type == 'LIGHT' or o.name == 'Ground': o.hide_render = True
        if o.name.startswith('H01'): o.hide_render = True
    bb.set_finish('natural'); bpy.context.view_layer.update(); z = min((bpy.data.objects[k].matrix_world @ v.co).z for k in CHAIR for v in bpy.data.objects[k].data.vertices)
    for k in CHAIR: o = bpy.data.objects[k]; o.hide_render = False; o.matrix_world = Matrix.Translation((0, 0, -z)) @ o.matrix_world
    bpy.context.view_layer.update(); return sc
PAINT = {}
def chair(color=None, x=0, y=0, turn=0, first=False):
    """a copy of the chair; first=True uses the original objects"""
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); m = None
    if color: m = PAINT.get(color) or bb.paint(color); PAINT[color] = m
    for k in CHAIR:
        s = bpy.data.objects[k]; o = s if first else s.copy()
        if not first: bpy.context.scene.collection.objects.link(o)
        o.matrix_world = M @ BASE[k]; o.hide_render = False
        if m: o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m
        elif not first: pass
def hide():
    for k in CHAIR: bpy.data.objects[k].hide_render = True

SET = {'red': (RED, '#A9D3E6'), 'yellow': (YEL, '#2A4FB5'), 'blue': (BLU, '#EDB92B'), 'green': (GRN, '#EBB0AC'), 'pink': (PNK, '#1E7A4B'), 'cream': (CRM, '#BF2A20'), 'ash': (None, '#24468F')}      # chair, wall: always a clear contrast
def hero(portrait=False):
    cyclo(flat('Wall', '#EDAFA5', .9, .15), back=1.35, r=.12); d = sun(-52, 33, 3.3); window(d, (.22, .55, .62), 2.0, 1.75, 2, 3, .045); world('#FFF4F0', .95); chair(RED, .0, 0, 0, True)
    cam((-1.1, -4.6, 1.0), (.06, 0, .46), 118, 1200, 2000, sy=.3) if portrait else cam((-1.25, -4.7, 1.0), (0, 0, .43), 84, 2400, 1400, sx=-.2, sy=.0)
def row():
    cyclo(flat('Wall', '#A9D3E6', .9, .1), back=1.6, w=20); sun(-64, 30, 4.0); world('#EAF1F6', .75); hide()
    C = [RED, ORG, YEL, GRN, BLU, PNK, CRM, None]
    for i in range(-1, 9): chair(C[(i+8) % 8], (i-3.5)*.47, 0, 0)
    cam((0, -9.5, .62), (0, 0, .41), 100, 2400, 860)
def row_tall():
    """the same row for an upright video, the camera pans along it"""
    row(); cam((0, -9.5, .62), (0, 0, .41), 100, 2700, 1920, sy=.12)
def tone(k):
    c, w = SET[k]; cyclo(flat('Wall', w, .9, .12), back=1.4); L = k in ('blue', 'green', 'red'); sun(-50, 38, 3.4 if L else 3.6); world('#FFFFFF', .5); chair(c, 0, 0, 0, True); cam((-1.55, -3.9, 1.35), (.03, 0, .39), 128, 1400, 1400)
def parts():
    t = flat('Table', '#1F3E8C', .85, .05); mesh('Table', [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [(0, 1, 2, 3)], t); br.lay_out(bpy.context.scene)
    for k in br.D_ALL: bpy.data.objects[k].hide_render = False
    sun(-60, 34, 4.4); world('#F2F2F2', .7); cam((.205, .07, 3.6), (.205, .0701, 0), 92, 2400, 1150); bpy.data.objects['Hero'].rotation_euler = (0, 0, 0)
def joint():
    for k in CHAIR: bpy.data.objects[k].hide_render = k not in ('P03', 'P05', 'P08')
    for k, v in (('P05', (58, 0, 0)), ('P08', (0, 0, -58))): o = bpy.data.objects[k]; o.matrix_world = Matrix.Translation(br.E_*(v[0]*MM)+br.Z_*(v[2]*MM)) @ o.matrix_world
    cyclo(flat('Wall', '#E6DECB', .9), back=30, front=-30, w=30); sun(214, 40, 3.2); world('#FFFFFF', .55); p = br.frame_pt((26, 424, 158), br.FR); p.z += SHIFT; cam(p+Vector((-.30, .62, .52)), p, 112, 1600, 1200)
def front():
    """straight on, in front of a wall of upright tiles: the plumb lines show the lean"""
    g = flat('Grout', '#1F5A3C', .9); t = flat('Tile', '#2F8258', .22); mesh('Floor', [(-9, -9, 0), (9, -9, 0), (9, 1, 0), (-9, 1, 0)], [(0, 1, 2, 3)], flat('Floor', '#D8D2C2', .6, .05)); box('Wall', (-6, .95, 0), (6, 1.2, 4), g)
    w, h = .1, .4; [box('Tile', (i*w+.003, .94, j*h+.003), ((i+1)*w-.003, .952, (j+1)*h-.003), t) for i in range(-30, 30) for j in range(5)]
    sun(-48, 36, 4.6); world('#DCE8F0', .7); chair('#E3DAC3', 0, 0, 0, True); cam((0, -6.2, .62), (0, 0, .45), 168, 1600, 1500)
SHOTS = dict(hero=hero, hero_tall=lambda: hero(True), row=row, row_tall=row_tall, parts=parts, joint=joint, front=front, **{'tone_'+k: (lambda k=k: tone(k)) for k in SET})
if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='*'); p.add_argument('--scale', type=float, default=1); p.add_argument('--samples', type=int, default=64); p.add_argument('--threads', type=int, default=4); p.add_argument('--out', default=OUT); a = p.parse_args(); os.makedirs(a.out, exist_ok=True)
    for n in a.names or SHOTS:
        t = time.time(); PAINT.clear(); z0 = br.load() and min((bpy.data.objects[k].matrix_world @ v.co).z for k in CHAIR for v in bpy.data.objects[k].data.vertices); SHIFT = -z0; sc = start(a.scale, a.samples, a.threads); BASE = {k: bpy.data.objects[k].matrix_world.copy() for k in CHAIR}
        SHOTS[n](); bpy.context.view_layer.update(); sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.filepath = f'{a.out}/{n}.png'; bpy.ops.render.render(write_still=True); print(n, round(time.time()-t, 1), 's', flush=True)
