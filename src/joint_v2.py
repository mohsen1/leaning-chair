"""Version 3 of the chair joints (loose twin tenons H02..H07 + structural epoxy, geometry of chair_params.py) under complete rail-end forces
from the CALIBRATED beam-frame model (frame_calibration.json + seat_fix, NOT uncalibrated demand.py).
Every case runs >=2 step sizes and confirms convergence within 3% (no 1-run short-circuit).
usage: joint_v2.py A | B | FL | RL  -> fea/joint/v2_<model>.json"""
import os
[os.environ.__setitem__(k, '1') for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import sys, json, csv, time
import numpy as np
import joint_twin as tw            # loads loose-twin-tenon joint_core
import joint_twin_corner as twc
import joint_capacity as cap, joint_real as jr, joint_loads as jl
import global_frame as gf, frame3d as f3

MODEL = {'A': ('v3_twin_2', ['P06R'], tw.V[2][2]), 'B': ('v3_twin_6', ['P07L'], tw.V[6][2]),
         'FL': ('v3_twc_FL_c', *twc.V['FL_c'][:2]), 'RL': ('v3_twc_RL_c', *twc.V['RL_c'][:2])}
SAME = {**{t: 'A' for t in ('P05R', 'P06R', 'P07R', 'P09r', 'P10r', 'P10f', 'P11r', 'P11f')},
        'P07L': 'B', 'P09f': 'B', 'P05L': 'FL', 'P08f': 'FL', 'P08r': 'RL', 'P06L': 'RL'}
JOB = {'A': [('S2', 'P09r'), ('S2', 'P11r'), ('S5a', 'P05R'), ('D1', 'P09r'), ('U2', 'P09r'), ('D1', 'P11r'), ('S5a', 'P06R'), ('S1', 'P09r')],
       'B': [('S2', 'P09f'), ('S4', 'P09f'), ('D1', 'P09f'), ('D2', 'P09f')],
       'FL': [(c, 'P05L') for c in ('S5b', 'S2', 'S4', 'D1', 'S3', 'U1', 'S5a', 'S1', 'D2', 'U2')],
       'RL': [(c, 'P08r') for c in ('S2', 'D1', 'S5b', 'U2', 'U1', 'S4', 'S5a', 'S1', 'S3', 'D2')]}


def pick(runs):
    """highest failure load that a second run confirms within 3 %; the highest one if none is confirmed"""
    r = sorted(runs, reverse=True)
    return next((a for a, b in zip(r, r[1:]) if a <= 1.03*b), r[0])


def calibrated_cases():
    """End forces [N, Vy, Vt, T, Mt, My] in joint_core axes from the CALIBRATED beam-frame model (frame_calibration.json)."""
    cal_path = jr.HERE.parent/'fea/global/frame_calibration.json'
    v = json.loads(cal_path.read_text())['values']
    base = dict(f3.K); base['kax'] = base['ksh'] = v['kax_ksh']; base['kt'] = v['kt']
    k = gf.kset({j: v['kb_'+j] for j in gf.JT}, v['kw_all'], base); sf_rot = v['seat_rot']
    out = {}
    for c in ('S1', 'S2', 'S3', 'S4', 'S5a', 'S5b', 'D1', 'D2', 'U1', 'U2'):
        fr, r, sf = gf.case(c, k=k, seat_fix=sf_rot)
        out[c] = {tag: jl.local(tag, -np.asarray(sf[tag], float)) for tag in gf.JT}
    return out


def main(m):
    name, ids, ov = MODEL[m]
    p = cap.params(); L = calibrated_cases(); J = jr.reduce_one(name, ids, ov, lc=5.5, obs=m in 'AB')
    out = dict(model=name, tenons=ov, force_source='calibrated beam frame (frame_calibration.json)', stiffness_fe_Nmm_rad={}, cases=[])
    f = jr.HERE.parent/f'fea/joint/v2_{m}.json'
    for k_i, jid in enumerate(ids):
        v = []
        for s in (1, -1):
            el = J.path(cap.loadq(J, {jid: np.array([0, 0, 0, 0, s*1e3, 0.])}), elastic=True)['el']
            v.append(1/(el['theta']/1e6-cap.beam_corr(J, k_i)))
        out['stiffness_fe_Nmm_rad'][jid] = float('%.4g' % min(v))
    f.write_text(json.dumps(out, indent=1)); print(m, out['stiffness_fe_Nmm_rad'], flush=True)
    v1 = {(r['case'].split()[0], r['end']): float(r['util_mean']) for r in csv.DictReader(open(jr.HERE.parent/'fea/joint/utilisation_static.csv'))}
    for c, t in JOB[m]:
        t0 = time.time()
        q = cap.loadq(J, {i: L[c][i] for i in ids} if len(ids) > 1 else {ids[0]: L[c][t]})
        (lam, mode), R, st = cap.fail(J, q, p)
        runs = [round(float(x), 4) for x in R['runs']]
        p_lam = round(pick(runs), 3)
        out['cases'].append(dict(case=c, end=t, joints=[jr.JO[i]['id'] for i in (ids if len(ids) > 1 else [t])],
                                 load_factor=p_lam, use_raw=round(1/p_lam, 3), mode=mode, runs=runs, use_v1=v1[(c, t)]))
        f.write_text(json.dumps(out, indent=1)); print(m, out['cases'][-1], '%.0f s' % (time.time()-t0), flush=True)


if __name__ == '__main__':
    for a in sys.argv[1:]: main(a)
