"""Twin-tenon joints under the COMPLETE set of rail-end forces (pull, two shears, torsion, two bending moments) taken from the solid model of the whole chair.
All six forces grow together until the calibrated joint model fails.  At a shared corner both rails are loaded at the same time.
usage: joint_twin_combined.py <model A|B|FL|RL> <case> ...   (cases must exist in fea/global/solid_h10.json) | table
writes fea/joint/combined_<model>.json and, with 'table', fea/joint/combined.csv
use = 1 / (0.80 x failure load factor): 0.80 is the reduction from the comparison with the published twin-tenon tests (joint_twin_valid.py)."""
import os
[os.environ.__setitem__(k, '1') for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import sys, json, csv, time, hashlib
import numpy as np
import joint_twin as tw
import joint_twin_corner as twc
import joint_capacity as cap, joint_real as jr, joint_loads as jl
FACTOR = 0.80
ROOT = tw.HERE.parent
MODEL = {'A': ('twin_2', ['P06R'], tw.V[2][2]), 'B': ('twin_6', ['P07L'], tw.V[6][2]), 'FL': ('twc_FL_c', *twc.V['FL_c'][:2]), 'RL': ('twc_RL_c', *twc.V['RL_c'][:2])}
OPTION = {'RL_t': ('twc_RL_t', *twc.V['RL_t'][:2])}          # not built, see joint_twin_corner.py; result only in combined_RL_t.json
JOBS = {'RL_t': ['P08r'], 'A': ['P09r', 'P11r', 'P05R', 'P06R', 'P11f'], 'B': ['P09f'], 'FL': ['P05L'], 'RL': ['P08r']}
JID = {t: jr.JO[t]['id'] for t in jr.JO}
KEEP_SUM = {('S2', 'P05R')}      # lightly loaded joint for which the solver did not settle within 8 minutes: the safe-side sum is kept
LIGHT = .15          # below this share of the mean the sum of single-load shares is used instead of the full model


def linear(v, m, ref):
    """sum of the single-load use factors, on the safe side: twin-tenon strength for the bending moments, the lower single-tenon values (version 1) for pull, twist and shear"""
    c = dict(cap.pure_table()[(m, ref)]); f = {'A': ('twin_2', None), 'B': ('twin_6', None), 'FL': ('twincorner_FL_c', ref), 'RL': ('twincorner_RL_c', ref)}[m]
    d = json.loads((tw.OUT/(f[0]+'.json')).read_text()); g = (lambda s: d[s]['capacity']) if f[1] is None else (lambda s: d[f'{ref} {s}'][0])
    c['strong, top compressed (+)'], c['strong, bottom compressed (-)'] = g('strong+'), g('strong-')
    if m == 'A': c['weak (+)'], c['weak (-)'], c['withdrawal'] = g('weak+'), g('weak-'), g('withdrawal')
    return cap.linear(v, c)


def end_forces(case, tag, src='solid_h10.json'):
    """[N, Vy, Vt, T, Mt, My] in N and N.mm, axes of joint_core.  The solid model stores the force of the post on the rail, the joint model needs the opposite one"""
    r = json.load(open(ROOT/'fea/global'/src))[case]['joints'][tag]
    return jl.local(tag, -np.r_[r['F'], np.array(r['M'])*1e3])


def main(m, cases):
    name, ids, ov = {**MODEL, **OPTION}[m]
    p = cap.params()
    J = jr.reduce_one(name, ids, ov, lc=5.5, obs=m in 'AB')
    f = tw.OUT/f'combined_{m}.json'
    for c in cases:
        for t in JOBS[m]:
            tags = ids if len(ids) > 1 else [t]
            v = {q: end_forces(c, q) for q in tags}
            key = hashlib.md5(json.dumps({q: np.round(x, 0).tolist() for q, x in v.items()}).encode()).hexdigest()[:10]
            out = json.loads(f.read_text()) if f.exists() else {}
            old = out.get(f'{c} {t}', {})
            if old.get('key') == key and not (old['mode'].startswith('light') and old['use_of_mean'] >= LIGHT and (c, t) not in KEEP_SUM): continue
            fo = {JID[x]: dict(zip(('N_N', 'Vy_N', 'Vt_N', 'T_Nm', 'M_strong_Nm', 'M_weak_Nm'), [round(float(a), 1) for a in y/[1, 1, 1, 1e3, 1e3, 1e3]])) for x, y in v.items()}
            if len(ids) == 1 and ((ul := linear(v[t], m, ids[0])/FACTOR) < LIGHT or (c, t) in KEEP_SUM):
                out[f'{c} {t}'] = dict(case=c, end=t, joints=[JID[t]], forces=fo, use_of_mean=round(ul, 3), mode='light load: sum of single-load shares, safe side', key=key); f.write_text(json.dumps(out, indent=1)); print(c, JID[t], 'light load, use below %.2f' % ul, flush=True); continue
            t0 = time.time()
            q = cap.loadq(J, v if len(ids) > 1 else {ids[0]: v[t]})
            (lam, mode), R, st = cap.fail(J, q, p)
            r = dict(case=c, end=t, joints=[JID[x] for x in tags], forces=fo,
                     load_factor_raw=round(float(lam), 3), use_of_mean=round(1/(FACTOR*float(lam)), 3), mode=mode, runs=[round(x, 3) for x in R['runs']], tenon_edge_stress_at_failure=round(max(st), 1), key=key)
            if m in 'AB': r['post_wood_at_load'] = {k: round(x, 2) for k, x in cap.wood(J, q, 1., R, p).items()}
            out = json.loads(f.read_text()) if f.exists() else {}
            out[f'{c} {t}'] = r
            f.write_text(json.dumps(out, indent=1))
            print(c, r['joints'], 'use of the mean %.2f' % r['use_of_mean'], mode, r['runs'], r.get('post_wood_at_load'), '%.0f s' % (time.time()-t0), flush=True)


def table():
    rows = []
    for m in MODEL:
        f = tw.OUT/f'combined_{m}.json'
        for r in (json.loads(f.read_text()).values() if f.exists() else []):
            a = r['forces'][JID[r['end']]]
            rows.append(dict(case=r['case'], joint=JID[r['end']], loaded_together_with=' '.join(x for x in r['joints'] if x != JID[r['end']]), **a, use_of_mean=r['use_of_mean'], mode=r['mode']))
    rows.sort(key=lambda r: (r['case'], -r['use_of_mean']))
    with open(tw.OUT/'combined.csv', 'w', newline='') as h:
        w = csv.DictWriter(h, rows[0]); w.writeheader(); w.writerows(rows)
    [print(r) for r in rows]


if __name__ == '__main__':
    table() if sys.argv[1] == 'table' else main(sys.argv[1], sys.argv[2:])
