"""SINGLE SOURCE OF TRUTH for the 9.5 deg chair reconstruction. Units mm, degrees.

Frame coordinates (e, f, z): the whole chair is axis-aligned here.
  e = along the left-right rails, + towards the viewer's right (front view)
  f = along the legs, + up
  z = depth, + towards the FRONT
World coordinates (GLB convention): X right, Y up, Z front.  World = A + e*E + f*F + z*Z.
CAD/STEP coordinates (Z up): Xc = X, Yc = -Z (front is -Y), Zc = Y.
"left/right" always means as seen from the FRONT of the chair."""
import math
THETA = 10.0          # lean, measured in the manufacturer's GLB (10.000). Product name says 9.5. CONFIRMED BY THE CLIENT: 10.0
S = 30.0              # member section
SPAN = 340.0          # clear length of every rail and stretcher, shoulder to shoulder
H_POST = 800.0        # rear posts
H_LEG = 445.0         # front legs
STR_C = 280.0         # stretcher centre, measured along its own leg
A_X = -257.312        # world X of left post axis at foot end (GLB placement)
# ---- concealed joinery (OUR design, not visible in the GLB) ----
# Every joint is a square blind mortise and tenon, 10 mm thick, tenon ends rounded R5 (one 10 mm cutter).
# type 'A' = 24 high, centred in the 30 mm rail (post continues past the joint)
# type 'B' = 20 high, 7 mm solid wood above it (joint flush with the open end of a leg/post)
TT = 10.0
TYPES = {'A': dict(TH=24.0, LO=3.0), 'B': dict(TH=20.0, LO=3.0)}
T_LEN, T_SHORT = 23.0, 13.5      # full tenon / short tenon that stops against a crossing tenon
M_CLR, M_CLR_SHORT = 1.0, 0.5    # extra mortise depth (glue pocket)
T_OFF = 4.0                      # only P05 and P08: tenon centre shifted towards the OUTER face so tenons can cross
# joint table: rail end -> (post, type, length class).  At a shared corner the deeper tenon goes to the more heavily loaded rail.
JOINT_TABLE = {
 'P05': (('P03', 'B', 'full'),  ('P04', 'A', 'full')),
 'P06': (('P01', 'A', 'short'), ('P02', 'A', 'full')),
 'P07': (('P01', 'B', 'full'),  ('P02', 'A', 'full')),
 'P08': (('P01', 'A', 'full'),  ('P03', 'B', 'short')),
 'P09': (('P02', 'A', 'full'),  ('P04', 'B', 'full')),
 'P10': (('P01', 'A', 'full'),  ('P03', 'A', 'full')),
 'P11': (('P02', 'A', 'full'),  ('P04', 'A', 'full')),
}   # first entry = left end (e rails) or REAR end (z rails); second = right end or FRONT end
OFFSET_RAILS = ('P05', 'P08')
FIT_T, FIT_H = 0.10, 0.20   # total clearance: thickness, height (tenon is made undersize)
ARRIS = 1.0           # radius on visible long arrises and member ends (inferred from photographs)
# seat
SEAT_GAP = 1.5        # movement gap front and rear AT 9 % WOOD MOISTURE. The GLB shows no gap.
SEAT_CUT = 'flat'     # CLIENT DECISION: flat-sawn boards with arched (cathedral) figure on top, grain left to right
SEAT_MC = 9.0         # wood moisture (%) at which the seat is cut to depth
K_T, K_R = 0.0038, 0.0021                 # movement per 1 % moisture, tangential / radial (research/04_joinery.md)
MC_MAX, MC_MIN, GAP_MIN = 11.0, 6.9, 0.2  # 60 % and 35 % room humidity; gap that must remain at MC_MAX
def seat_gap_at(mc, cut=None):
    """gap per side to leave when the seat is cut at moisture mc, so that GAP_MIN remains at MC_MAX"""
    k = (K_T if (cut or SEAT_CUT) == 'flat' else K_R)*SPAN/2
    return GAP_MIN + (MC_MAX - mc)*k
DOM_T, DOM_W, DOM_L = 8.0, 22.0, 40.0     # beech loose tenon (Domino 8x40 format)
DOM_RAIL, DOM_SEAT = 15.0, 25.0           # nominal embedment
DOM_Z = (-115.0, 0.0, 115.0)              # centre one glued both sides, outer ones glued in the seat and DRY in elongated rail slots
DOM_SLOT_EXTRA = 6.0                      # elongation of the outer slots in the side RAILS (z direction)
DOM_DOWN = 15.0                           # loose tenon centre below the seat top arris (= rail centre)

def derived(theta=None):
    t = math.radians(THETA if theta is None else theta); pitch = SPAN + S
    h = pitch * math.tan(t)
    d = dict(theta_deg=math.degrees(t), pitch=pitch, h=h, A=(A_X, S/2*math.sin(t), 0.0),
             E=(math.cos(t), -math.sin(t), 0.0), F=(math.sin(t), math.cos(t), 0.0), Z=(0.0, 0.0, 1.0))
    ei, eo = S/2, S/2 + SPAN
    d['seat_left'] = (H_LEG - S, H_LEG); d['seat_right'] = (H_LEG - S + SPAN*math.tan(t), H_LEG + h)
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
    """Every blind mortise-and-tenon. tenon / mortise boxes in frame coords (nominal, no clearance)."""
    m = members(theta); J = []; n = 1
    for rail, ends in JOINT_TABLE.items():
        b = m[rail]['box']; ax = m[rail]['axis']
        for side, (post, typ, cls) in zip((-1, 1), ends):
            t = TYPES[typ]; f0 = b[1][0] + t['LO']; fr = (f0, f0 + t['TH'])
            L = T_LEN if cls == 'full' else T_SHORT; D = L + (M_CLR if cls == 'full' else M_CLR_SHORT); off = T_OFF if rail in OFFSET_RAILS else 0.0
            if ax == 'e':
                c = sum(b[2])/2 + (off if b[2][0] > 0 else -off); x = b[0][0] if side < 0 else b[0][1]; other = (c-TT/2, c+TT/2)
                mk = lambda q: ((x-q, x) if side < 0 else (x, x+q), fr, other)
            else:
                c = sum(b[0])/2 + (-off if b[0][0] < 0 else off); x = b[2][0] if side < 0 else b[2][1]; other = (c-TT/2, c+TT/2)
                mk = lambda q: (other, fr, (x-q, x) if side < 0 else (x, x+q))
            J.append(dict(id=f'J{n:02d}', rail=rail, post=post, dir=ax, side=side, type=typ, cls=cls, TH=t['TH'], LO=t['LO'], off=off, tenon=mk(L), mortise=mk(D), length=L, mdepth=D)); n += 1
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
    import json; print(json.dumps(derived(), indent=1)); 
    for k, v in members().items(): print(k, v)
