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
H_POST = 800.0        # rear posts
H_LEG = 445.0         # front legs
STR_C = 280.0         # stretcher centre, measured along its own leg
A_X = -257.312        # world X of left post axis at foot end (GLB placement)
# ---- concealed joinery, version 2 (OUR design, not visible in the GLB) ----
# Every frame joint is a blind TWIN mortise and tenon: two thin tenons side by side, ends rounded, nothing visible outside.
# Version 1 had one 10 mm tenon per joint. Two tenons double the glued cheek area; reasons and numbers: docs/engineering/joints.md
#   T thickness of one tenon, PITCH centre distance of the pair, TH height, LO distance from the lower rail face, L length, D mortise depth
#   OFF: centre of the pair shifted towards the OUTER face of the chair
JOINT_TYPES = {
 'A':  dict(T=6.0, PITCH=12.0, TH=26.0, LO=2.0, L=23.0, D=24.0, OFF=0.0, open_end=False),   # post continues past the joint
 'B':  dict(T=6.0, PITCH=12.0, TH=20.0, LO=3.0, L=23.0, D=24.0, OFF=0.0, open_end=True),    # flush with the open end of a leg or post, 7 mm of wood above
 'CA': dict(T=5.0, PITCH=9.0,  TH=26.0, LO=2.0, L=23.0, D=24.0, OFF=2.0, open_end=False),   # shared corner, long pair, post continues
 'CB': dict(T=5.0, PITCH=9.0,  TH=20.0, LO=3.0, L=23.0, D=24.0, OFF=2.0, open_end=True),    # shared corner, long pair, open leg end
 'KA': dict(T=6.0, PITCH=12.0, TH=26.0, LO=2.0, L=9.0,  D=10.0, OFF=0.0, open_end=False),   # shared corner, short pair that stops in front of the long pair
 'KB': dict(T=6.0, PITCH=12.0, TH=20.0, LO=3.0, L=9.0,  D=10.0, OFF=0.0, open_end=True),
}
# joint table: rail end -> (post, joint type).  At a shared corner the long pair goes to the more heavily loaded rail.
JOINT_TABLE = {
 'P05': (('P03', 'CB'), ('P04', 'A')),
 'P06': (('P01', 'KA'), ('P02', 'A')),
 'P07': (('P01', 'B'),  ('P02', 'A')),
 'P08': (('P01', 'CA'), ('P03', 'KB')),
 'P09': (('P02', 'A'),  ('P04', 'B')),
 'P10': (('P01', 'A'),  ('P03', 'A')),
 'P11': (('P02', 'A'),  ('P04', 'A')),
}   # first entry = left end (e rails) or REAR end (z rails); second = right end or FRONT end
FIT_T, FIT_H = 0.10, 0.20   # total clearance of each tenon: thickness, height (tenon is made undersize)
ARRIS = 1.0           # radius on visible long arrises and member ends (inferred from photographs); it stops at every joint line
# seat
SEAT_GAP = 1.5        # movement gap front and rear AT 9 % WOOD MOISTURE. The GLB shows no gap.
SEAT_FORM = 'wedge'   # 'wedge': as in the manufacturer's 3D file, 29.5 mm at the left end, 34.75 mm at the right, underside level (default)
                      # 'even': parallel board as on FRAMA's photographs (measured about 28 mm), here 29.5 mm, flush with both rails
                      # Only part P12 changes. The slots in P08 and P09 are the same for both.  OPEN QUESTION TO THE CLIENT (29 Dec 2026)
SEAT_CUT = 'flat'     # CLIENT DECISION: flat-sawn boards with arched (cathedral) figure on top, grain left to right
SEAT_MC = 9.0         # wood moisture (%) at which the seat is cut to depth
K_T, K_R = 0.0038, 0.0021                 # European ash: movement per 1 % moisture, tangential / radial (research/04_joinery.md)
# American white ash moves less (USDA Wood Handbook chapter 13, dimensional change coefficients)
MOVE = {'European ash': (0.0038, 0.0021), 'American white ash': (0.00274, 0.00169)}
MC_MAX, MC_MIN, GAP_MIN = 11.0, 6.9, 0.2  # 60 % and 35 % room humidity; gap that must remain at MC_MAX
def seat_gap_at(mc, cut=None, species='European ash'):
    """gap per side to leave when the seat is cut at moisture mc, so that GAP_MIN remains at MC_MAX.
    SEAT_GAP = 1.5 is right for European ash at 9 % and for American white ash at 8 %."""
    t, r = MOVE[species]; k = (t if (cut or SEAT_CUT) == 'flat' else r)*SPAN/2
    return GAP_MIN + (MC_MAX - mc)*k
# finish: bright red, sprayed, open pores.  The original is black stain with clear lacquer.
FINISH = dict(code='RAL 3020', name='Traffic red', de='Verkehrsrot', how='sprayed opaque, open pores (grain texture stays visible), satin, thin clear satin coat')
DOM_T, DOM_W, DOM_L = 8.0, 22.0, 40.0     # beech loose tenon (Domino 8x40 format)
DOM_RAIL, DOM_SEAT = 15.0, 25.0           # nominal embedment
DOM_Z = (-115.0, 0.0, 115.0)              # centre one glued both sides, outer ones glued in the seat and DRY in elongated rail slots
DOM_SLOT_EXTRA = 6.0                      # elongation of the outer slots in the side RAILS (z direction)
DOM_DOWN = 15.0                           # loose tenon centre below the seat top arris (= rail centre)

def derived(theta=None, seat=None):
    t = math.radians(THETA if theta is None else theta); pitch = SPAN + S
    h = pitch * math.tan(t)
    d = dict(theta_deg=math.degrees(t), pitch=pitch, h=h, A=(A_X, S/2*math.sin(t), 0.0),
             E=(math.cos(t), -math.sin(t), 0.0), F=(math.sin(t), math.cos(t), 0.0), Z=(0.0, 0.0, 1.0))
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
    """Every blind twin mortise-and-tenon joint.
    tenons / mortises: TWO boxes each, ((e0,e1),(f0,f1),(z0,z1)) in frame coords, nominal, no clearance; the first one lies nearer to the outer face.
    cls 'full' | 'short'; off = shift of the pair towards the outer face; T thickness of one tenon, pitch centre distance.
    There is deliberately no key 'tenon' or 'mortise': code written for version 1 must fail loudly."""
    m = members(theta); J = []; n = 1
    for rail, ends in JOINT_TABLE.items():
        b = m[rail]['box']; ax = m[rail]['axis']; k = 0 if ax == 'e' else 2; o = 2 - k
        mid = sum(b[o])/2; out = (1 if mid > 0 else -1) if ax == 'e' else (-1 if mid < S else 1)          # direction of the outer face
        for side, (post, typ) in zip((-1, 1), ends):
            t = JOINT_TYPES[typ]; f0 = b[1][0] + t['LO']; fr = (f0, f0 + t['TH']); x = b[k][0] if side < 0 else b[k][1]
            def boxes(q):
                r = []
                for s in (1, -1):
                    c = mid + out*(t['OFF'] + s*t['PITCH']/2); w = (c - t['T']/2, c + t['T']/2); lo = (x - q, x) if side < 0 else (x, x + q)
                    r.append((lo, fr, w) if k == 0 else (w, fr, lo))
                return r
            J.append(dict(id=f'J{n:02d}', rail=rail, post=post, dir=ax, side=side, type=typ, cls='full' if t['L'] > 15 else 'short', open_end=t['open_end'],
                          TH=t['TH'], LO=t['LO'], T=t['T'], pitch=t['PITCH'], off=t['OFF'], tenons=boxes(t['L']), mortises=boxes(t['D']), length=t['L'], mdepth=t['D'])); n += 1
    return J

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
    for j in joints(): print(j['id'], j['rail'], '->', j['post'], j['type'], j['tenons'])
