"""Builds blender/chair_9p5.blend from chair_params / chair_cad (nothing about the geometry is hard-coded here).

  python src/blender_build.py            build and save the scene
Blender axes = CAD axes in metres: X right (front view), -Y front, Z up.
One object per wooden member, named by part ID (P01..P12) plus loose tenons H01_D1..D6. Object LOCAL axes: X = grain (long axis),
Y and Z = the cross section, origin = centre of the member without tenons. The wood shader is a solid (3D) texture in local
space, so grain direction, end grain on ends and grain inside mortises follow automatically and stay with a part when it moves.
Collections: Assembly, Seat alternative (hidden: P12_even, the even board of FRAMA's photographs, from chair_cad.build(seat='even')), Joinery (loose tenons;
tenon volumes J01a, J01b .. J14a, J14b as hidden markers, a = nearer to the outer face), Reference GLB (hidden), Jigs, Studio, Cameras.
Finish switch: the custom property 'finish' is only a label; use set_finish('red' | 'black' | 'natural') or swap the first material slot. In Blender
itself: Scripting tab, text 'Switch finish and seat', change the two words at the top, Run. All materials are stored in the file."""
import os, sys, math, json
os.environ.setdefault('OMP_NUM_THREADS', '2')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import numpy as np, bpy
from mathutils import Matrix, Vector
MM = .001
BLEND = f'{ROOT}/blender/chair_9p5.blend'
RED = 'Ash, painted red RAL 3020'
FINISHES = {'red': RED, 'black': 'Ash, black matte', 'natural': 'Ash, unfinished'}
WOOD_KEYS = ('grain_seed', 'pith_y', 'pith_z', 'stave_w', 'taper', 'wander')

# ------------------------------------------------------------------ geometry
def cad_basis(theta=None):
    """frame axes e, f, z and origin A in Blender axes (metres for A)"""
    import chair_params as cp
    d = cp.derived(theta); c = lambda v: Vector((v[0], -v[2], v[1])); return c(d['A'])*MM, c(d['E']), c(d['F']), c(d['Z'])
def local_frame(pid, theta=None):
    """frame -> matrix_world of the part (columns = grain axis X, section axes Y, Z; origin = member centre)"""
    import chair_params as cp
    A, E, F, Z = cad_basis(theta); m = cp.members(theta)
    if pid in m:
        b = m[pid]['box']; c = [sum(q)/2 for q in b]; ax = m[pid]['axis']; X, Y, Zl = {'e': (E, F, Z), 'f': (F, Z, E), 'z': (Z, E, F)}[ax]
    elif pid == 'P12':   # seat: grain runs along the horizontal underside, left to right
        d = cp.derived(theta, 'wedge'); l, r = d['seat_left'], d['seat_right']; c = [cp.S/2+cp.SPAN/2, (sum(l)+sum(r))/4, 0.]
        X = (E*cp.SPAN+F*(r[0]-l[0])).normalized(); Zl = Z.cross(X)*-1; Zl = X.cross(-Z); Y = -Z   # Y local = to the rear, Z local = up
        if Zl.dot(F) < 0: Y, Zl = -Y, -Zl
    else:                # loose tenon
        q = [d for d in cp.dominos(theta) if 'H01_'+d['id'] == pid][0]; c = [q['e_face']+q['into_seat']*(cp.DOM_SEAT-cp.DOM_RAIL)/2, q['f'], q['z']]; X, Y, Zl = E, F, Z
    o = A+(E*c[0]+F*c[1]+Z*c[2])*MM; M = Matrix.Identity(4)
    for i, v in enumerate((X, Y, Zl)): M.col[i][:3] = v
    M.col[3][:3] = o; assert abs(M.to_3x3().determinant()-1) < 1e-6; return M

def solid_to_mesh(shape, name, M, tol=.02, ang=.12):
    """tessellate one placed solid (mm, CAD axes) face by face; exact plane normals, analytic normals on fillets; welded, watertight"""
    from OCP.BRepMesh import BRepMesh_IncrementalMesh; from OCP.BRep import BRep_Tool; from OCP.TopLoc import TopLoc_Location
    from OCP.BRepGProp import BRepGProp_Face; from OCP.gp import gp_Pnt, gp_Vec; from OCP.TopAbs import TopAbs_REVERSED
    s = shape.copy().wrapped; BRepMesh_IncrementalMesh(s, tol, False, ang, False); import cadquery as cq; s = cq.Shape.cast(s)
    key, V, F, N = {}, [], [], []; Mi = M.inverted(); Mr = Mi.to_3x3()
    for f in s.Faces():
        loc = TopLoc_Location(); t = BRep_Tool.Triangulation_s(f.wrapped, loc); T = loc.Transformation(); plane = f.geomType() == 'PLANE'; g = BRepGProp_Face(f.wrapped); idx, nor = [], []
        pn = f.normalAt() if plane else None
        for i in range(1, t.NbNodes()+1):
            p = t.Node(i).Transformed(T); k = (round(p.X(), 4), round(p.Y(), 4), round(p.Z(), 4))
            if k not in key: key[k] = len(V); V.append(Mi @ Vector((p.X()*MM, p.Y()*MM, p.Z()*MM)))
            idx.append(key[k])
            if plane: n = Vector((pn.x, pn.y, pn.z))
            else:
                uv = t.UVNode(i); q, v = gp_Pnt(), gp_Vec(); g.Normal(uv.X(), uv.Y(), q, v); n = Vector((v.X(), v.Y(), v.Z())); n = n.normalized() if n.length > 1e-12 else None
            nor.append(n and (Mr @ n))
        rev = f.wrapped.Orientation() == TopAbs_REVERSED
        for i in range(1, t.NbTriangles()+1):
            a, b, c = (q-1 for q in t.Triangle(i).Get()); tri = (a, c, b) if rev else (a, b, c)
            if len({idx[q] for q in tri}) == 3: F.append([idx[q] for q in tri]); N += [nor[q] for q in tri]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    fn = [p.normal.copy() for p in me.polygons]
    N = [n if n is not None and n.dot(fn[i//3]) > .2 else fn[i//3] for i, n in enumerate(N)]
    me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set(N); return me

# ------------------------------------------------------------------ wood shader
class G:
    """tiny helper to write node graphs as expressions"""
    def __init__(s, tree): s.t = tree
    def n(s, typ, **kw):
        nd = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(nd, k, v)
        return nd
    def link(s, v, sock):
        if v is None: return
        if hasattr(v, 'is_output'): s.t.links.new(v, sock)
        else: sock.default_value = v
    def m(s, op, a, b=None, c=None, clamp=False):
        nd = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for q, i in zip((a, b, c), nd.inputs): s.link(q, i)
        return nd.outputs[0]
    def xyz(s, x, y, z):
        nd = s.n('ShaderNodeCombineXYZ'); [s.link(q, i) for q, i in zip((x, y, z), nd.inputs)]; return nd.outputs[0]
    def noise(s, vec, scale=1., detail=2., rough=.5): 
        nd = s.n('ShaderNodeTexNoise'); s.link(vec, nd.inputs['Vector']); nd.inputs['Scale'].default_value = scale; nd.inputs['Detail'].default_value = detail; nd.inputs['Roughness'].default_value = rough; return nd.outputs[0]
    def step(s, a, lo, hi, o0=0., o1=1.):
        nd = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); [s.link(q, nd.inputs[i]) for q, i in zip((a, lo, hi, o0, o1), ('Value', 'From Min', 'From Max', 'To Min', 'To Max'))]; return nd.outputs['Result']
    def white(s, a): nd = s.n('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); s.link(a, nd.inputs['W']); return nd.outputs['Value']
    def attr(s, name): return s.n('ShaderNodeAttribute', attribute_type='OBJECT', attribute_name=name).outputs['Fac']
    def mix(s, f, a, b):
        nd = s.n('ShaderNodeMix', data_type='RGBA'); s.link(f, nd.inputs[0]); s.link(a, nd.inputs[6]); s.link(b, nd.inputs[7]); return nd.outputs[2]

def wood_group():
    """node group 'Ash solid texture': input Ring width (mm), outputs Ring (0 earlywood .. 1 latewood), Pores (0..1), Tone, End grain, Height"""
    t = bpy.data.node_groups.new('Ash solid texture', 'ShaderNodeTree'); g = G(t)
    a = t.interface.new_socket('Ring width mm', in_out='INPUT', socket_type='NodeSocketFloat'); a.default_value = 2.6
    b = t.interface.new_socket('Pore amount', in_out='INPUT', socket_type='NodeSocketFloat'); b.default_value = 1.
    for o in ('Ring', 'Pores', 'Tone', 'End grain', 'Height'): t.interface.new_socket(o, in_out='OUTPUT', socket_type='NodeSocketFloat')
    gi, go = g.n('NodeGroupInput'), g.n('NodeGroupOutput'); m = g.m
    sep = g.n('ShaderNodeSeparateXYZ'); t.links.new(g.n('ShaderNodeTexCoord').outputs['Object'], sep.inputs[0])
    x, y, z = (m('MULTIPLY', q, 1000.) for q in sep.outputs)
    seed, py, pz, sw, taper, wand = (g.attr(q) for q in ('grain_seed', 'pith_y', 'pith_z', 'stave_w', 'taper', 'wander'))
    # glued-up panel: boards of width stave_w (0 = one piece); every board gets its own pith position and figure
    k = m('MULTIPLY', m('FLOOR', m('DIVIDE', m('ADD', y, 1000.), m('MAXIMUM', sw, 1.))), m('GREATER_THAN', sw, 1.)); rnd = g.white(m('ADD', m('MULTIPLY', seed, 17.3), k))
    mid = m('SUBTRACT', m('MULTIPLY', m('ADD', k, .5), sw), 1000.); yb = m('SUBTRACT', y, m('MULTIPLY', m('GREATER_THAN', sw, 1.), m('ADD', mid, m('MULTIPLY', m('SUBTRACT', rnd, .5), m('MULTIPLY', sw, .55))))); xl = m('ADD', x, 1000.); xs = m('ADD', m('ADD', x, m('MULTIPLY', seed, 731.)), m('MULTIPLY', rnd, 5000.))
    # slow wander of the pith along the board gives cathedrals on flat-sawn faces, straight lines on quarter-sawn ones
    w1 = m('MULTIPLY', m('SUBTRACT', g.noise(g.xyz(m('DIVIDE', xs, 260.), seed, m('MULTIPLY', rnd, 9.)), 1., 1.), .5), m('MULTIPLY', wand, 26.))
    w2 = m('MULTIPLY', m('SUBTRACT', g.noise(g.xyz(m('DIVIDE', xs, 130.), m('DIVIDE', yb, 30.), m('DIVIDE', z, 30.)), 1., 2.), .5), m('ADD', .6, m('MULTIPLY', wand, 2.6)))
    w3 = m('MULTIPLY', m('SUBTRACT', g.noise(g.xyz(m('DIVIDE', xs, 12.), m('DIVIDE', yb, 3.), m('DIVIDE', z, 3.)), 1., 1.), .5), .45)
    dy, dz = m('SUBTRACT', yb, m('ADD', py, w1)), m('ADD', m('SUBTRACT', z, pz), m('MULTIPLY', w1, .6))
    r = m('ADD', m('SQRT', m('ADD', m('MULTIPLY', dy, dy), m('MULTIPLY', dz, dz))), m('ADD', w2, m('ADD', w3, m('MULTIPLY', m('MULTIPLY', xl, taper), m('SUBTRACT', m('MULTIPLY', m('GREATER_THAN', rnd, .5), 2.), 1.)))))
    ph = m('DIVIDE', r, gi.outputs[0]); ph = m('ADD', ph, m('MULTIPLY', g.noise(g.xyz(m('DIVIDE', r, 14.), rnd, seed), 1., 2.), 4.)); fr = m('FRACT', ph); ringid = m('FLOOR', ph)
    ring = m('MULTIPLY', g.step(fr, .04, .36), m('SUBTRACT', 1., g.step(fr, .95, 1.)))
    # vessels: long thin tubes along x, dense and wide in the earlywood, sparse in the latewood
    def tubes(dia, length, dens, off):
        v = g.n('ShaderNodeTexVoronoi'); g.link(g.xyz(m('ADD', m('DIVIDE', xs, length), off), m('DIVIDE', yb, dia), m('DIVIDE', z, dia)), v.inputs['Vector']); v.inputs['Scale'].default_value = 1.
        return m('SUBTRACT', 1., g.step(v.outputs['Distance'], dens*.55, dens))
    big = m('MULTIPLY', tubes(.46, 26., .62, 0.), m('SUBTRACT', 1., g.step(ring, .10, .75))); small = m('MULTIPLY', tubes(.5, 9., .17, 50.), .4)
    pores = m('MULTIPLY', m('MAXIMUM', big, small), gi.outputs[1], clamp=True)
    tone = m('ADD', m('MULTIPLY', g.white(m('ADD', ringid, m('MULTIPLY', rnd, 91.))), .55), m('MULTIPLY', g.noise(g.xyz(m('DIVIDE', xs, 45.), m('DIVIDE', yb, 1.2), m('DIVIDE', z, 1.2)), 1., 2.), .45))
    ge = g.n('ShaderNodeNewGeometry'); vt = g.n('ShaderNodeVectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT'); t.links.new(ge.outputs['True Normal'], vt.inputs[0]); sn = g.n('ShaderNodeSeparateXYZ'); t.links.new(vt.outputs[0], sn.inputs[0])
    end = g.step(m('ABSOLUTE', sn.outputs[0]), .75, .97)
    h = m('SUBTRACT', m('MULTIPLY', ring, .05), pores)
    for q, nme in zip((ring, pores, tone, end, h), ('Ring', 'Pores', 'Tone', 'End grain', 'Height')): t.links.new(q, go.inputs[nme])
    return t

def srgb(h): c = [int(h[i:i+2], 16)/255 for i in (1, 3, 5)]; return tuple(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.,)
def wood_material(name, early, late, pore, end, rough, rough_pore, spec, bump, ringw=2.6):
    mt = bpy.data.materials.new(name); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); g = G(t); w = g.n('ShaderNodeGroup'); w.node_tree = bpy.data.node_groups.get('Ash solid texture') or wood_group(); w.inputs[0].default_value = ringw; o = w.outputs; m = g.m; w.label = 'Ash solid texture (local X = grain)'
    base = g.mix(o['Ring'], early, late); base = g.mix(m('MULTIPLY', o['Tone'], .22), base, tuple(c*.72 for c in base_mix(early, late))+(1.,)); base = g.mix(m('MULTIPLY', o['Pores'], .85), base, pore); base = g.mix(m('MULTIPLY', o['End grain'], .42), base, end)
    b = g.n('ShaderNodeBsdfPrincipled'); g.link(base, b.inputs['Base Color']); g.link(m('ADD', g.step(o['Pores'], 0., 1., rough, rough_pore), m('ADD', m('MULTIPLY', o['End grain'], .12), m('MULTIPLY', o['Ring'], -.04))), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = spec
    bp = g.n('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.; bp.inputs['Distance'].default_value = bump*MM; g.link(o['Height'], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    out = g.n('ShaderNodeOutputMaterial'); t.links.new(b.outputs[0], out.inputs[0]); mt.diffuse_color = base_mix(early, late)+(1.,); b.name = 'Finish'; bp.name = 'Pore relief'
    for i, nd in enumerate(t.nodes): nd.location = (220*(i % 6)-700, -260*(i//6))
    mt.use_fake_user = True; return mt
def paint(hexcode, name=None, light=1.16):
    """thin opaque film on ash: colour nearly even, pores a little darker and rougher, shallow relief.
    light: the studio light is set for the black chair and is a little dim for colours, 1.0 = the plain colour (exported 3D files)"""
    c = srgb(hexcode); f = lambda k: tuple(v*k*light/1.16 for v in c[:3])+(1.,)
    return wood_material(name or 'Paint '+hexcode, f(1.18), f(1.14), f(.72), f(1.06), .50, .68, .20, .055)
def red():
    """RAL 3020 (chair_params.FINISH); the hex value is RAL's own screen colour from research/colours.json"""
    import chair_params as cp; q = [c for c in json.load(open(f'{ROOT}/research/colours.json'))['colours'] if c['code'] == cp.FINISH['code']][0]; return q['hex']
def base_mix(a, b): return tuple((p+q)/2 for p, q in zip(a[:3], b[:3]))
def materials():
    k = lambda v, tint=(1., 1., 1.02): tuple(v*c for c in tint)+(1.,)
    M = dict(black=wood_material('Ash, black matte', k(.0066), k(.0080), k(.0028), k(.0035), .40, .78, .34, .09),
             natural=wood_material('Ash, unfinished', srgb('#CDB794'), srgb('#DBCDB3'), srgb('#8F7450'), srgb('#A88C64'), .62, .8, .25, .05),
             red=paint(red(), RED),
             beech=wood_material('Beech, loose tenon', srgb('#B98A5E'), srgb('#AF7E54'), srgb('#8E6340'), srgb('#93683F'), .6, .7, .3, .02, 1.6))
    for n, c in (('Jig, birch plywood', '#C9B596'), ('Reference grey', '#8A8F94')):
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = srgb(c); b.inputs['Roughness'].default_value = .7; m.use_fake_user = True
    return M

# ------------------------------------------------------------------ scene
def coll(name, hide=False, parent=None):
    c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c); c.hide_render = hide; c.hide_viewport = hide; return c
def other_seat():
    """the seat form that is not chair_params.SEAT_FORM"""
    import chair_params as cp; return {'wedge': 'even', 'even': 'wedge'}[cp.SEAT_FORM]
def set_finish(kind, objs=None):
    mt = FINISHES[kind]
    for o in objs or [*bpy.data.collections['Assembly'].objects, *bpy.data.collections['Seat alternative'].objects]:
        if o.name.startswith('P'): o.material_slots[0].material = bpy.data.materials[mt]; o['finish'] = kind
SWITCH = """# Choose finish and seat, then press Run (the triangle above).
FINISH = 'red'      # 'red' (RAL 3020, open pores) | 'black' (black stain and clear lacquer, the original look) | 'natural' (bare ash)
SEAT = %r      # 'wedge' (FRAMA's 3D file, 29.5 mm left, 34.75 mm right) | 'even' (even board, 29.5 mm; the photographs show an even one of about 28 mm)
import bpy
mat = bpy.data.materials[%r[FINISH]]
alt = bpy.data.collections['Seat alternative'].objects[0]
for o in list(bpy.data.collections['Assembly'].objects) + [alt]:
    if o.name.startswith('P'):
        o.material_slots[0].material = mat
        o['finish'] = FINISH
c = bpy.data.collections['Seat alternative']
c.hide_viewport = c.hide_render = SEAT == %r
p = bpy.data.objects['P12']
p.hide_viewport = p.hide_render = not c.hide_render
"""
def add_wood(o, i, pith=None, stave=0., taper=.004, wander=.12):
    """grain figure. pith = position of the tree centre in the section (mm): far away at about 45 degrees gives straight lines on all four
    faces (legs, rails); below a wide board it gives flat-sawn, arched figure. taper = ring radius change per mm of length (number of arches),
    wander = waviness 0..1, stave_w = board width in a glued-up panel (0 = one piece)."""
    rng = np.random.default_rng(100+i); a = math.radians(45+90*rng.integers(0, 4)+rng.uniform(-14, 14)); d = rng.uniform(110, 190); py, pz = pith or (d*math.cos(a), d*math.sin(a))
    o['grain_seed'], o['pith_y'], o['pith_z'], o['stave_w'], o['taper'], o['wander'] = float(i)+.37, float(py), float(pz), float(stave), float(taper), float(wander)
def joint_faces(o, pid, theta=None, seat=None):
    """polygons that belong to a tenon or to the inside of a mortise (glue faces): material slot 1 = bare ash, never stained"""
    import chair_params as cp
    A, E, F, Z = cad_basis(theta); m = cp.members(theta); d = cp.derived(theta, seat); out = 0; sl = (d['seat_right'][0]-d['seat_left'][0])/cp.SPAN; st = (d['seat_right'][1]-d['seat_left'][1])/cp.SPAN; ax = m[pid]['axis'] if pid in m else None
    for p in o.data.polygons:
        q = (o.matrix_world @ p.center-A)/MM; q = [q.dot(E), q.dot(F), q.dot(Z)]
        if pid in m:
            g = [min(v-b[0], b[1]-v) for v, b in zip(q, m[pid]['box'])]; hit = min(g) > 1.05 or g['efz'.index(ax)] < -.02
        else:
            e = q[0]-cp.S/2; D = cp.SPAN/2-cp.SEAT_GAP; hit = min(e, cp.SPAN-e, q[1]-d['seat_left'][0]-sl*e, d['seat_left'][1]+st*e-q[1], D-abs(q[2])) > .85
        if hit: p.material_index = 1; out += 1
    return out
def build_scene(theta=None):
    import chair_params as cp, chair_cad as cc
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.unit_settings.system = 'METRIC'; sc.unit_settings.length_unit = 'MILLIMETERS'
    M = materials(); A, JN = coll('Assembly'), coll('Joinery'); mk = coll('Tenon markers', True, JN); names = {k: v['name'] for k, v in cp.members(theta).items()}; names['P12'] = 'Seat'
    parts = cc.build(theta)
    for i, (pid, w) in enumerate(parts.items()):
        L = local_frame(pid, theta); me = solid_to_mesh(cc.in_cad(w, theta), pid, L); o = bpy.data.objects.new(pid, me); o.matrix_world = L; dom = pid.startswith('H01'); (JN if dom else A).objects.link(o)
        me.materials.append(M['beech' if dom else 'black']); o['part'] = 'Loose tenon, beech' if dom else names[pid]
        if pid == 'P12': add_wood(o, i, (0., -62.), 118., .075, .55)     # 3 wide flat-sawn boards, arched figure on top, grain left to right; SEAT_GAP 1.5 mm
        else: add_wood(o, i)
        if not dom: me.materials.append(M['natural']); o['joint_faces'] = joint_faces(o, pid, theta)
        me.update()
    # OPEN QUESTION TO THE CLIENT (29 Dec 2026): P12 follows chair_params.SEAT_FORM, the other seat form is a hidden alternative (P12_even).
    # It has the local axes of P12, so the top face shows exactly the same figure and only the shape differs
    alt = other_seat(); SA = coll('Seat alternative', True); L = local_frame('P12', theta); me = solid_to_mesh(cc.in_cad(cc.build(theta, seat=alt)['P12'], theta), 'P12_'+alt, L); o = bpy.data.objects.new('P12_'+alt, me); o.matrix_world = L; SA.objects.link(o)
    me.materials.append(M['black']); me.materials.append(M['natural']); o['part'] = f'Seat, {alt} form (alternative)'; [o.__setitem__(k, bpy.data.objects['P12'][k]) for k in WOOD_KEYS]; o['joint_faces'] = joint_faces(o, 'P12', theta, alt); me.update()
    tx = bpy.data.texts.new('Switch finish and seat'); tx.write(SWITCH % (cp.SEAT_FORM, FINISHES, cp.SEAT_FORM))
    F = cc.frame_to_cad(theta)
    for j in cp.joints(theta):
        for q, w in zip('ab', cc.tenon_solids(j)):      # twin tenon: a = the one nearer to the outer face, b = the inner one
            s = w.val().moved(F); L = local_frame(j['rail'], theta); me = solid_to_mesh(s, j['id']+q, L); o = bpy.data.objects.new(f"{j['id']}{q}_{j['rail']}_into_{j['post']}", me); o.matrix_world = L; mk.objects.link(o); me.materials.append(bpy.data.materials['Reference grey'])
    coll('Jigs', True); coll('Studio'); coll('Cameras'); sc.collection.children['Studio'].hide_viewport = False
    sc['theta_deg'] = cp.derived(theta)['theta_deg']; sc['source'] = 'src/blender_build.py from src/chair_params.py and src/chair_cad.py'; return sc
def studio(sc):
    """default editable studio so the .blend opens ready to render: soft key left, big top light, fill, world, ground shadow catcher, hero camera"""
    S = bpy.data.collections['Studio']; w = bpy.data.worlds.new('Studio world'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = srgb('#ECEAE4'); bg.inputs[1].default_value = .48
    def area(name, loc, size, power, target=(0, 0, .4), col=(1, 1, 1)):
        l = bpy.data.lights.new(name, 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.energy = power; l.color = col; o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); S.objects.link(o); return o
    area('Light key', (-2.2, -1.6, 2.3), (1.6, 1.6), 52); area('Light top', (.2, .6, 2.9), (2.6, 2.0), 38); area('Light rim', (2.3, 1.8, 1.5), (1.2, 2.0), 26)
    me = bpy.data.meshes.new('Ground'); me.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('Ground', me); S.objects.link(g); g.is_shadow_catcher = True
    m = bpy.data.materials.new('Ground, warm grey'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = srgb('#ECEAE4'); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1.; me.materials.append(m)
    c = bpy.data.cameras.new('Hero'); o = bpy.data.objects.new('Hero', c); bpy.data.collections['Cameras'].objects.link(o); c.lens = 85; look_at(o, (-1.55, -2.75, 1.25), (0, 0, .39)); sc.camera = o
def look_at(o, loc, target, roll=0.): o.location = loc; o.rotation_euler = ((Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); return o
def render_settings(sc, w=1600, h=1600, samples=96, threads=2):
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.threads_mode = 'FIXED'; r.threads = threads; r.film_transparent = True; r.use_persistent_data = True
    c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.glossy_bounces = 3; c.transmission_bounces = 2; c.caustics_reflective = c.caustics_refractive = False; c.filter_width = 1.2
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0; sc.view_settings.gamma = 1
def photo_cameras():
    """the calibrated product-photo cameras, each with its photo as camera background"""
    f = f'{ROOT}/analysis/overlay_cameras.json'
    if not os.path.exists(f): print('no analysis/overlay_cameras.json yet: photo cameras skipped (run blender_camfit.py)'); return
    import blender_render as br; J = json.load(open(f)); V = {k: v['cam'] for k, v in J['cases']['MODEL_PINHOLE'].items()}
    if 'frama_2' in J: V['frama_2'] = J['frama_2']['cam']
    for n, v in sorted(V.items()):
        c = bpy.data.cameras.new('Photo '+n); o = bpy.data.objects.new('Photo '+n, c); bpy.data.collections['Cameras'].objects.link(o); br.set_camera(o, None, v); p = [q for q in (f'{ROOT}/reference/photos/{n}.png', f'{ROOT}/reference/photos/{n}.jpg') if os.path.exists(q)]; o['render_size_px'] = '2000 x 1600'
        if p: b = c.background_images.new(); b.image = bpy.data.images.load(p[0]); b.alpha = .5; b.display_depth = 'BACK'; c.show_background_images = True
def verify(sc):
    """bounds, watertightness and volume of every mesh against the B-rep"""
    import chair_cad as cc; bpy.context.view_layer.update(); import bmesh; bad = []; tot = 0
    for pid, w in [*cc.build().items(), ('P12_'+other_seat(), cc.build(seat=other_seat())['P12'])]:
        o = bpy.data.objects[pid]; s = cc.in_cad(w); bb = s.BoundingBox(); P = np.array([o.matrix_world @ v.co for v in o.data.vertices])*1000; a = np.r_[P.min(0), P.max(0)]; b = np.array([bb.xmin, bb.ymin, bb.zmin, bb.xmax, bb.ymax, bb.zmax])
        bm = bmesh.new(); bm.from_mesh(o.data); vol = bm.calc_volume()*1e9; nm = sum(1 for e in bm.edges if len(e.link_faces) != 2); bm.free(); dv = abs(vol-s.Volume())/s.Volume(); tot += vol*(not pid.startswith('P12_'))
        if np.abs(a-b).max() > .05 or nm or dv > 1e-3 or not o.name == pid: bad.append((pid, float(np.abs(a-b).max()), nm, dv))
    print('mesh check:', 'all parts watertight, bounds within 0.05 mm and volume within 0.1 % of the B-rep' if not bad else bad, '| total volume %.0f cm3' % (tot/1000)); return bad

if __name__ == '__main__':
    import time; t = time.time(); sc = build_scene(); studio(sc); render_settings(sc); photo_cameras(); verify(sc)
    print({c.name: len(c.objects) for c in bpy.data.collections}); print('faces', sum(len(o.data.polygons) for o in bpy.data.collections['Assembly'].objects))
    os.makedirs(f'{ROOT}/blender', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True); print('saved blender/chair_9p5.blend', round(time.time()-t, 1), 's')
