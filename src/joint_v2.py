"""Version 2 of the chair joints (twin tenons, geometry of chair_params.py) under the complete end forces of the load cases.
usage: joint_v2.py A | B | FL | RL  -> fea/joint/v2_<model>.json   (elastic stiffness + failure load factor; reuses the reduced models of joint_twin / joint_twin_corner)
Model values are RAW.  The reduction 0.80 from the comparison with the only published twin-tenon tests is applied in joint_report.py."""
import os
[os.environ.__setitem__(k, '1') for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import sys, json, csv, time
import numpy as np
import joint_twin as tw            # loads the twin-tenon variant of the solver
import joint_twin_corner as twc
import joint_capacity as cap, joint_real as jr, joint_loads as jl
MODEL = {'A': ('twin_2', ['P06R'], tw.V[2][2]), 'B': ('twin_6', ['P07L'], tw.V[6][2]), 'FL': ('twc_FL_c', *twc.V['FL_c'][:2]), 'RL': ('twc_RL_c', *twc.V['RL_c'][:2])}
SAME = {**{t: 'A' for t in ('P05R', 'P06R', 'P07R', 'P09r', 'P10r', 'P10f', 'P11r', 'P11f')}, 'P07L': 'B', 'P09f': 'B', 'P05L': 'FL', 'P08f': 'FL', 'P08r': 'RL', 'P06L': 'RL'}
JOB = {'A': [('S2', 'P09r'), ('S2', 'P11r'), ('S5a', 'P05R'), ('D1', 'P09r'), ('U2', 'P09r'), ('D1', 'P11r'), ('S5a', 'P06R'), ('S1', 'P09r')], 'B': [('S2', 'P09f'), ('S4', 'P09f'), ('D1', 'P09f')],
       'FL': [(c, 'P05L') for c in ('S5b', 'S2', 'S4', 'D1', 'S3', 'U1', 'S5a', 'S1', 'D2', 'U2')], 'RL': [(c, 'P08r') for c in ('S2', 'D1', 'S5b', 'U2', 'U1', 'S4', 'S5a', 'S1', 'S3', 'D2')]}


def pick(runs):
    """highest failure load that a second run confirms within 3 %; the highest one if none is confirmed"""
    r=sorted(runs,reverse=True); return next((a for a,b in zip(r,r[1:]) if a<=1.03*b),r[0])


def main(m):
    name, ids, ov = MODEL[m]
    p = cap.params(); L = jl.all_cases(); J = jr.reduce_one(name, ids, ov, lc=5.5, obs=m in 'AB')
    out = dict(model=name, tenons=ov, stiffness_fe_Nmm_rad={}, cases=[]); f = jr.HERE.parent/f'fea/joint/v2_{m}.json'
    if f.exists(): out = json.loads(f.read_text())
    for k, jid in enumerate(ids):
        v = []
        for s in (1, -1):
            el = J.path(cap.loadq(J, {jid: np.array([0, 0, 0, 0, s*1e3, 0.])}), elastic=True)['el']
            v.append(1/(el['theta']/1e6-cap.beam_corr(J, k)))
        out['stiffness_fe_Nmm_rad'][jid] = float('%.4g' % min(v))
    f.write_text(json.dumps(out, indent=1)); print(out['stiffness_fe_Nmm_rad'], flush=True)
    v1 = {(r['case'].split()[0], r['end']): float(r['util_mean']) for r in csv.DictReader(open(jr.HERE.parent/'fea/joint/utilisation_static.csv'))}
    for c, t in JOB[m]:
        if any(x['case'] == c and x['end'] == t for x in out['cases']): continue
        t0 = time.time(); key = next(k for k in L if k.split()[0] == c)
        q = cap.loadq(J, {i: L[key][i] for i in ids} if len(ids) > 1 else {ids[0]: L[key][t]}); runs = []; best = None
        for g in (1.15, 1.2, 1.09):
            R = J.path(q, S=p['S'], Gf=p['Gf'], pcap=p['pcap'], grow=g); lam = R['peak']; mode = 'glue line'
            for n, r in enumerate(J.rails):
                st = cap.cal.tenon_stress(r, R['sec'][:, n]); h = R['hist'][:, 1]
                if (st >= p['MOR']).any():
                    x = float(h[:int(np.argmax(st >= p['MOR']))+1].max())
                    if x < lam: lam, mode = x, 'tenon rupture'
            runs.append(round(float(lam), 4))
            if best is None or lam > best[0]: best = (float(lam), mode)
            if 1/best[0] < .75*v1[(c, t)]: break       # plausible gain over version 1; otherwise confirm with another step size
        out['cases'].append(dict(case=c, end=t, joints=[jr.JO[i]['id'] for i in (ids if len(ids) > 1 else [t])], load_factor=round(pick(runs), 3), use_raw=round(1/pick(runs), 3), mode=best[1], runs=runs, use_v1=v1[(c, t)]))
        f.write_text(json.dumps(out, indent=1)); print(out['cases'][-1], '%.0f s' % (time.time()-t0), flush=True)


if __name__ == '__main__':
    for a in sys.argv[1:]: main(a)
