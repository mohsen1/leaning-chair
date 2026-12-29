"""The alternative seat form (chair_params.SEAT_FORM 'even', a parallel board) against the default wedge: mass, centre of gravity, EN 1022 margins, tipping limits, and joint moments in the beam model.
Only part P12 differs. The solid model of the whole chair was NOT run with the even seat.  usage: global_seat_even.py -> fea/global/seat_even.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp, stability as sb, frame3d as f3, global_frame as gf, sensitivity as sn
CASES = ['S1', 'S2', 'S3', 'S4', 'S5a', 'S5b', 'D1', 'D2', 'U1', 'U2']; TIP = {'Sideways, lean side (7.3.4)': 'sideways, lean side', 'Corner front, lean side (7.3.3)': 'corner, lean side', 'Sideways, other side (7.3.4)': 'sideways, other side', 'Corner front, other side (7.3.3)': 'corner, other side', 'Forwards (7.3.1)': 'forwards', 'Rearwards (7.3.6)': 'rearwards'}
def thick(seat):
    """thickness at the left and right end, square to the underside; chair_params gives the edges along the leaning axis f"""
    d = cp.derived(None, seat); a = np.arctan2(d['seat_right'][0]-d['seat_left'][0], cp.SPAN); return [(d[k][1]-d[k][0])*np.cos(a) for k in ('seat_left', 'seat_right')]
def rigid(seat):
    sb.SEAT = seat; m, c, per = sb.mass_cog(None); e = sb.en1022(); H = sb.hull(sb.feet(None, cp.ARRIS)); W = m*sb.G; edge = cp.to_world((cp.S/2+cp.SPAN+cp.S, cp.derived()['seat_right'][1], 0))[0]; x1 = H['lean'][0][0]
    r = dict(seat_thickness_mm=[round(t, 2) for t in thick(seat)], seat_mass_kg=round(per['P12'], 3), mass_kg=round(m, 3), centre_of_gravity_mm=[round(float(v), 1) for v in c], en1022_margin_Nm={n: e[k]['net_Nm'] for k, n in TIP.items()}, limit_80kg_lean_side_mm=round(float(sb.tip_offset(80*sb.G)), 1), limit_80kg_everyday_mm=round(float(sb.tip_offset(80*sb.G, Hside=20, strip=0. if cp.FLAT_FEET else 1., slope=.004, sway=2.5*80*sb.G/1300)), 1), push_down_on_lean_side_edge_tips_empty_chair_N=round(float(W*(x1-c[0])/(edge-x1)), 1), sideways_push_at_seat_tips_empty_chair_N=round(float(W*(x1-c[0])/e['_geom']['seat_y']), 1)); sb.SEAT = None; return r
def beam(t):
    """joint moments of the fitted beam model with a seat board of thickness t (its strips are 31 mm thick by default); joint springs at the middle of the random study"""
    o = f3.Frame.beam
    def b(s, i, j, sec, up, tag, *a): return o(s, i, j, (sec[0], t) if tag in ('P12', 'P12x') else sec, up, tag, *a)
    f3.Frame.beam = b
    try: k, sf = sn.springs(sn.VAR['kj'][0]); return {c: gf.moments(gf.case(c, k=k, seat_fix=sf)[2]) for c in CASES}
    finally: f3.Frame.beam = o
if __name__ == '__main__':
    R = {q: rigid(q) for q in ('wedge', 'even')}; tw, te = np.mean(thick('wedge')), np.mean(thick('even')); A, B = beam(tw), beam(te); D = {c: {gf.JID[j]: round(B[c][j]-A[c][j], 3) for j in gf.JT} for c in CASES}; big = [(abs(B[c][j]/A[c][j]-1), gf.JID[j], c, A[c][j], B[c][j]) for c in CASES for j in gf.JT if A[c][j] > 5]
    w = max(big); v = max((abs(x), j, c) for c in CASES for j, x in D[c].items()); lead = {c: (lambda j: dict(joint=gf.JID[j], wedge_Nm=round(A[c][j], 2), even_Nm=round(B[c][j], 2)))(max(gf.JT, key=lambda j: A[c][j])) for c in CASES}
    R['difference'] = dict(mass_kg=round(R['even']['mass_kg']-R['wedge']['mass_kg'], 3), en1022_margin_Nm={n: round(R['even']['en1022_margin_Nm'][n]-x, 1) for n, x in R['wedge']['en1022_margin_Nm'].items()})
    R['beam_model'] = dict(seat_thickness_mm=[round(tw, 2), round(te, 2)], largest_moment_per_case=lead, largest_change_Nm=dict(joint=v[1], case=v[2], Nm=round(v[0], 2)), largest_change_percent_above_5Nm=dict(joint=w[1], case=w[2], percent=round(100*w[0], 1), wedge_Nm=round(w[3], 2), even_Nm=round(w[4], 2)), note='seat as a strip grid of the mean thickness; weight of the seat not counted; the solid model was not run with the even seat')
    json.dump(R, open(os.path.join(sb.ROOT, 'fea', 'global', 'seat_even.json'), 'w'), indent=1); print(json.dumps(R, indent=1))
