"""Free-standing rigid-body stability of the chair (no floor stops). World = GLB axes: X right, Y up, Z front (seen from the front). N, mm, kg.
Writes fea/global/stability.json. EN 1022:2023 loads and load points are taken from research/02_standards.md section 4."""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp, chair_cad as cc
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RHO = 0.69e-6; G = 9.81    # kg/mm3, mean ash 12 % MC (beech loose tenons taken the same)
SEAT = None                                                    # set to 'even' to repeat every function below with the even seat board (global_seat_even.py)
SIT_LIMIT = 60.                                                # mm off the middle towards the lean side: the one limit used in every document (review decision 4, 29 Dec 2026)
_c = {}
def mass_cog(theta=None, rho=RHO, seat=None):
    """seat: 'wedge' | 'even', default = chair_params.SEAT_FORM"""
    key = (theta, seat or SEAT or cp.SEAT_FORM)
    if key not in _c:
        P = {}
        for k, w in cc.build(theta, seat=key[1]).items(): s = cc.in_cad(w, theta); q = s.Center(); P[k] = (s.Volume(), np.array([q.x, q.z, -q.y]))
        _c[key] = P
    P = _c[key]; m = sum(v for v, _ in P.values())*rho; c = sum(v*p for v, p in P.values())*rho/m; return m, c, {k: v*rho for k, (v, _) in P.items()}
def feet(theta=None, arris=0.0):
    """contact line of each square-cut foot = its lower (right-hand) edge; end points (X, Z, Y). arris: edge radius of the foot, moves the line inwards"""
    d = cp.derived(theta); s = cp.S/2; P = []; t = np.radians(d['theta_deg']); dx = arris*(np.sin(t)-np.cos(t))
    for e in (0, d['pitch']):
        f = 0 if e == 0 else d['h']
        for z0, z1 in ((-200, -170), (170, 200)):
            for z in (z0+arris, z1-arris): p = cp.to_world((e+s, f, z), theta); P.append((p[0]+dx, z, 0.))
    return np.array(P)
def hull(F):
    x0, x1, z0, z1 = F[:, 0].min(), F[:, 0].max(), F[:, 1].min(), F[:, 1].max(); V = np.array([[x0, z0], [x1, z0], [x1, z1], [x0, z1]]); n = np.array([[0, 1.], [-1, 0], [0, -1], [1, 0]]); return dict(rear=(V[0], n[0]), lean=(V[1], n[1]), front=(V[2], n[2]), left=(V[3], n[3]))
def edge_moments(H, forces):
    """net restoring moment (N.m) about each tipping edge. forces: list of (point XYZ, force XYZ) acting on the chair. Returns edge -> (restoring, overturning)"""
    out = {}
    for k, (p0, n) in H.items():
        R = O = 0.
        for p, f in forces:
            m = -f[1]*((p[0]-p0[0])*n[0]+(p[2]-p0[1])*n[1])+p[1]*(f[0]*n[0]+f[2]*n[1]); R, O = (R+m, O) if m > 0 else (R, O-m)
        out[k] = (R/1000, O/1000)
    return out
def seat_y(x, theta=None): d = cp.derived(theta); a = cp.to_world((15, d['seat_left'][1], 0), theta); b = cp.to_world((355, d['seat_right'][1], 0), theta); return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]), (a[0]+b[0])/2
def en1022(theta=None, rho=RHO, arris=cp.ARRIS, inset=60., feet_shift=0., F_extra=None, only=None):
    d = cp.derived(theta); m, c, _ = mass_cog(theta, rho); H = hull(feet(theta, arris)); W = (c, (0, -m*G, 0)); xs = seat_y(0, theta)[1]; zA = 5.
    if feet_shift: H['lean'] = (H['lean'][0]+[feet_shift, 0], H['lean'][1])
    xr = cp.to_world((385, d['seat_right'][1], 0), theta)[0]; xl = cp.to_world((-15, d['seat_left'][1], 0), theta)[0]; Y = lambda x: seat_y(x, theta)[0]; T = {}
    P = lambda x, z, fx, fy, fz: ((x, Y(x), z), (fx, fy, fz))
    T['Forwards (7.3.1)'] = ([P(xs, 200-inset, 0, -600, 20)], 'front', (xs, 200-inset))
    for nm, xc, zc, e in (('Corner front, lean side (7.3.3)', xr, 200, 'lean'), ('Corner front, other side (7.3.3)', xl, 200, 'left')):
        a = np.array([xs, zA]); q = np.array([xc, zc]); u = (a-q)/np.linalg.norm(a-q); p = q+inset*u; T[nm] = ([P(p[0], p[1], 0, -300, 0)], None, tuple(p))
    T['Sideways, lean side (7.3.4)'] = ([P(xr-inset, zA, 20, -600, 0)], 'lean', (xr-inset, zA)); T['Sideways, other side (7.3.4)'] = ([P(xl+inset, zA, -20, -600, 0)], 'left', (xl+inset, zA))
    hA = Y(xs); F2 = .2857*(1000-hA); rail_top = cp.to_world((185, 800, -170), theta)[1]; rail_mid = cp.to_world((185, 785, -170), theta)[1]; yB = min(hA+300, rail_mid)
    T['Rearwards (7.3.6)'] = ([P(xs, zA, 0, -600, 0), ((xs, yB, -170), (0, 0, -F2))], 'rear', (xs, zA)); out = {}
    for k, (L, e, pt) in T.items():
        M = edge_moments(H, L+[W]); w = min(M, key=lambda q: M[q][0]-M[q][1]); w = w if e is None else e; r, o = M[w]; out[k] = dict(load_point_XZ=[round(float(v), 1) for v in pt], critical_edge=w, restoring_Nm=round(r, 1), overturning_Nm=round(o, 1), net_Nm=round(r-o, 1), passes=bool(all(a-b > 0 for a, b in M.values())), net_all={q: round(a-b, 1) for q, (a, b) in M.items()})
    out['_geom'] = dict(outer_face_lean=xr, outer_face_left=xl, seat_centre_x=xs, seat_y=hA, yB=yB, F2=F2, rail_mid=rail_mid); return out
def reach(p, H, phi):
    """distance from point p=(X,Z) to the polygon boundary in direction phi (0 = +X lean side, 90 = front)"""
    u = np.array([np.cos(phi), np.sin(phi)]); best = np.inf
    for p0, n in H.values():
        den = -(u@n)
        if den > 1e-9: best = min(best, ((np.array(p)-p0)@n)/den)
    return best
def tip_offset(P, theta=None, rho=RHO, arris=cp.ARRIS, side='lean', Hside=0., strip=0., kfoot=None, slope=0., sway=0., hcg=250.):
    """largest sideways offset of the person's centre of gravity from the seat centre before the opposite feet lift.
    P person weight on the seat (N); Hside sideways push at seat height (N); strip crushed contact width (mm); kfoot spring stiffness per foot (N/mm); slope floor slope; sway elastic sideways movement of the seat (mm); hcg height of the person's centre of gravity above the seat"""
    m, c, _ = mass_cog(theta, rho); H = hull(feet(theta, arris)); y0, xs = seat_y(0, theta)[0], seat_y(0, theta)[1]; W = m*G; xR, xL = H['lean'][0][0]-strip/2, H['left'][0][0]-strip/2; w = xR-xL; h = y0+hcg
    tilt = (P+W)/(2*kfoot*w) if kfoot else 0.; tilt += slope                                       # rad, all load on two feet
    if side == 'lean': return (P*(xR-xs)+W*(xR-c[0])-Hside*y0-tilt*(P*h+W*c[1]))/P-sway
    return (P*(xs-xL)+W*(c[0]-xL)-Hside*y0-tilt*(P*h+W*c[1]))/P+sway
if __name__ == '__main__':
    R = {}; PH = np.arange(0, 360, 5)
    for th in (10.0, 9.5):
        m, c, per = mass_cog(th); F0, F = feet(th), feet(th, cp.ARRIS); H = hull(F); y, xs = seat_y(0, th)[0], seat_y(0, th)[1]; y = seat_y(xs, th)[0]; r = dict(mass_kg=m, cog=c.tolist(), parts_kg=per, sharp=dict(xL=F0[:, 0].min(), xR=F0[:, 0].max()), contact=dict(xL=F[:, 0].min(), xR=F[:, 0].max(), z=[F[:, 1].min(), F[:, 1].max()]), seat_centre=[xs, y])
        print(f'\n=== lean {th} deg: mass {m:.2f} kg, centre of gravity X {c[0]:.1f} Y {c[1]:.1f} Z {c[2]:.1f}; seat centre X {xs:.1f} Y {y:.1f}'); print(f"foot contact lines: X {r['contact']['xL']:.1f} and {r['contact']['xR']:.1f} (sharp edge {r['sharp']['xL']:.1f}, {r['sharp']['xR']:.1f}), Z +-{F[:,1].max():.0f}")
        e = np.array([reach((c[0], c[2]), H, np.radians(p)) for p in PH]); r['empty_reach_mm'] = e.tolist(); r['empty_tip_force_seat_N'] = (m*G*e/y).tolist(); r['empty_tilt_deg'] = np.degrees(np.arctan(e/c[1])).tolist()
        for kg in (60, 80, 110):
            W, P = m*G, kg*G; cg = (P*np.array([xs, 5.])+W*c[[0, 2]])/(P+W); d = np.array([reach(cg, H, np.radians(p)) for p in PH]); r[f'person{kg}_shift_mm'] = (d*(P+W)/P).tolist(); r[f'person{kg}_force_seat_N'] = (d*(P+W)/y).tolist()
        for a in (0, 90, 180, 270): i = a//5; print(f"  direction {a:3d}: empty {e[i]:.0f} mm / tilt {r['empty_tilt_deg'][i]:.1f} deg / {r['empty_tip_force_seat_N'][i]:.1f} N at seat; 80 kg person may shift {r['person80_shift_mm'][i]:.0f} mm, or {r['person80_force_seat_N'][i]:.0f} N push at seat height")
        en = en1022(th); r['en1022'] = en; print('  EN 1022', {k: round(v, 1) for k, v in en['_geom'].items()})
        for k, v in en.items():
            if k[0] != '_': print(f"  {k:36s} point {v['load_point_XZ']} edge {v['critical_edge']:5s} restoring {v['restoring_Nm']:6.1f} overturning {v['overturning_Nm']:6.1f} net {v['net_Nm']:+6.1f} N.m  {'pass' if v['passes'] else 'FAIL'}")
        # sensitivities of the critical lean-side test
        L = 'Sideways, lean side (7.3.4)'; C = 'Corner front, lean side (7.3.3)'; r['density'] = {str(q): (en1022(th, q*1e-9)[L]['net_Nm'], en1022(th, q*1e-9)[C]['net_Nm']) for q in (577, 690, 803)}; r['inset_seat_panel'] = None
        g = en['_geom']; seat_edge = cp.to_world((355, cp.derived(th)['seat_right'][1], 0), th)[0]; r['if_edge_is_seat_panel'] = en1022(th, inset=60+(g['outer_face_lean']-seat_edge))[L]
        lo, hi = 0., 120.
        for _ in range(50): mid = (lo+hi)/2; lo, hi = (lo, mid) if en1022(th, feet_shift=mid)[L]['net_Nm'] > 0 and en1022(th, feet_shift=mid)[C]['passes'] else (mid, hi)
        r['feet_shift_needed_mm'] = hi; lo, hi = 0., 60.
        for _ in range(50): mid = (lo+hi)/2; lo, hi = (lo, mid) if en1022(th, feet_shift=mid)[L]['net_Nm'] > 0 else (mid, hi)
        r['feet_shift_needed_sideways_only_mm'] = hi
        lo, hi = 60., 120.
        for _ in range(50): mid = (lo+hi)/2; lo, hi = (lo, mid) if en1022(th, inset=mid)[L]['net_Nm'] > 0 else (mid, hi)
        r['breakeven_inset_mm'] = hi; x1 = H['lean'][0][0]; lever = g['outer_face_lean']-60-x1; r['ballast_needed_kg'] = float(max(0, -en[L]['net_Nm']*1000/G/(x1-H['left'][0][0])))     # mass placed exactly over the left feet line
        r['load_that_can_be_carried_N'] = float((m*G*(x1-c[0])-20*g['seat_y'])/lever) if lever > 0 else None
        print(f"  density 577/690/803: {r['density']}; if edge = seat panel: {r['if_edge_is_seat_panel']['net_Nm']} N.m; right contact line must move {r['feet_shift_needed_sideways_only_mm']:.1f} mm right (sideways test), {r['feet_shift_needed_mm']:.1f} mm for the corner test too; break-even load point {r['breakeven_inset_mm']:.1f} mm inside the outer face; ballast over the left feet {r['ballast_needed_kg']:.1f} kg; vertical test load that would just pass {r['load_that_can_be_carried_N']}")
        tab = []
        for kg in range(60, 111, 10):
            P = kg*G; sway = 2.5*P/1300; a = tip_offset(P, th); b = tip_offset(P, th, Hside=20, strip=1., slope=.004, sway=sway, kfoot=None); cpt = tip_offset(P, th, kfoot=100., sway=sway, slope=.004); l = tip_offset(P, th, side='left'); tab.append(dict(kg=kg, limit_lean=a, limit_real=b, limit_carpet=cpt, limit_left=l, safe=b/1.5))
            print(f"  {kg} kg: limit lean {a:.0f} mm; with 20 N push, 4 mm/m floor slope, sway, 1 mm strip {b:.0f}; on carpet (100 N/mm per foot) {cpt:.0f}; other side {l:.0f}; limit/1.5 {b/1.5:.0f}, limit used {SIT_LIMIT:.0f}")
        r['offset_table'] = tab; r['carpet'] = {str(k): tip_offset(80*G, th, kfoot=k) for k in (50, 100, 200, 500, 5000)}; print('  80 kg limit on springs per foot', {k: round(v) for k, v in r['carpet'].items()})
        mu = {'lean': float((80*G*(x1-xs)+m*G*(x1-c[0]))/((80*G+m*G)*y)), 'other': float((80*G*(xs-H['left'][0][0])+m*G*(c[0]-H['left'][0][0]))/((80*G+m*G)*y)), 'empty_lean': float((x1-c[0])/y), 'front': float((80*G*(H['front'][0][1]-5)+m*G*(H['front'][0][1]-c[2]))/((80*G+m*G)*y)), 'rear': float((80*G*(5-H['rear'][0][1])+m*G*(c[2]-H['rear'][0][1]))/((80*G+m*G)*y))}; r['friction_tip_or_slide'] = mu; print('  friction above which the chair tips instead of sliding (push at seat height)', {k: round(v, 2) for k, v in mu.items()})
        # contact strip: square-cut foot stands on its edge; plastic wedge width b = V/(w*sigma)
        r['strip'] = {q: {str(V): V/(28*s) for V in (14, 440, 970)} for q, s in (('crushing of the foot, 50 N/mm2 along the grain', 50.), ('dent in an oak floor, 8 N/mm2 across the grain', 8.))}; r['strip_pressure_note'] = 'width in mm = load/(28 mm * strength)'; print('  strip width mm', r['strip'])
        R[f'{th:g}'] = r
    L = 'Sideways, lean side (7.3.4)'; C = 'Corner front, lean side (7.3.3)'; R['lean_sweep'] = [dict(lean_deg=float(t), sideways_net_Nm=en1022(t)[L]['net_Nm'], corner_net_Nm=en1022(t)[C]['net_Nm']) for t in np.arange(10, 5.9, -.5)]; print('lean sweep (deg, sideways, corner):', [(q['lean_deg'], round(q['sideways_net_Nm'], 1), round(q['corner_net_Nm'], 1)) for q in R['lean_sweep']])
    m, c, _ = mass_cog(10.); x1 = R['10']['contact']['xR']; q = {}                                      # pressing straight down on the empty chair, no sideways force
    for nm, x in (('outer edge of the lean-side rail', R['10']['en1022']['_geom']['outer_face_lean']), ('seat panel edge on the lean side', cp.to_world((355, cp.derived(10.)['seat_right'][1], 0), 10.)[0])): q[nm] = dict(X=float(x), outside_foot_line_mm=float(x-x1), force_to_tip_N=float(m*G*(x1-c[0])/(x-x1)))
    R['press_down_empty'] = q; print('pressing down on the empty chair:', q)
    R['sitting_limit_mm'] = SIT_LIMIT; w = min(t['limit_real'] for t in R['10']['offset_table']); R['sitting_limit_reserve'] = w/SIT_LIMIT; print(f'sitting limit used in all documents {SIT_LIMIT:.0f} mm, {w/SIT_LIMIT:.2f} times below the smallest limit with everyday effects ({w:.0f} mm)'); R['directions_deg'] = PH.tolist(); R['direction_note'] = '0 = lean side (viewer right), 90 = front, 180 = other side, 270 = rear'; os.makedirs(ROOT+'/fea/global', exist_ok=True); json.dump(R, open(ROOT+'/fea/global/stability.json', 'w'), indent=1); print('wrote fea/global/stability.json')
