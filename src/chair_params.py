"""SINGLE SOURCE OF TRUTH for the 9.5 deg chair reconstruction. Units mm, degrees.

Frame coordinates (e, f, z): the whole chair is axis-aligned here.
  e = along the left-right rails, + towards the viewer's right (front view)
  f = along the legs, + up
  z = depth, + towards the FRONT
World coordinates (GLB convention): X right, Y up, Z front.  World = A + e*E + f*F + z*Z.
CAD/STEP coordinates (Z up): Xc = X, Yc = -Z (front is -Y), Zc = Y.
"left/right" always means as seen from the FRONT of the chair (the lean side, right, is the sitter's LEFT)."""
import math
THETA = 10.0          # lean, measured in the manufacturer's GLB (10.000). Product name says 9.5. CONFIRMED BY THE CLIENT: 10.0
S = 30.0              # member section
SPAN = 340.0          # clear length of every rail and stretcher, shoulder to shoulder
H_POST = 800.0        # rear posts (long-edge nominal length; foot end is bevel-cut 10 deg parallel to the floor)
H_LEG = 445.0         # front legs (long-edge nominal length; foot end is bevel-cut 10 deg parallel to the floor)
STR_C = 280.0         # stretcher centre, measured along its own leg from the foot datum (long edge, X = 0)
A_X = -257.312        # world X of left post axis at foot end (GLB placement)
FLAT_FEET = True      # cut all four foot ends parallel to the floor (10 deg bevel) so the chair bears flat and accepts felt pads

# ---- concealed joinery, version 3: LOOSE TWIN TENONS + SLOW-SET STRUCTURAL TOUGHENED EPOXY ----
# Every frame joint has twin blind mortises cut into BOTH the post face and the square rail end, joined by two
# milled ash loose tenons (H02..H07) bonded with slow-set toughened structural epoxy (45-60 min open time, gap-filling).
# Eliminates unmachinable 4.1/6.1 mm end-grain slots, PVAc open-time skinning, wood-swelling seizure, and +/-0.03 mm tolerances.
#   T mortise width, PITCH centre distance of the pair, TH mortise height, LO distance from the lower rail face,
#   L embedment into post, D post mortise depth, LR embedment into rail, DR rail mortise depth,
#   OFF shift of the pair towards the OUTER face of the chair, part loose tenon part ID.
L_RAIL, D_RAIL = 25.0, 27.0    # loose tenon embedment and mortise depth into every rail end (2.0 mm bottom glue pocket)
JOINT_TYPES = {
 'A':  dict(T=6.0, PITCH=12.0, TH=26.0, LO=2.0, L=23.0, D=25.0, LR=L_RAIL, DR=D_RAIL, OFF=0.0, open_end=False, part='H02'),
 'B':  dict(T=6.0, PITCH=12.0, TH=20.0, LO=3.0, L=23.0, D=25.0, LR=L_RAIL, DR=D_RAIL, OFF=0.0, open_end=True,  part='H03'),
 'CA': dict(T=5.0, PITCH=9.0,  TH=26.0, LO=2.0, L=23.0, D=25.0, LR=L_RAIL, DR=D_RAIL, OFF=2.0, open_end=False, part='H04'),
 'CB': dict(T=5.0, PITCH=9.0,  TH=20.0, LO=3.0, L=23.0, D=25.0, LR=L_RAIL, DR=D_RAIL, OFF=2.0, open_end=True,  part='H05'),
 'KA': dict(T=6.0, PITCH=12.0, TH=26.0, LO=2.0, L=9.0,  D=10.0, LR=L_RAIL, DR=D_RAIL, OFF=0.0, open_end=False, part='H06'),
 'KB': dict(T=6.0, PITCH=12.0, TH=20.0, LO=3.0, L=9.0,  D=10.0, LR=L_RAIL, DR=D_RAIL, OFF=0.0, open_end=True,  part='H07'),
}
# joint table: rail end -> (post, joint type). At a shared corner the long pair goes to the more heavily loaded rail.
JOINT_TABLE = {
 'P05': (('P03', 'CB'), ('P04', 'A')),
 'P06': (('P01', 'KA'), ('P02', 'A')),
 'P07': (('P01', 'B'),  ('P02', 'A')),
 'P08': (('P01', 'CA'), ('P03', 'KB')),
 'P09': (('P02', 'A'),  ('P04', 'B')),
 'P10': (('P01', 'A'),  ('P03', 'A')),
 'P11': (('P02', 'A'),  ('P04', 'A')),
}   # first entry = left end (e rails) or REAR end (z rails); second = right end or FRONT end
FIT_T, FIT_H = 0.20, 0.60   # total clearance of each loose tenon: 0.20 mm thickness (0.10/cheek for toughened epoxy), 0.60 mm height (clears +4% MC cross-grain swell)
ARRIS = 1.0           # radius on visible long arrises and member ends; it stops at every joint line

# seat & wood movement (sized for 14% MC / ~75% RH summer humidity without jamming)
SEAT_GAP = 3.5        # movement gap front and rear AT 9 % WOOD MOISTURE (European ash) / ~7 % (American white ash).
SEAT_FORM = 'wedge'   # 'wedge': as in the manufacturer's 3D file, 29.5 mm at the left end, 34.75 mm at the right, underside level (default)
                      # 'even': parallel board as on FRAMA's photographs, here 29.5 mm, flush with both rails
                      # Only part P12 changes. The slots in P08 and P09 are the same for both.
SEAT_CUT = 'flat'     # CLIENT DECISION: flat-sawn boards with arched (cathedral) figure on top, grain left to right
SEAT_MC = 9.0         # wood moisture (%) at which the default CAD seat is cut to depth
K_T, K_R = 0.0038, 0.0021                 # European ash: movement per 1 % moisture, tangential / radial (research/04_joinery.md)
# American white ash moves less (USDA Wood Handbook chapter 13, dimensional change coefficients)
MOVE = {'European ash': (0.0038, 0.0021), 'American white ash': (0.00274, 0.00169)}
MC_MAX, MC_MIN, GAP_MIN = 14.0, 6.9, 0.3  # ~75 % humid summer and 35 % dry winter indoor humidity; minimum gap remaining at MC_MAX
def seat_gap_at(mc, cut=None, species='European ash'):
    """gap per side to leave when the seat is cut at moisture mc, so that GAP_MIN remains at MC_MAX (14 % MC / ~75 % RH).
    SEAT_GAP = 3.5 is right for European ash at 9 % and for American white ash at ~7 %."""
    t, r = MOVE[species]; k = (t if (cut or SEAT_CUT) == 'flat' else r)*SPAN/2
    return GAP_MIN + (MC_MAX - mc)*k

# finish: bright red, open pores. The original is black stain with clear lacquer.
FINISH = dict(code='RAL 3020', name='Traffic red', de='Verkehrsrot', how='opaque satin, open pores (grain texture stays visible), thin clear satin coat')
DOM_T, DOM_W, DOM_L = 8.0, 22.0, 40.0     # beech loose tenon (Domino 8x40 format; DF 500 users trim to 38.5 mm for 15+25 mm preset depths)
DOM_RAIL, DOM_SEAT = 15.0, 25.0           # nominal embedment (matches Festool DF 500 15 mm and 25 mm presets; CNC cuts 16 and 26 mm)
DOM_Z = (-115.0, 0.0, 115.0)              # centre one glued both sides, outer ones glued in the seat and DRY in elongated rail slots
DOM_SLOT_EXTRA = 8.0                      # elongation of the outer slots in the side RAILS (30 mm total -> +/-4 mm travel up to 14 % MC)
DOM_SLIDE_T_CLEAR = 0.30                  # extra thickness clearance on the 4 dry sliding rail slots (8.30 mm) so beech Dominos never bind in humid air
DOM_DOWN = 15.0                           # loose tenon centre below the seat top arris (= rail centre)


def derived(theta=None, seat=None):
    t = math.radians(THETA if theta is None else theta); pitch = SPAN + S
    h = pitch * math.tan(t)
    # With FLAT_FEET, each foot bottom sits on Y_world = 0 along f_foot(e) = f0 + (e - e_left)*tan(t), requiring A_y = -(S/2)*sin(t).
    ay = (-S/2 if FLAT_FEET else S/2) * math.sin(t)
    d = dict(theta_deg=math.degrees(t), pitch=pitch, h=h, A=(A_X, ay, 0.0),
             E=(math.cos(t), -math.sin(t), 0.0), F=(math.sin(t), math.cos(t), 0.0), Z=(0.0, 0.0, 1.0),
             foot_bevel=S*math.tan(t) if FLAT_FEET else 0.0,
             foot_flat=S/math.cos(t) if FLAT_FEET else 0.0)
    d['seat_left'] = (H_LEG - S, H_LEG); d['seat_right'] = (H_LEG - S + (h if (seat or SEAT_FORM) == 'even' else SPAN*math.tan(t)), H_LEG + h)
    d['seat_top_vs_rail_deg'] = math.degrees(math.atan2(h, SPAN)); d['seat_top_vs_floor_deg'] = d['seat_top_vs_rail_deg'] - d['theta_deg']
    return d


def members(theta=None):
    """id -> dict(name, box=((e0,e1),(f0,f1),(z0,z1)) in frame coords, axis)"""
    h = derived(theta)['h']; s = S/2; P = SPAN + S; D = SPAN/2; zf, zr = (D, D+S), (-D-S, -D); L, Rr = (-s, s), (P-s, P+s); I = (s, P-s)
    sr = (H_LEG-S, H_LEG); st = (STR_C-s, STR_C+s); up = lambda r: (r[0]+h, r[1]+h)
    return {
     'P01': dict(name='Rear post, left',        axis='f', box=(L,  (0, H_POST),    zr)),
     'P02': dict(name='Rear post, right',       axis='f', box=(Rr, up((0, H_POST)), zr)),
     'P03': dict(name='Front leg, left',        axis='f', box=(L,  (0, H_LEG),     zf)),
     'P04': dict(name='Front leg, right',       axis='f', box=(Rr, up((0, H_LEG)),  zf)),
     'P05': dict(name='Front seat rail',        axis='e', box=(I, sr, zf)),
     'P06': dict(name='Rear seat rail',         axis='e', box=(I, sr, zr)),
     'P07': dict(name='Top back rail',          axis='e', box=(I, (H_POST-S, H_POST), zr)),
     'P08': dict(name='Seat side rail, left',   axis='z', box=(L,  sr,     (-D, D))),
     'P09': dict(name='Seat side rail, right',  axis='z', box=(Rr, up(sr), (-D, D))),
     'P10': dict(name='Low stretcher, left',    axis='z', box=(L,  st,     (-D, D))),
     'P11': dict(name='Low stretcher, right',   axis='z', box=(Rr, up(st), (-D, D))),
    }


def joints(theta=None):
    """Every blind loose twin mortise-and-tenon joint.
    tenons: TWO boxes spanning from post embedment (-L) into rail embedment (+LR) in frame coords (nominal, no clearance).
    mortises: TWO boxes in the post (depth D).  rail_mortises: TWO boxes in the rail end (depth DR).
    The first box of each pair ('a') always lies nearer to the outer face of the chair."""
    m = members(theta); J = []; n = 1
    for rail, ends in JOINT_TABLE.items():
        b = m[rail]['box']; ax = m[rail]['axis']; k = 0 if ax == 'e' else 2; o = 2 - k
        mid = sum(b[o])/2; out = (1 if mid > 0 else -1) if ax == 'e' else (-1 if mid < S else 1)          # direction of the outer face
        for side, (post, typ) in zip((-1, 1), ends):
            t = JOINT_TYPES[typ]; f0 = b[1][0] + t['LO']; fr = (f0, f0 + t['TH']); x = b[k][0] if side < 0 else b[k][1]
            def boxes(q_post, q_rail=0.0):
                r = []
                for s in (1, -1):
                    c = mid + out*(t['OFF'] + s*t['PITCH']/2); w = (c - t['T']/2, c + t['T']/2)
                    lo = (x - q_post, x + q_rail) if side < 0 else (x - q_rail, x + q_post)
                    r.append((lo, fr, w) if k == 0 else (w, fr, lo))
                return r
            J.append(dict(id=f'J{n:02d}', rail=rail, post=post, dir=ax, side=side, type=typ, cls='full' if t['L'] > 15 else 'short', open_end=t['open_end'],
                          TH=t['TH'], LO=t['LO'], T=t['T'], pitch=t['PITCH'], off=t['OFF'],
                          tenons=boxes(t['L'], t['LR']), mortises=boxes(t['D'], 0.0), rail_mortises=boxes(0.0, t['DR']),
                          post_tenons=boxes(t['L'], 0.0),
                          length=t['L'], mdepth=t['D'], lr=t['LR'], rmdepth=t['DR'], loose_len=t['L']+t['LR'], loose_part=t['part'])); n += 1
    return J


def loose_tenon_types(theta=None):
    """Map of loose frame tenon part IDs (H02..H07) -> dimensions, quantities and joints."""
    J = joints(theta); out = {}
    for typ, t in JOINT_TYPES.items():
        pid = t['part']; js = [j['id'] for j in J if j['type'] == typ]
        out[pid] = dict(id=pid, type=typ, T=round(t['T']-FIT_T, 3), H=round(t['TH']-FIT_H, 3), L=round(t['L']+t['LR'], 3),
                        T_nom=t['T'], H_nom=t['TH'], L_post=t['L'], L_rail=t['LR'], qty=2*len(js), joints=js,
                        name_en=f"Loose twin tenon, type {typ}", name_de=f"Loser Doppelzapfen, Typ {typ}")
    return out


def dominos(theta=None):
    d = derived(theta); out = []
    for k, (rail, e, sgn, top) in enumerate((('P08', S/2, 1, d['seat_left'][1]), ('P09', S/2+SPAN, -1, d['seat_right'][1]))):
        for i, z in enumerate(DOM_Z):
            out.append(dict(id=f'D{k*3+i+1}', rail=rail, e_face=e, into_seat=sgn, f=top-DOM_DOWN, z=z, glued=(z == 0)))
    return out


def to_world(p, theta=None):
    d = derived(theta); e, f, z = p
    return tuple(d['A'][i] + e*d['E'][i] + f*d['F'][i] + z*d['Z'][i] for i in range(3))


if __name__ == '__main__':
    import json; print(json.dumps(derived(), indent=1))
    for k, v in members().items(): print(k, v)
    for k, v in loose_tenon_types().items(): print(k, v)
    for j in joints(): print(j['id'], j['rail'], '->', j['post'], j['type'], j['loose_part'], j['tenons'])
