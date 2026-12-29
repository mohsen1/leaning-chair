"""Seat pictures that are not camera shots of the whole chair.

  python src/blender_seat.py textures    the seat top as a flat square picture for the 3D viewer of the manual:
                                         renders/web/seat_top_natural.jpg   bare ash with its arched figure, colour only, no light or shadow
                                         renders/web/seat_top_paint.jpg     white with grey pores and faint arches, to be multiplied by a paint colour

Texture square: left edge = left end of the seat (e = 15), right edge = right end (e = 355), top = rear (z = -170), bottom = front (z = 170).
The seat board is 1.5 mm smaller at the front and rear; the wood continues there, so no light edge can show."""
import os, sys, tempfile
os.environ.setdefault('OMP_NUM_THREADS', '2'); os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR', '1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CROP = (1040, 725, 1400, 995); ZOOM = 4      # x0, y0, x1, y1 in the 2000 x 1600 photo; enlargement (Lanczos) of all three crops


def seat_square():
    """corners of the texture square on the seat top in the local axes of P12 (metres): front left, front right, rear right, rear left"""
    import chair_params as cp, blender_build as bb
    A, E, F, Z = bb.cad_basis(); d = cp.derived(); Mi = bb.local_frame('P12').inverted(); f0, f1 = d['seat_left'][1], d['seat_right'][1]; D = cp.SPAN/2
    return [Mi @ (A+(E*e+F*f+Z*z)*.001) for e, f, z in ((cp.S/2, f0, D), (cp.S/2+cp.SPAN, f1, D), (cp.S/2+cp.SPAN, f1, -D), (cp.S/2, f0, -D))]


def bake_top(material, px=1024, samples=32, grey=None):
    """flat picture of the seat top, linear colour, seen exactly from above. material = name in the .blend or a function that makes one.
    grey = (pore, early): instead of the base colour return 1 - pore*Pores - early*(1-Ring); grey = 'height': 1 + relief height of the wood shader"""
    import bpy, blender_build as bb, blender_render as br
    from mathutils import Matrix, Vector
    sc = br.load(); bb.render_settings(sc, px, px, samples, 2); sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.render.film_transparent = False
    seat = bpy.data.objects['P12']; P = seat_square()
    for o in bpy.data.objects: o.hide_render = True
    m = material() if callable(material) else bpy.data.materials[material]; t = m.node_tree; g = bb.G(t); out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; e = t.nodes.new('ShaderNodeEmission')
    if grey == 'height': g.link(g.m('ADD', 1., [n for n in t.nodes if n.type == 'GROUP'][0].outputs['Height']), e.inputs[0])
    elif grey: w = [n for n in t.nodes if n.type == 'GROUP'][0].outputs; g.link(g.m('SUBTRACT', g.m('SUBTRACT', 1., g.m('MULTIPLY', w['Pores'], grey[0])), g.m('MULTIPLY', g.m('SUBTRACT', 1., w['Ring']), grey[1])), e.inputs[0])
    else: t.links.new(t.nodes['Finish'].inputs['Base Color'].links[0].from_socket, e.inputs[0])
    t.links.new(e.outputs[0], out.inputs[0])
    me = bpy.data.meshes.new('Seat top'); mid = sum(P, Vector())/4; me.from_pydata([mid+(q-mid)*1.03 for q in P], [], [(0, 1, 2, 3)])      # a little larger than the picture: clean edge pixels
    me.materials.append(m); o = bpy.data.objects.new('Seat top', me); sc.collection.objects.link(o)
    for k in bb.WOOD_KEYS: o[k] = seat[k]
    Q = np.array(P); lo, hi = Q.min(0), Q.max(0); assert np.ptp(Q[:, 2]) < .01 and Q[1, 0] > Q[0, 0] and Q[2, 1] > Q[1, 1]      # local X = to the right, Y = to the rear, Z = up
    o.matrix_world = Matrix.Diagonal((1/(hi[0]-lo[0]), 1/(hi[1]-lo[1]), 1, 1)) @ Matrix.Translation(Vector(-(lo+hi)/2))                # stretch to a unit square; the wood keeps its own coordinates
    c = bpy.data.cameras.new('Bake'); c.type = 'ORTHO'; c.ortho_scale = 1.; co = bpy.data.objects.new('Bake', c); co.location = (0, 0, 1); sc.collection.objects.link(co); sc.camera = co; c.clip_start = .1
    return br.render(sc, tempfile.gettempdir())[..., :3].copy()


def small_jpg(png, out, limit):
    from PIL import Image
    im = Image.open(png).convert('RGB')
    for q in (90, 86, 82, 78, 74, 70, 64, 58, 50):
        im.save(out, quality=q, optimize=True, progressive=True, subsampling=2)
        if os.path.getsize(out) <= limit: return q


def textures():
    import blender_render as br
    for n, mat, grey, title, cap in (('seat_top_natural', 'Ash, unfinished', None, 'Seat top, natural ash', 'Flat picture of the seat top for the 3D viewer: arched figure of three flat-sawn boards, grain from left to right, rear edge at the top. Colour only, no light.'),
                                     ('seat_top_paint', 'Ash, unfinished', (.22, .05), 'Seat top, grain lines for painted seats', 'Same figure as seat_top_natural, white with grey pores and faint arches. Multiply it by the paint colour.')):
        a = bake_top(mat, grey=grey); br.save(np.clip(a, 0, 1) if grey else br.to_srgb(a), f'{ROOT}/renders/{n}.png'); q = small_jpg(f'{ROOT}/renders/{n}.png', f'{ROOT}/renders/web/{n}.jpg', 196000)
        br.index_update(f'{ROOT}/renders', n, dict(file=n+'.png', web_jpg=f'web/{n}.jpg', title=title, caption=cap, finish='paint' if grey else 'natural', size=[a.shape[1], a.shape[0]], kind='texture'))
        print(n, 'jpg quality', q, os.path.getsize(f'{ROOT}/renders/web/{n}.jpg'), 'bytes; mean of the outer 8 px / of the whole picture', np.round(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)].mean(0), 3), np.round(a.mean((0, 1)), 3))


if __name__ == '__main__': textures()
