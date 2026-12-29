"""How much the back load of S2 and D1 matters: 367 / 245 N on the back rail (used everywhere, top of the back taken at the high end of the rail) against 324 / 216 N (top taken on the centre line, where the force acts).
Two estimates: (1) beam model, both loads run; (2) solid model, end forces superposed from S1 and S2 (or D1), then the joint model with all six forces for the corner J07/J03 and for J09.
usage: global_backload.py [beam | joint]  -> fea/global/back_load.json     joint needs a few minutes"""
import os, sys, json; [os.environ.setdefault(k, '1') for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, 'fea', 'global', 'back_load.json'); SY = 440.
RAIL = cp.to_world((185, 785, -185))[1]; HIGH = cp.to_world((15, 800, -185))[1]; MID = cp.to_world((185, 800, -185))[1]; N = lambda F, top: F*(top-100-SY)/(RAIL-SY)
SEAT = dict(S2=1450., D1=1000.); FULL = dict(S2=450., D1=300.)
def beam():
    import global_frame as gf, sensitivity as sn
    k, sf = sn.springs(sn.VAR['kj'][0]); o = gf.loads; r = {}
    def low(fr, key, theta=None, dx=0., dz=0., q=1., ps=1.):
        st = o(fr, key, theta, dx, dz, q, ps); fr.load(fr.jn['P07'][.5], [0, 0, N(FULL[key], HIGH)-N(FULL[key], MID), 0, 0, 0]); return st
    for c in ('S2', 'D1'):
        a = gf.moments(gf.case(c, k=k, seat_fix=sf)[2]); gf.loads = low
        try: b = gf.moments(gf.case(c, k=k, seat_fix=sf)[2])
        finally: gf.loads = o
        r[c] = {gf.JID[j]: dict(moment_now_Nm=round(a[j], 1), moment_centre_line_Nm=round(b[j], 1), change_percent=round(100*(b[j]/a[j]-1), 1)) for j in gf.JT if a[j] > 5}
    return r
def solid():
    """vector sum: F(centre line) = F - (1 - ratio) x (part that comes from the back load); the seat part is taken from S1, scaled"""
    S = json.load(open(os.path.join(ROOT, 'fea', 'global', 'solid_h10.json'))); r = {}; q = 1-N(1, MID)/N(1, HIGH)
    for c in ('S2', 'D1'):
        r[c] = {}
        for j, x in S[c]['joints'].items(): r[c][j] = {k: (np.array(x[k])-q*(np.array(x[k])-SEAT[c]/1300*np.array(S['S1']['joints'][j][k]))).tolist() for k in ('F', 'M')}
    # how linear is the solid model?  1.5 x D1 (1500 N, 367 N) against S2 + 50 N of S1
    e = {j: float(np.linalg.norm(1.5*np.array(S['D1']['joints'][j]['M'])-np.array(S['S2']['joints'][j]['M'])-50/1300*np.array(S['S1']['joints'][j]['M']))) for j in S['S2']['joints']}; return r, S, max(e.values())
if __name__ == '__main__':
    import global_frame as gf
    T = json.load(open(OUT)) if os.path.exists(OUT) else {}; T['back_load_N'] = {c: dict(used=round(N(FULL[c], HIGH)), centre_line=round(N(FULL[c], MID))) for c in FULL}; T['top_of_the_back_above_floor_mm'] = dict(high_end_of_rail=round(HIGH, 1), centre_line=round(MID, 1), rail_axis_in_the_middle=round(RAIL, 1)); R, S, err = solid(); print(T)
    b = lambda x: float(np.hypot(*x['M'][1:])); T['solid_superposed'] = {c: {gf.JID[j]: dict(moment_now_Nm=round(b(S[c]['joints'][j]), 1), moment_centre_line_Nm=round(b(R[c][j]), 1), change_percent=round(100*(b(R[c][j])/b(S[c]['joints'][j])-1), 1)) for j in gf.JT if b(S[c]['joints'][j]) > 5} for c in R}; T['superposition_error_Nm'] = round(err, 2)
    if 'joint' not in sys.argv: T['beam_model'] = beam()
    else:
        import time, joint_twin_combined as jc, joint_capacity as cap, joint_real as jr, joint_loads as jl
        p = cap.params(); old = {q['end']: q['use_of_mean'] for m in ('A', 'RL') for q in json.load(open(os.path.join(ROOT, 'fea', 'joint', f'combined_{m}.json'))).values() if q['case'] == 'S2'}; T.setdefault('all_forces_S2', {})
        for m, t in (('RL', 'P08r'), ('A', 'P09r')):
            t0 = time.time(); name, ids, ov = jc.MODEL[m]; J = jr.reduce_one(name, ids, ov, lc=5.5, obs=m in 'AB'); f = lambda x: jl.local(x, -np.r_[R['S2'][x]['F'], np.array(R['S2'][x]['M'])*1e3]); v = {x: f(x) for x in ids} if len(ids) > 1 else {ids[0]: f(t)}; (lam, mode), Q, st = cap.fail(J, cap.loadq(J, v), p); u = 1/(jc.FACTOR*float(lam))
            T['all_forces_S2'][gf.JID[t]] = dict(use_now=old[t], use_centre_line=round(u, 3), runs=[round(float(x), 3) for x in Q['runs']]); print(gf.JID[t], T['all_forces_S2'][gf.JID[t]], '%.0f s' % (time.time()-t0), flush=True)
    json.dump(T, open(OUT, 'w'), indent=1); print(json.dumps(T, indent=1))
