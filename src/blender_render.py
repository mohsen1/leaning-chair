"""All chair images. Opens blender/chair_9p5.blend, poses the parts, renders with Cycles (CPU) and composites in linear light.

  python src/blender_render.py --list
  python src/blender_render.py hero front ...            render these shots (existing files are overwritten)
  python src/blender_render.py --missing                 render whatever is not in renders/ yet
  python src/blender_render.py --scale 0.35 --out DIR X  quick preview
  python src/blender_render.py --captions                write titles and captions of existing pictures into renders/index.json, no rendering
Masters go to renders/*.png, web versions (< 250 kB) to renders/web/, the catalogue to renders/index.json.
Poses are given along the chair's own axes e (left to right rails), f (legs), z (depth), so every exploded part moves
along its real assembly direction."""
import os, sys, json, math, time, argparse, tempfile
os.environ.setdefault('OMP_NUM_THREADS', '2'); os.environ.setdefault('OPENCV_IO_ENABLE_OPENEXR', '1')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, cv2, bpy
from mathutils import Matrix, Vector
import blender_build as bb, chair_params as cp
MM = .001; BG = '#ECEAE4'; ACC = '#B5472B'
P_ALL = [f'P{i:02d}' for i in range(1, 13)]; D_ALL = [f'H01_D{i}' for i in range(1, 7)]
LEFT, RIGHT = ['P01', 'P03', 'P08', 'P10'], ['P02', 'P04', 'P09', 'P11']; H = cp.derived()['h']
A_, E_, F_, Z_ = bb.cad_basis()
FR = Matrix.Identity(4)
for i_, v_ in enumerate((E_, F_, Z_)): FR.col[i_][:3] = v_
FR.col[3][:3] = A_
def pose(cols, org=(0, 0, 0)):
    """frame axes e, f, z mapped to the three given world vectors"""
    M = Matrix.Identity(4)
    for i, v in enumerate(cols): M.col[i][:3] = v
    M.col[3][:3] = org; return M
FLAT_L = pose(((0, 0, 1), (1, 0, 0), (0, 1, 0)), (0, 0, cp.S/2*MM))                     # lying on its left side: e up, feet to the left
FLAT_R = pose(((0, 0, -1), (1, 0, 0), (0, -1, 0)), (-H*MM, 0, (cp.SPAN+1.5*cp.S)*MM))   # right frame, inner face up
def offs(**kw): return {k: v for k, v in kw.items()}
def many(ids, v): return {k: v for k in ids}

SHOTS = {}
L_ = lambda j: f"{[q for q in cp.joints() if q['id'] == j][0]['length']:g}"      # tenon length for the captions
def shot(name, title, caption, **kw): SHOTS[name] = dict(title=title, caption=caption, **kw)
BLACK, NAT, RED = 'black', 'natural', 'red'
up = dict(ground=True, size=(1600, 1600))
shot('hero', 'The chair', 'Black ash, three-quarter view from the front left. The frame leans 10 degrees to the viewer\'s right, the seat stays almost level.', az=-31, el=17, lens=85, finish=BLACK, **up)
shot('front', 'Front', 'Front view, long lens. All legs and rails share one lean; the right-hand joints sit 65 mm lower on their posts.', az=0, el=3, lens=150, finish=BLACK, **up)
shot('side_left', 'Left side', 'Seen from the left. The side frame is a plain rectangle with one low stretcher.', az=-90, el=3, lens=150, finish=BLACK, **up)
shot('side_right', 'Right side', 'Seen from the right, the side the chair leans to.', az=90, el=3, lens=150, finish=BLACK, **up)
shot('back', 'Back', 'Rear view. The right post stands 65 mm above the top rail.', az=180, el=3, lens=150, finish=BLACK, **up)
shot('top', 'Top', 'Orthographic top view, front edge at the bottom of the picture.', az=0, el=90, lens=85, ortho=True, finish=BLACK, **up)
shot('underside', 'Underside', 'From below and front. The underside of the seat is level and the board is thicker on the right, as in FRAMA\'s 3D file. For the even board of the photographs see seat_even.png.', az=-28, el=-32, lens=70, finish=BLACK, ground=False, size=(1600, 1600), lift=1.2)
shot('low_threequarter', 'Low three-quarter view', 'From the front right, close to the floor. Each foot stands on its lower right edge.', az=33, el=4, lens=60, finish=BLACK, **up)
EXP = {**many(('P01',), (-150, 0, -120)), **many(('P03',), (-150, 0, 120)), **many(('P08', 'P10'), (-150, 0, 0)), 'P02': (150, 0, -120), 'P04': (150, 0, 120), **many(('P09', 'P11'), (150, 0, 0)), 'P05': (0, 0, 120), 'P06': (0, 0, -120), 'P07': (0, 0, -120), **many(D_ALL[:3], (-68, 0, 0)), **many(D_ALL[3:], (68, 0, 0))}
shot('exploded', 'Exploded view', 'All 12 ash parts, unfinished, and 6 beech loose tenons, moved apart along their assembly directions. Every end of a rail or stretcher carries two thin tenons.', az=-36, el=24, lens=90, finish=NAT, off=EXP, ground=False, size=(2000, 1800), show=P_ALL+D_ALL, labels=True)
shot('exploded_black', 'Exploded view, black', 'The same view in the black finish. Tenons, mortises and loose tenons stay unfinished because the glue needs bare wood.', az=-36, el=24, lens=90, finish=BLACK, off=EXP, ground=False, size=(2000, 1800), show=P_ALL+D_ALL, labels=True)
det = dict(ground=False, size=(1600, 1200), labels=True)
shot('detail_front_left_assembled', 'Front left corner, closed', 'Leg P03, front rail P05 and side rail P08 meet as plain butt joints. The rounded arrises stop at the joint lines, so only fine closed lines show. All tenons are hidden.', az=-38, el=30, lens=100, finish=BLACK, focus=((0, 432, 185), 95), show=P_ALL+D_ALL, ground=False, size=(1600, 1200))
shot('detail_front_left_exploded', 'Front left corner, open', f'Seen from inside the chair. Every joint has two thin tenons side by side. Front rail P05 has the long pair, {L_("J01")} mm. Side rail P08 has the short pair, {L_("J08")} mm, which stops in front of the long one.', az=142, el=48, lens=100, finish=NAT, off={'P05': (62, 0, 0), 'P08': (0, 0, -62)}, focus=((26, 424, 158), 122), show=['P03', 'P05', 'P08'], **det)
shot('detail_rear_left_exploded', 'Rear left corner, open', f'Post P01 with side rail P08 (long pair of tenons, {L_("J07")} mm) and rear seat rail P06 (short pair, {L_("J03")} mm).', az=38, el=30, lens=100, finish=NAT, off={'P06': (62, 0, 0), 'P08': (0, 0, 62)}, focus=((26, 428, -158), 122), show=['P01', 'P06', 'P08'], **det)
shot('detail_right_rail_exploded', 'Right end of the front rail, open', f'P05 enters leg P04 65 mm below the side rail P09, so both pairs of tenons keep their full length of {L_("J02")} mm.', az=-142, el=28, lens=100, finish=NAT, off={'P05': (-62, 0, 0), 'P09': (0, 0, -62)}, focus=((343, 458, 160), 135), show=['P04', 'P05', 'P09'], **det)
shot('detail_seat_tenons', 'Seat on loose tenons', 'Six beech loose tenons carry the seat, three on each side. The outer slots in the side rail are longer, so the seat can move with humidity.', az=-52, el=34, lens=95, finish=NAT, off={'P09': (95, 0, 0), 'P12': (0, 0, 0), **many(D_ALL[3:], (55, 0, 0))}, focus=((224, 455, 0), 308), show=['P12', 'P09']+D_ALL, **det)
shot('detail_section_front_left', 'Cutaway of the front left corner', 'Cut through the middle of the rails, seen from above. Red: front rail P05 with its two long tenons. Blue: side rail P08 with its two short tenons. Cream: leg P03. Sand: the seat. Brown: one of its loose tenons, with room to slide in the rail. The small gaps at the tenon ends are glue pockets.', az=-20, el=62, lens=100, finish=NAT, focus=((20, 428, 162), 72), show=['P03', 'P05', 'P08', 'P12', 'H01_D3'], section=430., **det)

UPR = pose(((1, 0, 0), (0, 0, 1), (0, -1, 0)))                                           # upright in the closing jig, legs plumb, front towards the viewer
shot('detail_twin_tenon', 'Twin tenon', 'The right end of the front rail P05 in front of leg P04 (joint J02). Two tenons, each 6 mm thick, 26 mm high and 23 mm long, go into two mortises 24 mm deep. Nothing of this shows when the joint is closed.', az=-40, el=26, lens=100, finish=NAT, pose=UPR, off={'P05': (-50, 0, 0)}, focus=((333, 428, 185), 78), show=['P04', 'P05'], **det)
shot('detail_sample_joint', 'Break a sample joint', 'The leg piece is clamped upright with its open end up. A bucket hangs from the rail, 300 mm from the shoulder (red line), at most 50 mm above the floor. Add sand or water in small steps until the joint breaks.', az=20, el=17, lens=85, finish=NAT, sample=True, pose=pose(((1, 0, 0), (0, 1, 0), (0, 0, 1))), focus=((150, 0, 325), 525), ground=True, size=(1600, 1200), show=[])
st = dict(finish=NAT, size=(1600, 1200), ground=True, labels=True)
CLZ = lambda f, e, reach=48: dict(a=(e, f, -200), b=(e, f, 200), side=(-1 if e > 100 else 1, 0, 0), reach=reach)
CLE = lambda f, z, da=0, db=0, y=1, side=None: dict(a=(-15-da, f, z), b=(385+db, f, z), side=side or (0, 0, y), small=not da)
def arrz(e, f, z=200): return [((e, q, s*(z+92)), (e, q, s*(z+14))) for q in f for s in (-1, 1)]
def arre(e, pts, L=60): return [((e+L, f, z), (e, f, z)) for f, z in pts]
shot('step_01_parts', 'Check all parts', 'Twelve ash parts and six beech loose tenons, laid out and compared with the parts list. All assembly pictures show bare ash so that the joints read clearly.', az=0, el=58, lens=85, layout=True, show=P_ALL+D_ALL, manual='s_parts', **st)
shot('step_02_dry_fit', 'Put everything together without glue', 'Dry fit: both side frames, the three cross rails and the seat move together along one direction.', az=-31, el=18, lens=85, show=P_ALL+D_ALL, off={**many(LEFT, (-85, 0, 0)), **many(RIGHT, (85, 0, 0))}, manual='s_dry', **{**st, 'ground': False, 'size': (1600, 1400)})
shot('step_03_left_frame_open', 'Left side frame, open', 'Rear post P01, front leg P03, seat side rail P08 and stretcher P10 on the flat jig board, outer face down. All corners are square.', az=-24, el=40, lens=80, pose=FLAT_L, show=LEFT, off={'P03': (0, 0, 105), **many(('P08', 'P10'), (0, 0, 52))}, board='L', arrows=[((25, f, 400), (25, f, 318)) for f in (280, 430)], manual='s_left', **st)
shot('step_04_left_frame_clamped', 'Left side frame, clamped', 'One clamp across each rail, with two small cauls each. The two darker blocks are the waxed dummy tenons G11: they keep glue out of the open mortises for P05 and P06. The clamp at the seat rail has a long reach, at least 85 mm, so that the dummies can be pulled out under its bar.', az=-24, el=40, lens=80, pose=FLAT_L, show=LEFT, board='L', dummies=True, clamps=[CLZ(280, 0, 60), CLZ(430, 0, 85)], manual='s_left', **st)
shot('step_05_right_frame_open', 'Right side frame, open', 'P02, P04, P09 and P11 on the same board, outer face down. This frame is the mirror image of the left one, with the rails at the same distance from the feet.', az=-24, el=40, lens=80, pose=FLAT_R, show=RIGHT, off={'P02': (0, 0, -105), **many(('P09', 'P11'), (0, 0, -52))}, board='R', arrows=[((345, f+H, -400), (345, f+H, -318)) for f in (280, 430)], manual='s_right', **st)
shot('step_06_right_frame_clamped', 'Right side frame, clamped', 'Same board, same two clamps, same check. No dummy tenons needed. No load for 24 hours.', az=-24, el=40, lens=80, pose=FLAT_R, show=RIGHT, board='R', clamps=[CLZ(280+H, 370), CLZ(430+H, 370)], manual='s_right', **st)
shot('step_07_seat_tenons', 'Glue the loose tenons into the seat', 'All six go 25 mm deep into the seat, 15 mm stay out. When the glue is dry, the free part of the four outer ones gets wax.', az=-28, el=36, lens=85, pose=pose(((1, 0, 0), (0, 0, 1), (0, -1, 0))), show=['P12']+D_ALL, off={**many(D_ALL[:3], (-48, 0, 0)), **many(D_ALL[3:], (48, 0, 0))}, arrows=[((-98, 430, z), (-52, 430, z)) for z in cp.DOM_Z]+[((468, 430+H, z), (422, 430+H, z)) for z in cp.DOM_Z], manual='s_seat', **st)
shot('step_08_cross_rails', 'Stand the cross rails in the left frame', 'The left frame lies on two blocks, inner face up. P05, P06 and P07 go straight down, both tenons of a pair at the same time.', az=-32, el=24, lens=80, pose=FLAT_L, show=LEFT+['P05', 'P06', 'P07'], off=many(('P05', 'P06', 'P07'), (85, 0, 0)), arrows=arre(462, ((430, 185), (430, -185), (785, -185))), blocks=True, manual='s_close', **st)
shot('step_09_seat', 'Stand the seat on the left rail', 'The seat goes down between the rails, with its three loose tenons into the slots of P08. Glue only in the middle slot.', az=-32, el=24, lens=80, pose=FLAT_L, show=LEFT+['P05', 'P06', 'P07', 'P12']+D_ALL, off=many(['P12']+D_ALL, (110, 0, 0)), arrows=arre(500, ((462, -70), (462, 70))), blocks=True, manual='s_close', **st)
shot('step_10_right_frame', 'Lower the right frame', f'Three pairs of tenons and three loose tenons meet at the same time. The joints of the right frame sit {H:.1f} mm closer to its feet than those of the left frame.', az=-32, el=22, lens=80, pose=FLAT_L, show=P_ALL+D_ALL, off=many(RIGHT, (95, 0, 0)), arrows=arre(500, ((250+H, -185), (250+H, 185))), blocks=True, manual='s_rehearse', **st)
shot('step_11_clamped_in_jig', 'Clamp in the closing jig', 'The chair stands in the stepped jig with all legs plumb. Four clamps pull from left to right: two on the long cauls in line with P05 and P06, a light one in the middle below the seat, one at P07.', az=-30, el=16, lens=80, pose=UPR, show=P_ALL+D_ALL, closing=True, cauls=True, clamps=[CLE(442, 176, 18, 18), CLE(442, -176, 18, 18, -1), CLE(442, 0, 18, 18, side=(0, -1, 0)), CLE(785, -185, y=-1)], manual='s_close', **{**st, 'size': (1600, 1500)})
shot('step_12_level', 'Stand it up and check the feet', 'Out of the jig the chair leans 10 degrees by itself, and each foot touches along its lower right edge. The 10 degree gauge stands on the floor against the right face of front leg P04.', az=-31, el=14, lens=85, gauge=True, show=P_ALL+D_ALL, manual='s_level', **{**st, 'size': (1600, 1600)})
shot('step_13_finished', 'Final coats', 'The original look: black stain under a thin clear matt lacquer. The grain stays visible as fine open lines. The chair ordered here is red, see hero_red.png.', az=-31, el=14, lens=85, finish=BLACK, size=(1600, 1600), ground=True, show=P_ALL+D_ALL, manual='s_black')
# the open question about the seat: both forms, same camera, light and grain figure; only part P12 differs
SEATS = dict(wedge=('Wedge seat', 'The seat as in FRAMA\'s 3D file: 29.5 mm thick at the left end, 34.75 mm at the right, underside level. At the right it reaches about 5 mm below the side rail.'),
             even=('Even seat', 'The seat as an even board, 29.5 mm thick from end to end and flush with both side rails, top and bottom. FRAMA\'s product photo shows an even board, measured about 27.5 to 28 mm.'))
for k_, (t_, c_) in SEATS.items():
    shot('seat_'+k_, t_, c_, seat=k_, az=-20, el=3, lens=100, finish=RED, **up)
    shot(f'seat_{k_}_detail', t_+', right front corner', c_, seat=k_, az=8, el=8, lens=100, finish=RED, focus=((292, 462, 190), 118), show=P_ALL+D_ALL, ground=False, size=(1600, 1200))
for n_ in ('frama_1', 'frama_3', 'frama_4', 'frama_5'): shot('match_'+n_, f'Camera match {n_}', f'Same camera as the product photo {n_}.png, neutral white background.', match=n_, finish=BLACK, size=(2000, 1600), ground=False, show=P_ALL+D_ALL)
shot('match_frama_1_even', 'Camera match frama_1, even seat', 'Same camera and light as match_frama_1.png, with the even seat board.', match='frama_1', seat='even', finish=BLACK, size=(2000, 1600), ground=False, show=P_ALL+D_ALL)
shot('interior_frama_2', 'Interior view', 'Simple concrete room with the camera of the interior photo frama_2.jpg.', match='frama_2', room=True, finish=BLACK, size=(2000, 1600), ground=False, show=P_ALL+D_ALL)

# ------------------------------------------------------------------ helpers
def frame_pt(p, W): return W @ Vector((p[0]*MM, p[1]*MM, p[2]*MM))
def set_camera(cam, sc, vec=None):
    """OpenCV style camera vector (GLB axes, mm) -> Blender camera, pinhole part only"""
    from scipy.spatial.transform import Rotation as R
    c = np.asarray(vec); M = R.from_rotvec(c[:3]).as_matrix(); C = -M.T@c[3:6]*MM; T = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); Rb = T@M.T@np.diag([1, -1, -1.])
    m = Matrix.Identity(4)
    for i in range(3): m[i][3] = (T@C)[i]; m[i][:3] = Rb[i]
    cam.matrix_world = m; d = cam.data; d.type = 'PERSP'; d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; d.lens = 36*c[6]/2000; d.shift_x, d.shift_y = -c[7]/2000, c[8]/2000; d.clip_start, d.clip_end = .05, 50
def auto_camera(cam, sc, objs, s, W):
    w, h = s['size']; d = cam.data; d.sensor_fit = 'AUTO'; d.shift_x = d.shift_y = 0; d.lens = s['lens']; d.type = 'ORTHO' if s.get('ortho') else 'PERSP'; a, e = math.radians(s['az']), math.radians(s['el'])
    dr = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); upv = Vector((0, 1, 0)) if abs(s['el']) > 89 else Vector((0, 0, 1)); zc = dr; xc = upv.cross(zc).normalized(); yc = zc.cross(xc); R3 = Matrix((xc, yc, zc)).transposed()
    if 'focus' in s: c, r = s['focus']; c = frame_pt(c, W); P = [c+(xc*q+yc*p*h/w)*r*MM for q in (-1, 1) for p in (-1, 1)]; marg = 1.
    else: P = [o.matrix_world @ v.co for o in objs for v in list(o.data.vertices)[::3]]; marg = s.get('margin', 1.16)
    Q = np.array(P)@np.array(R3); t = w/2/(18/d.lens*max(w, h)/2) if d.type == 'PERSP' else 1; tx = 18/d.lens*min(1, w/h)/marg; ty = 18/d.lens*min(1, h/w)/marg
    if d.type == 'ORTHO':
        c = (Q.max(0)+Q.min(0))/2; ex = Q.max(0)-Q.min(0); d.ortho_scale = max(ex[0]*max(1, h/w), ex[1]*max(1, w/h))*marg; loc = np.array([c[0], c[1], Q[:, 2].max()+2])
    else:   # tightest perspective position that keeps every point inside the margin
        a1, a2, b1, b2 = (Q[:, 0]+tx*Q[:, 2]).max(), (Q[:, 0]-tx*Q[:, 2]).min(), (Q[:, 1]+ty*Q[:, 2]).max(), (Q[:, 1]-ty*Q[:, 2]).min(); D = max((a1-a2)/2/tx, (b1-b2)/2/ty); loc = np.array([(a1+a2)/2, (b1+b2)/2, D])
    m = R3.to_4x4(); m.translation = R3 @ Vector(loc); cam.matrix_world = m; d.clip_start, d.clip_end = .02, 60
def simple_mat(name, col, rough=.6, metal=0., emit=0.):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = bb.srgb(col); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = bb.srgb(col); b.inputs['Emission Strength'].default_value = emit
    return m
def add_box(name, lo, hi, mat, W=None, bevel=1.5):
    """axis-aligned box in mm in the coordinates of W (default world)"""
    import bmesh
    lo, hi = np.minimum(lo, hi)*MM, np.maximum(lo, hi)*MM; me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((lo+hi)/2)+Vector(np.array(v.co)*(hi-lo))
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel*MM, float((hi-lo).min())/3), segments=2, affect='EDGES', profile=.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); me.materials.append(mat); bpy.data.collections['Jigs'].objects.link(o)
    if W is not None: o.matrix_world = W
    return o
def rod(name, a, b, r0, r1, mat):
    import bmesh
    a, b = Vector(a), Vector(b); L = (b-a).length; me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r0, radius2=r1, depth=L); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new(name, me)
    o.matrix_world = Matrix.Translation((a+b)/2) @ (b-a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); bpy.data.collections['Jigs'].objects.link(o); return o
def arrow(a, b): m = simple_mat('Arrow', ACC, .6, 0, .55); a, b = Vector(a), Vector(b); L = (b-a).length; h = min(.028, L*.5); k = b-(b-a).normalized()*h; rod('Arrow', a, k, .0048, .0048, m); rod('Arrow head', k, b, .0125, .0001, m)
def clamp(c, W):
    """simplified bar clamp: two cauls G08, two jaws, one bar beside the work"""
    a, b = np.array(c['a'], float), np.array(c['b'], float); d = (b-a)/np.linalg.norm(b-a); side = np.array(c['side'], float); wd = np.cross(d, side); steel, pad = simple_mat('Clamp steel', '#55585C', .35, .9), bpy.data.materials['Jig, birch plywood']
    def block(p, hd, hs, hw, m, n): v = np.abs(d)*hd+np.abs(side)*hs+np.abs(wd)*hw; add_box(n, p-v, p+v, m, W)
    k = 18 if c.get('small', True) else 0; R = c.get('reach', 48)        # R = distance of the bar from the clamping line
    for p, s in ((a, -1), (b, 1)):
        if k: block(p+d*s*9, 9, 15, 40, pad, 'Caul G08')
        block(p+d*s*(k+4), 4, 13, 13, steel, 'Clamp pad'); q = p+d*s*(k+16)+side*(R-8)/2; block(q, 8, (R+24)/2, 9, steel, 'Clamp jaw')
    L = np.linalg.norm(b-a)/2+k+24; block((a+b)/2+side*R+d*22, L+22, 5, 10, steel, 'Clamp bar')
def jig_objects(solids, W):
    """solids of src/jigs.py (mm, any axes) -> objects placed with W"""
    ply = bpy.data.materials['Jig, birch plywood']; I = Matrix.Identity(4)
    for n, q in solids.items(): me = bb.solid_to_mesh(q, n, I); o = bpy.data.objects.new('Jig '+n, me); me.materials.append(ply); o.matrix_world = W; bpy.data.collections['Jigs'].objects.link(o)
def boards(s, W):
    """side frame board G01 to G04 from src/jigs.py, under the frame (board axes: x = along the legs, y = across, z = up)"""
    import jigs; s_ = 1 if s['board'] == 'L' else -1; e0, f0 = (-cp.S/2, 0.) if s_ > 0 else (cp.SPAN+1.5*cp.S, H); G = Matrix.Identity(4)
    for i, v in enumerate(((0, 1, 0), (0, 0, s_), (s_, 0, 0))): G.col[i][:3] = v      # board x, y, z in frame axes e, f, z
    o = Vector((e0, f0, -s_*(cp.SPAN/2+cp.S)))*MM; G.col[3][:3] = o-(G.to_3x3() @ Vector((jigs.FR, jigs.FR, jigs.T)))*MM; jig_objects(jigs.board(), W @ G)
def closing_jig(W, cauls=False):
    import jigs, cadquery as cq
    jig_objects(jigs.closing(), W)
    if cauls:   # long cauls G07 at seat level, one on each side
        LC, T = jigs.LC, jigs.T; C = {}
        for i, e in enumerate((-cp.S/2-T, cp.SPAN+1.5*cp.S)): C[f'G07_{i+1}'] = jigs.flat('G07').moved(cq.Location(cq.Plane(origin=(e, 442-LC[1]/2, LC[0]/2), xDir=(0, 0, -1), normal=(1, 0, 0))))
        jig_objects(C, W)
def gauge(z0):
    """angle gauge G09 with its foot G10 on the floor, sloping edge against the right face of front leg P04, foot behind the leg"""
    import jigs; q = A_+E_*((cp.SPAN+1.5*cp.S)*MM)+F_*(H*MM); W = Matrix.Translation((q.x+(z0-q.z)*math.tan(jigs.TH), -cp.SPAN/2*MM, z0)); jig_objects(jigs.gauge(), W)
def blocks(W):
    """two blocks, 100 mm high, under the left frame: one under post P01, one under leg P03, so that every joint is backed up while the parts are tapped down"""
    m = bpy.data.materials['Jig, birch plywood']; z = cp.SPAN/2+cp.S/2
    for n, f0, f1, zc in (('Block under P01', 120, cp.H_POST, -z), ('Block under P03', 60, cp.H_LEG, z)): add_box(n, (-cp.S/2-100, f0, zc-30), (-cp.S/2, f1, zc+30), m, W, 2.5)
def dummies(W):
    """twin dummy tenons G11 of src/jigs.py in the open mortises for P05 (in P03) and P06 (in P01)"""
    import jigs; m = simple_mat('Dummy tenon, waxed ash', '#A9743A', .35); I = Matrix.Identity(4)
    for i in jigs.DUM: o = bpy.data.objects.new('Jig G11 '+i, bb.solid_to_mesh(jigs.dummy_in_place(i), 'G11 '+i, I)); o.data.materials.append(m); o.matrix_world = W; bpy.data.collections['Jigs'].objects.link(o)
def v3(*p): return Vector(p)*MM
def sample_joint():
    """the test of docs/testing/prototype_protocol.md part 2: sample J01 = leg piece TP1 (200 long, open end up) in a vice,
    rail piece TP2 (337 + 23 tenon), short stub TP3 of the side rail, bucket 300 from the shoulder"""
    import chair_cad as cc, cadquery as cq
    j = [q for q in cp.joints() if q['id'] == 'J01'][0]; M = cp.members(); (e0, e1), (f0, f1), (z0, z1) = M['P05']['box']; lb = M['P03']['box']; zt = 555.; r = cp.ARRIS
    leg = cc.rbox((lb[0], (f1-200, f1), lb[2])).edges('|Y').fillet(r); rail = cc.rbox(((e0, e0+360-j['length']), (f0, f1), (z0, z1))).edges('|X').fillet(r); q = M['P08']['box']; stub = cc.rbox((q[0], q[1], (q[2][1]-40, q[2][1]))).edges('|Z').fillet(r)
    c = cp.ARRIS*1.05; leg = leg.union(cc.rbox(((lb[0][1]-c, lb[0][1]), (f0, f1), lb[2])))                 # joint line stays sharp, as on the chair
    for q in cc.mortise_solids(j): leg = leg.cut(q)
    for q in cc.tenon_solids(j): rail = rail.union(q)
    W = pose(((1, 0, 0), (0, 0, 1), (0, -1, 0)), (0, (z0+z1)/2*MM, (zt+95-f1)*MM)); out = []; F = cc.frame_to_cad()
    for pid, w in (('P03', leg), ('P05', rail), ('P08', stub)):
        L = bb.local_frame(pid); o = bpy.data.objects.new('Sample '+pid, bb.solid_to_mesh(w.val().moved(F), 'Sample '+pid, L)); o.matrix_world = W @ FR.inverted() @ L; bpy.data.collections['Jigs'].objects.link(o); o.data.materials.append(bpy.data.materials['Ash, unfinished']); out.append(o)
        for k in ('grain_seed', 'pith_y', 'pith_z', 'stave_w', 'taper', 'wander'): o[k] = bpy.data.objects[pid][k]
    bench, steel, zinc = simple_mat('Bench, grey', '#A7A196', .8), simple_mat('Clamp steel', '#55585C', .35, .9), simple_mat('Bucket zinc', '#A9ADB0', .42, .75); rope, water, red = simple_mat('Rope', '#8C7B5E', .9), simple_mat('Water', '#6E8790', .08), simple_mat('Arrow', ACC, .6, 0, .55)
    # bench with a leg vice: the lower half of the leg piece sits between bench edge and jaw, the joint stands free above them
    add_box('Bench top', (-620, -230, zt-80), (-15, 230, zt), bench, None, 3); add_box('Bench leg', (-125, -170, 0), (-45, 170, zt-80), bench, None, 3); add_box('Bench leg', (-600, -170, 0), (-520, 170, zt-80), bench, None, 3); add_box('Bench rail', (-520, -40, 80), (-125, 40, 170), bench, None, 3)
    add_box('Vice jaw', (15, -42, zt-215), (50, 42, zt-6), bench, None, 3); q = zt-158
    rod('Vice screw', v3(-45, 0, q), v3(95, 0, q), .012, .012, steel); add_box('Vice plate', (50, -30, q-30), (57, 30, q+30), steel, None, 1.5); rod('Vice hub', v3(57, 0, q), v3(104, 0, q), .018, .018, steel); rod('Vice handle', v3(90, -100, q), v3(90, 100, q), .006, .006, steel)
    for y in (-100, 100): rod('Vice handle end', v3(90, y-8, q), v3(90, y+8, q), .0105, .0105, steel)
    # bucket, bail, rope
    x = 15+300.; zr = zt+80.; zb, hb, r0, r1 = 45., 290., 108., 146.; bucket(x, zb, hb, r0, r1, zinc, water); top = zb+hb; n = 28; P = [v3(x, -(r1+3)*math.cos(a), top-22+150*math.sin(a)) for a in np.linspace(0, math.pi, n)]
    for a, b in zip(P, P[1:]): rod('Bail', a, b+(b-a)*.12, .0032, .0032, steel)
    w_ = 19.; zl = top-22+150
    for y in (-w_, w_): rod('Rope', v3(x, y*.25, zl), v3(x, y, zr-16), .0033, .0033, rope); rod('Rope', v3(x, y, zr-18), v3(x, y, zr+18), .0033, .0033, rope)
    rod('Rope', v3(x, -w_-2, zr+18), v3(x, w_+2, zr+18), .0033, .0033, rope); rod('Knot', v3(x, -9, zl+4), v3(x, 9, zl+4), .008, .008, rope)
    # the 300 mm as a plain line with two end marks above the rail
    h = zr+46; rod('Measure', v3(15, 0, h), v3(x, 0, h), .0022, .0022, red); [rod('Measure end', v3(q, 0, h-14), v3(q, 0, h+14), .0022, .0022, red) for q in (15, x)]
    return out
def bucket(x, zb, h, r0, r1, mat, water, n=72, t=1.6):
    """open sheet metal bucket with a rolled rim, two thirds full"""
    def lathe(nm, prof, m):
        V = [(x+r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z) for r, z in prof for i in range(n)]; F = [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(prof)-1) for i in range(n)]
        me = bpy.data.meshes.new(nm); me.from_pydata([Vector(q)*MM for q in V], [], F); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.materials.append(m); o = bpy.data.objects.new(nm, me); bpy.data.collections['Jigs'].objects.link(o)
        e = o.modifiers.new('Crisp', 'EDGE_SPLIT'); e.split_angle = math.radians(35); return o
    g = lambda z: r0+(r1-r0)*(z-zb)/h; rim = [(r1+3.2*math.cos(a), zb+h+3.2*math.sin(a)) for a in np.linspace(-math.pi/2, math.pi, 9)]
    lathe('Bucket', [(.1, zb+8), (r0-4, zb+8), (r0, zb), (r0, zb+1), (g(zb+h*.5), zb+h*.5), (g(zb+h*.5)+2, zb+h*.5+3), (g(zb+h*.5+6), zb+h*.5+6), (r1, zb+h-3)]+rim+[(r1-t, zb+h), (r0-t, zb+10), (.1, zb+10)], mat)
    z = zb+h*.7; lathe('Water', [(.1, z), (g(z)-t-.3, z)], water)

LOBES = ('back', 'left', 'right', 'top', 'bottom', 'front', 'front_left', 'front_right', 'softbox')
def match_world(sc, cam, weights=None):
    """studio of the product photos as a camera-oriented environment: soft lobes behind, beside, above, below and in front"""
    w = bpy.data.worlds.get('Match world') or bpy.data.worlds.new('Match world'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); g = bb.G(t); d = g.n('ShaderNodeTexCoord').outputs['Generated']; tot = None; R3 = cam.matrix_world.to_3x3()
    ax = dict(back=-R3.col[2], front=R3.col[2], left=-R3.col[0], right=R3.col[0], top=Vector((0, 0, 1)), bottom=Vector((0, 0, -1)))
    X, Bk, Up = R3.col[0], R3.col[2], Vector((0, 0, 1)); ax.update(front_left=(Bk-X).normalized(), front_right=(Bk+X).normalized()); lo = lambda k: .72 if '_' in k else .25
    # near softbox: only the upper posts mirror it (visible in frama_4), so it must be a real area light, not a far lobe
    sb = bpy.data.objects.get('Softbox'); v = (weights or {}).get('softbox', 0.)
    if v > 0:
        N = -E_; P = A_-E_*(cp.S/2*MM)+F_*.66-Z_*.185; V = (cam.matrix_world.translation-P).normalized(); r_ = 2*V.dot(N)*N-V; r_ = r_ if V.dot(N) > .7 else Bk+X
        if sb is None: L = bpy.data.lights.new('Softbox', 'AREA'); L.shape = 'RECTANGLE'; L.size, L.size_y = 1.2, .8; sb = bpy.data.objects.new('Softbox', L); bpy.data.collections['Studio'].objects.link(sb)
        sb.location = P+r_.normalized()*1.5+Vector((0, 0, .34)); sb.rotation_euler = (P-sb.location).to_track_quat('-Z', 'Y').to_euler(); sb.data.energy = v*10; sb.data.color = tuple((weights or {}).get('tint', (1, 1, 1))); sb.hide_render = False
    elif sb: sb.hide_render = True
    for k in LOBES:
        v = (weights or {}).get(k, 0.)
        if v <= 0 or k == 'softbox': continue
        dp = g.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); t.links.new(d, dp.inputs[0]); dp.inputs[1].default_value = ax[k]; q = g.m('MULTIPLY', g.step(dp.outputs['Value'], lo(k), .95), v); tot = q if tot is None else g.m('ADD', tot, q)
    b = g.n('ShaderNodeBackground'); g.link(tot if tot is not None else 0., b.inputs[1]); b.inputs[0].default_value = tuple((weights or {}).get('tint', (1, 1, 1)))+(1,); t.links.new(b.outputs[0], g.n('ShaderNodeOutputWorld').inputs[0])
def room(sc, cam):
    """floor and wall placed from the frama_2 camera: the wall meets the floor where the photo shows it (v = 1135 px)"""
    o = cam.matrix_world.translation; d = cam.matrix_world.to_3x3(); y = (800+cam.data.shift_y*2000-1135)/(cam.data.lens/36*2000); hit = []
    for u in (200., 1800.):
        x = (u-1000+cam.data.shift_x*2000)/(cam.data.lens/36*2000); r = d @ Vector((x, y, -1)); hit.append(o-r*(o.z/r.z))
    a, b = hit; e = (b-a).normalized(); n = Vector((-e.y, e.x, 0)); n = n if n.dot(o-a) > 0 else -n
    def quad(nm, P, mat): me = bpy.data.meshes.new(nm); me.from_pydata(P, [], [(0, 1, 2, 3)]); q = bpy.data.objects.new(nm, me); me.materials.append(mat); bpy.data.collections['Jigs'].objects.link(q); return q
    def concrete(nm, c0, c1, c2, sc_, rough, pebble):
        m = bpy.data.materials.new(nm); m.use_nodes = True; t = m.node_tree; g = bb.G(t); b_ = t.nodes['Principled BSDF']; P = g.n('ShaderNodeTexCoord').outputs['Object']; n1 = g.noise(P, sc_, 8., .6); n2 = g.noise(P, sc_*9, 5., .6); col = g.mix(g.step(n1, .35, .65), bb.srgb(c0), bb.srgb(c1)); col = g.mix(g.step(n2, .62, .8, 0, .5), col, bb.srgb(c2)); h = g.m('MULTIPLY', n2, .3)
        if pebble:   # exposed-aggregate bands
            v = g.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); g.link(P, v.inputs['Vector']); v.inputs['Scale'].default_value = 62.; sp = g.n('ShaderNodeSeparateXYZ'); g.link(P, sp.inputs[0]); q = sp.outputs
            dg = g.xyz(g.m('MULTIPLY', q[0], .55), g.m('MULTIPLY', q[1], .55), g.m('SUBTRACT', g.m('MULTIPLY', q[2], 2.1), g.m('MULTIPLY', q[0], 1.0))); band = g.step(g.noise(dg, 1.5, 5., .55), .50, .57); stone = g.step(v.outputs['Distance'], .0, .22)
            col = g.mix(g.m('MULTIPLY', band, stone), col, bb.srgb('#D9D4C8')); col = g.mix(g.m('MULTIPLY', band, g.m('SUBTRACT', 1., stone)), col, bb.srgb('#A49A87')); h = g.m('ADD', h, g.m('MULTIPLY', band, stone))
        g.link(col, b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = rough; bp = g.n('ShaderNodeBump'); bp.inputs['Distance'].default_value = .003 if pebble else .0004; g.link(h, bp.inputs['Height']); t.links.new(bp.outputs[0], b_.inputs['Normal']); return m
    c = (a+b)/2; quad('Floor', [c-e*6, c+e*6, c+e*6+n*8, c-e*6+n*8], concrete('Floor concrete', '#98928A', '#837D73', '#A9A297', 1.3, .36, False)); quad('Wall', [c-e*6, c+e*6, c+e*6+Vector((0, 0, 4)), c-e*6+Vector((0, 0, 4))], concrete('Wall concrete', '#C9C3B5', '#B9B2A3', '#D6D1C5', .9, .9, True))
    bpy.data.worlds['Studio world'].node_tree.nodes['Background'].inputs[0].default_value = bb.srgb('#EEEAE2'); bpy.data.worlds['Studio world'].node_tree.nodes['Background'].inputs[1].default_value = .42
    for k, p, E, sz in (('Light key', c+n*3.4-e*2.4+Vector((0, 0, 2.6)), 130, (1.8, 1.8)), ('Light top', c+n*1.6+Vector((0, 0, 3.2)), 70, (3., 2.)), ('Light rim', c+n*2.5+e*3+Vector((0, 0, 1.8)), 14, (1.5, 2.))):
        L = bpy.data.objects[k]; L.location = p; L.rotation_euler = (Vector((0, 0, .4))-p).to_track_quat('-Z', 'Y').to_euler(); L.data.energy = E; L.data.size, L.data.size_y = sz; L.data.color = (1, .97, .92)

SECT = {'P03': '#D9C8A8', 'P05': '#C4694F', 'P08': '#5F86A8', 'P12': '#CDBFA4', 'H01_D3': '#A9764C'}
def section_objects(ids, fcut):
    """exact B-rep half cut at frame height f = fcut; the cut faces get a flat tint per part"""
    import cadquery as cq, chair_cad as cc
    B = cc.build(); F = cc.frame_to_cad(); out = []
    for pid in ids:
        w = B[pid].cut(cq.Workplane('XY').box(3000, 1000, 3000).translate((0, fcut+500, 0))); L = bb.local_frame(pid); s = w.val() if w.solids().size() == 1 else w.solids().vals()[0]; me = bb.solid_to_mesh(s.moved(F), pid+'_cut', L); o = bpy.data.objects.new(pid+'_cut', me); o.matrix_world = L; bpy.data.collections['Jigs'].objects.link(o)
        for k in ('grain_seed', 'pith_y', 'pith_z', 'stave_w', 'taper', 'wander'): o[k] = bpy.data.objects[pid][k]
        me.materials.append(bpy.data.materials['Ash, unfinished']); me.materials.append(simple_mat('Section '+pid, SECT[pid], .8)); G = FR.inverted() @ L
        for p in me.polygons:
            if all(abs((G @ me.vertices[i].co).y/MM-fcut) < .01 for i in p.vertices): p.material_index = 1
        out.append(o)
    return out
def lay_out(sc):
    """all parts side by side, long axis left to right, joints visible"""
    pos = {'P01': (0, 300), 'P02': (0, 240), 'P03': (-178, 170), 'P04': (-178, 110), 'P05': (-207, 40), 'P07': (-207, -20), 'P06': (-207, -80), 'P08': (207, 40), 'P09': (207, -20), 'P10': (207, -80), 'P11': (207, -140), 'P12': (640, 130)}
    roll = {'P02': 180, 'P05': 90, 'P06': 90, 'P07': 90}      # turned about the long axis so that both tenons of a pair, and the mortises of P02, can be seen
    for k, (x, y) in pos.items(): o = bpy.data.objects[k]; R3 = Matrix.Rotation(math.radians(roll.get(k, 0)), 4, 'X'); o.matrix_world = R3; z = min((o.matrix_world @ v.co).z for v in o.data.vertices); o.matrix_world = Matrix.Translation((x*MM, y*MM, -z)) @ R3
    for i, k in enumerate(D_ALL): o = bpy.data.objects[k]; o.matrix_world = Matrix.Translation(((510+i*52)*MM, -135*MM, .004)) @ Matrix.Rotation(math.pi/2, 4, 'Z')
def load(): bpy.ops.wm.open_mainfile(filepath=bb.BLEND); return bpy.context.scene
def setup(name, scale=1., samples=40, threads=2, weights=None):
    s = SHOTS[name]; sc = load(); w, h = s['size']; bb.render_settings(sc, w, h, samples, threads); sc.render.resolution_percentage = round(scale*100); sc.cycles.adaptive_threshold = .03; cam = bpy.data.objects['Hero']; sc.camera = cam
    if s.get('seat', cp.SEAT_FORM) != cp.SEAT_FORM: bpy.data.objects['P12'].data = bpy.data.objects['P12_'+s['seat']].data      # same local axes, see blender_build.py
    bpy.data.collections['Jigs'].hide_render = False; bb.set_finish(s['finish']); show = s.get('show', P_ALL+D_ALL); W = s.get('pose', FR); objs = []; Finv = FR.inverted()
    for k in P_ALL+D_ALL:
        o = bpy.data.objects[k]; o.hide_render = k not in show
        if k in show: d = s.get('off', {}).get(k, (0, 0, 0)); o.matrix_world = W @ Matrix.Translation(Vector(d)*MM) @ Finv @ o.matrix_world; objs.append(o)
    if s.get('layout'): lay_out(sc)
    if s.get('sample'): objs = sample_joint()
    if s.get('section'):
        for o in objs: o.hide_render = True
        objs = section_objects(show, s['section'])
    bpy.context.view_layer.update()
    if s.get('board'): boards(s, W)
    if s.get('closing'): closing_jig(W, s.get('cauls'))
    if s.get('blocks'): blocks(W)
    if s.get('dummies'): dummies(W)
    if s.get('gauge'): gauge(min((o.matrix_world @ v.co).z for o in objs for v in o.data.vertices))
    for c in s.get('clamps', []): clamp(c, W)
    for a, b in s.get('arrows', []): arrow(frame_pt(a, W), frame_pt(b, W))
    bpy.context.view_layer.update(); allo = objs+[o for o in bpy.data.collections['Jigs'].objects if not o.name.endswith('_cut')]; g = bpy.data.objects['Ground']; g.hide_render = not s['ground']
    if s['ground']: g.location.z = min(min((o.matrix_world @ v.co).z for v in o.data.vertices) for o in allo)
    if s.get('match'):
        J = json.load(open(f'{ROOT}/analysis/overlay_cameras.json')); c = J['frama_2']['cam'] if s['match'] == 'frama_2' else J['cases']['MODEL_PINHOLE'][s['match']]['cam']; set_camera(cam, sc, c)
        if s.get('room'): room(sc, cam); sc.render.film_transparent = False
        else:
            for L in ('Light key', 'Light top', 'Light rim'): bpy.data.objects[L].hide_render = True
            f = f'{ROOT}/analysis/overlay_light.json'; match_world(sc, cam, weights or (json.load(open(f))['weights'][s['match']] if os.path.exists(f) else dict(back=1., left=.6, right=.6, top=.8, bottom=.7)))
    else:
        auto_camera(cam, sc, allo, s, W); a = math.radians(s['az'])   # the lights turn with the camera so that every view has the same light
        if s['el'] < 0: bpy.data.objects['Light top'].location.z = -1.6; bpy.data.objects['Light top'].rotation_euler = (math.pi, 0, 0); bpy.data.worlds['Studio world'].node_tree.nodes['Background'].inputs[1].default_value = .8
        for L in ('Light key', 'Light top', 'Light rim'):
            o = bpy.data.objects[L]; o.matrix_world = Matrix.Rotation(a+math.radians(31), 4, 'Z') @ o.matrix_basis
            if s['finish'] == NAT: o.data.energy *= 1.12
        if s['finish'] == NAT: bpy.data.worlds['Studio world'].node_tree.nodes['Background'].inputs[1].default_value *= 1.15
    bpy.context.view_layer.update(); return sc, s, objs
def labels(sc, objs):
    from bpy_extras.object_utils import world_to_camera_view as wv
    out = []
    for o in objs:
        bb_ = [o.matrix_world @ Vector(c) for c in o.bound_box]; p = wv(sc, sc.camera, sum(bb_, Vector())/8); out.append(dict(id=o.name.replace('_cut', '').replace('H01_', ''), x=round(p.x, 4), y=round(1-p.y, 4)))
    return out
def to_srgb(x): x = np.clip(x, 0, 1); return np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4)-.055)
def render(sc, tmp):
    r = sc.render; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.image_settings.color_mode = 'RGBA'; f = f'{tmp}/r{os.getpid()}.exr'; r.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); w, h = im.size; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); os.remove(f); return a.reshape(h, w, 4)[::-1]
def render_shot(sc, s, tmp, scale, samples):
    """chair pass (ground only as a light bouncer, invisible to the camera) plus a soft ground shadow pass at 40 % resolution"""
    g = bpy.data.objects['Ground']
    if s['ground']: g.is_shadow_catcher = False; g.visible_camera = False
    px = render(sc, tmp).copy()
    if not s['ground']: return px
    for o in bpy.data.objects:
        if o.type == 'MESH' and o is not g: o.visible_camera = False
    g.is_shadow_catcher = True; g.visible_camera = True; sc.render.resolution_percentage = max(10, round(scale*40)); sc.cycles.samples = max(16, samples*2//3); sh = cv2.resize(render(sc, tmp).copy(), (px.shape[1], px.shape[0]), interpolation=cv2.INTER_CUBIC); sh = np.clip(sh, 0, 1); a = np.clip(px[..., 3:], 0, 1)
    if s.get('ortho'):   # seen straight down, the broad shadow fills the frame: drop its even part so that the backdrop keeps the common colour
        q = sh[..., 3]; lo = np.percentile(np.r_[q[0], q[-1], q[:, 0], q[:, -1]], 75); k = np.clip((q-lo)/(1-lo), 0, 1)/np.maximum(q, 1e-6); sh = sh*k[..., None]
    return np.dstack([px[..., :3]+(1-a)*sh[..., :3], a+(1-a)*sh[..., 3:]])
def composite(a, bg): return to_srgb(a[..., :3]+(1-np.clip(a[..., 3:], 0, 1))*np.array(bg[:3]))
def save(rgb, path):
    d = np.random.default_rng(0).uniform(-.5, .5, rgb.shape[:2]+(1,)); cv2.imwrite(path, np.clip(rgb[..., ::-1]*255+d*.7+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
def web(png, out, limit=248000):
    from PIL import Image
    im = Image.open(png).convert('RGB'); m = 1600; im.thumbnail((m, m), Image.LANCZOS)
    for q in (90, 86, 82, 78, 72, 66, 58):
        im.save(out+'.webp', quality=q, method=6)
        if os.path.getsize(out+'.webp') <= limit: break
    for q in (88, 84, 80, 75, 70, 62, 54):
        im.save(out+'.jpg', quality=q, optimize=True, progressive=True, subsampling=0 if q > 78 else 2)
        if os.path.getsize(out+'.jpg') <= limit: break
def index_update(out, name, entry):
    import fcntl
    with open(f'{out}/.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); f = f'{out}/index.json'; d = json.load(open(f)) if os.path.exists(f) else []; d = [e for e in d if e['file'] != entry['file']]+[entry]; order = {k: i for i, k in enumerate(SHOTS)}; d.sort(key=lambda e: order.get(e['file'][:-4], 999)); json.dump(d, open(f, 'w'), indent=1)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('names', nargs='*'); p.add_argument('--list', action='store_true'); p.add_argument('--missing', action='store_true'); p.add_argument('--captions', action='store_true'); p.add_argument('--scale', type=float, default=1.); p.add_argument('--samples', type=int, default=16); p.add_argument('--threads', type=int, default=2); p.add_argument('--out', default=f'{ROOT}/renders'); a = p.parse_args()
    if a.list: print('\n'.join(f'{k:34s}{v["title"]}' for k, v in SHOTS.items())); sys.exit()
    if a.captions:
        for e in json.load(open(f'{a.out}/index.json')):
            s = SHOTS.get(e['file'][:-4])
            if s and (e['title'], e['caption']) != (s['title'], s['caption']): index_update(a.out, e['file'][:-4], {**e, 'title': s['title'], 'caption': s['caption']}); print('caption updated:', e['file'])
        sys.exit()
    os.makedirs(a.out+'/web', exist_ok=True); names = a.names or list(SHOTS); tmp = tempfile.gettempdir() if a.out.startswith(ROOT) else a.out
    for n in names:
        if a.missing and os.path.exists(f'{a.out}/{n}.png'): continue
        t = time.time(); sc, s, objs = setup(n, a.scale, a.samples, a.threads); px = render_shot(sc, s, tmp, a.scale, a.samples); white = s.get('match') and not s.get('room'); bg = (1, 1, 1) if white else bb.srgb(BG); save(composite(px, bg), f'{a.out}/{n}.png')
        if white: save_a = np.dstack([to_srgb(px[..., :3]/np.maximum(px[..., 3:], 1e-4))[..., ::-1], px[..., 3]]); cv2.imwrite(f'{a.out}/{n}_alpha.png', (np.clip(save_a, 0, 1)*255+.5).astype(np.uint8))
        web(f'{a.out}/{n}.png', f'{a.out}/web/{n}'); c = sc.camera; e = dict(file=n+'.png', web=f'web/{n}.webp', web_jpg=f'web/{n}.jpg', title=s['title'], caption=s['caption'], finish=s['finish'], size=[px.shape[1], px.shape[0]], camera=dict(type=c.data.type.lower(), location_m=[round(q, 4) for q in c.matrix_world.translation], rotation_euler_deg=[round(math.degrees(q), 3) for q in c.matrix_world.to_euler()], lens_mm=round(c.data.lens, 2), sensor_mm=36, ortho_scale_m=round(c.data.ortho_scale, 4) if c.data.type == 'ORTHO' else None, azimuth_deg=s.get('az'), elevation_deg=s.get('el'), matched_photo=s.get('match')))
        if s.get('manual'): e['manual_key'] = s['manual']
        if s.get('labels'): e['labels'] = labels(sc, objs)
        index_update(a.out, n, e); print(n, round(time.time()-t, 1), 's', flush=True)
