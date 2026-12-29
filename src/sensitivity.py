"""Monte Carlo, tornado and tolerance study on the beam-frame model (global_frame.py). usage: sensitivity.py [n_samples] [reuse | allforces] ; 'reuse' keeps the moments of the last run and only applies new joint strengths ; writes fea/global/sensitivity.json
Each case is counted twice: 'cases' with the bending moment alone, 'all_forces' with bending, twist, pull and shear together (needs fea/joint/utilisation_static_v2.csv from joint_report.py). 'allforces' only repeats that second count from the saved moments."""
import os, sys, json, csv, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.stats as ss, global_frame as gf, frame3d as f3, chair_params as cp, stability as sb
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JT = gf.JT; CASES = ['S1', 'S2', 'S4', 'S5a', 'S5b', 'D2', 'U1', 'U2', 'S3', 'D1']; STATIC = ('S1', 'S2', 'S3', 'S4', 'S5a', 'S5b')
def calib():
    p = ROOT+'/fea/global/frame_calibration.json'
    if os.path.exists(p): return json.load(open(p))['values']
    return {**{'kb_'+j: 6e6 for j in JT}, 'kw_all': 5e6, 'seat_rot': 1e6, 'kax_ksh': 2e4, 'kt': 1e6}
def compression_side(case, j):
    """'low' or 'up': which shoulder is pressed in this case (sign of the moment in the solid model)"""
    global _sgn
    if '_sgn' not in globals(): _sgn = json.load(open(ROOT+'/fea/global/solid_h10.json'))
    m = _sgn[case]['joints'][j]['M'][2]; return 'low' if (m > 0) == (j[-1] in 'Lr') else 'up'
def capacity():
    """estimated mean bending strength per case and joint (N.m), table per joint, source. 'low' / 'up' = which shoulder of the rail end is pressed ('up' is the + direction in fea/joint_capacity.json)"""
    d = json.load(open(ROOT+'/fea/joint_capacity.json')); tab = {j: dict(low=float(d[gf.JID[j]]['M_mean_minus_Nm']), up=float(d[gf.JID[j]]['M_mean_plus_Nm'])) for j in JT}
    return {c: np.array([tab[j][compression_side(c, j)] for j in JT]) for c in CASES}, tab, 'fea/joint_capacity.json (Version 3 loose twin tenons + structural epoxy, conservative Kasal baseline x 0.80, not tested)'
V0 = calib(); KBF = np.array([V0['kb_'+j] for j in JT]); GM = np.exp(np.log(KBF[:6]).mean()); CAP, CAPTAB, CAPSRC = capacity()
_CJ_MW = json.load(open(ROOT+'/fea/joint/calibration.json'))['sd']['model_within']
# Harmonize joint strength uncertainty with SD2 in joint_report.py: sqrt(model_within^2 + 0.15^2 + 0.15^2 + 0.10^2 + 0.10^2)
# so total per-joint log-SD = hypot(cap_sd, cj_sd=0.10) matches SD2 exactly.
_SD2 = float(np.sqrt(_CJ_MW**2 + 0.15**2 + 0.15**2 + 0.10**2 + 0.10**2))
_CAP_SD = float(np.sqrt(max(_SD2**2 - 0.10**2, 0.01)))
VAR = {   # name: (median, type, spread, text)
 'E': (13000., 'logn', .16, 'E along the grain, N/mm2, CoV 16 %'), 'rho': (690., 'norm', .10, 'density, kg/m3, CoV 10 %'), 'sec': (30., 'abs', .10, 'member section, mm, s.d. 0.1'),
 'kj': (3.4e6, 'logn', .74, 'joint rotational stiffness, N.mm/rad, 90 % range 1.0e6 to 11.5e6: range of published tests on single tenons times 1.4, the gain of the twin tenons in the joint model'), 'theta': (10., 'abs', .15, 'lean angle, deg, s.d. 0.15'), 'dx': (0., 'abs', 10., 'load position sideways, mm, s.d. 10 (test), 30 (daily use)'), 'dz': (0., 'abs', 10., 'load position front to back, mm, s.d. 10'),
 'cap': (1., 'logn', round(_CAP_SD, 4), f'chair-wide joint strength relative to its mean, log-SD {_CAP_SD:.3f} (combined with per-joint 0.10 -> total SD2 = {_SD2:.3f}, matching 5th-percentile factor in joint_report.py)')}
def springs(kj, jf=None): f = kj/GM; jf = np.ones(14) if jf is None else jf; b = dict(f3.K); s = min(1., f**.5); b['kax'] = b['ksh'] = max(V0['kax_ksh'], 2e4*s); b['kt'] = V0['kt']*s; return gf.kset({j: KBF[i]*f*jf[i] for i, j in enumerate(JT)}, V0['kw_all']*f, b), V0['seat_rot']*s
def one(p, cases=CASES, detail=False):
    k, sf = springs(p['kj'], p.get('jf')); out = {}
    for c in cases:
        ddx = p['dx']*(3 if c[0] == 'U' else 1); fr, r, s = gf.case(c, theta=p['theta'], k=k, sec=p['sec'], E=p['E'], G=1100*p['E']/13000, dx=ddx, dz=p['dz'], pdelta=1, seat_fix=sf); M = gf.moments(s); u = fr.u[fr.jn['P07'][.5]*6:][:3]; ms = max(gf.member_stress(fr).values()); out[c] = ([M[j] for j in JT], float(np.hypot(u[0], u[2])), float(ms))
    return out
def sample(n, seed=95):
    q = ss.qmc.LatinHypercube(len(VAR)+28, seed=seed).random(n); z = ss.norm.ppf(np.clip(q, 1e-6, 1-1e-6)); P = []
    for a in z:
        a = a.copy(); a[1] = .5*a[0]+np.sqrt(.75)*a[1]; p = {}                                                       # density and E correlated 0.5
        for i, (k, (m, t, s, _)) in enumerate(VAR.items()): p[k] = m*np.exp(s*a[i]) if t == 'logn' else m*(1+s*a[i]) if t == 'norm' else m+s*a[i]
        p['jf'] = np.exp(.25*a[8:22]); p['cj'] = np.exp(.10*a[22:36]); P.append(p)
    return P
def nominal(): return {k: v[0] for k, v in VAR.items()}
def tolerance():
    """influence of manufacturing errors on the four feet (rocking gap), the lean and locked-in moments; nominal stiffness"""
    k, sf = springs(VAR['kj'][0]); names = ('P01', 'P02', 'P03', 'P04')
    def base(): fr = f3.chair(k=k, seat_fix=sf); fr.bc = []; return fr
    def solve(extra, hold):
        fr = base(); n = fr.post; fr.bc = hold(n); fr.extra = extra(fr); fr.solve(); return fr
    det = lambda n: [(n['P01']['foot'], 0), (n['P01']['foot'], 1), (n['P01']['foot'], 2), (n['P02']['foot'], 1), (n['P02']['foot'], 2), (n['P03']['foot'], 1)]     # statically determinate
    def misfit(tag, dof, val):
        def f(fr):
            e = np.zeros(len(fr.X)*6)
            for a, b, R, kk, t in fr.sp:
                if t == tag: T = np.kron(np.eye(2), R); d = np.zeros(6); d[dof] = val; q = T.T@(kk*d); e[b*6:b*6+6] += q; e[a*6:a*6+6] -= q
            return e
        return f
    rock = lambda fr: fr.u[fr.post['P04']['foot']*6+1]; top = lambda fr: fr.u[fr.jn['P07'][.5]*6]; seat = lambda fr: fr.u[fr.jn['P05'][.5]*6]
    out = dict(angle={}, length={}); deg = np.radians(.1)
    for j in JT:
        r = {}
        for nm, dof, val in (('strong', 5, deg), ('weak', 4, deg), ('twist', 3, deg), ('length', 0, .1)): fr = solve(misfit(j, dof, val), det); M = gf.moments(fr.spring_forces()); r[nm] = dict(rock_mm=float(rock(fr)), lean_deg=float(np.degrees(seat(fr)/430)), locked_Nm=max(M.values()))
        out['angle'][j] = r
    # twist stiffness of the frame: lift one foot by 1 mm, others held vertically
    fr = base(); n = fr.post; fr.bc = det(n)+[(n['P04']['foot'], 1)]; e = np.zeros(len(fr.X)*6); e[n['P04']['foot']*6+1] = 1e9; fr.extra = e; fr.solve(); ktw = float(1e9*(1-fr.u[n['P04']['foot']*6+1])); M = gf.moments(fr.spring_forces()); out['twist_stiffness_N_per_mm'] = ktw; out['twist_moment_Nm_per_mm'] = max(M.values())
    # Monte Carlo of the rocking gap
    rng = np.random.default_rng(1); N = 20000; res = {}
    for nm, sa, sl in (('good jig (angle s.d. 0.05 deg, lengths s.d. 0.1 mm)', .05, .1), ('ordinary (angle s.d. 0.1 deg, lengths s.d. 0.2 mm)', .10, .2)):
        g = np.zeros(N); le = np.zeros(N)
        for j in JT:
            for q, s in (('strong', sa), ('weak', sa), ('twist', sa), ('length', sl)): a = rng.normal(0, s/.1, N); g += a*out['angle'][j][q]['rock_mm']; le += a*out['angle'][j][q]['lean_deg']
        gl = np.sqrt(g**2)*0+g+rng.normal(0, sl, (N, 4))@np.array([1, -1, -1, 1]); res[nm] = dict(rock_gap_p50=float(np.percentile(abs(gl), 50)), rock_gap_p95=float(np.percentile(abs(gl), 95)), without_leg_error_p95=float(np.percentile(abs(g), 95)), lean_sd_deg=float(le.std()))
    out['rocking'] = res
    fr, r, sf_ = gf.case('U1', k=k, q=.7271, seat_fix=sf); out['foot_loads_80kg'] = gf.feet(fr, r)
    # seat swelling against front and rear rail: tilted seat P12 overlaps P05/P06 only on the left ~100 mm (e in [15, 114], t <= 0.35), clearing above the rails on the right
    d0 = cp.derived(); w_ov = float((cp.H_LEG - d0['seat_left'][0]) / np.tan(np.radians(cp.THETA)))
    t_lim = min(1.0, w_ov / cp.SPAN + 0.05)
    fr = base(); fr.bc = det(fr.post)
    for q, s in (('P05', 1), ('P06', -1)):
        nd = [v for t, v in fr.jn[q].items() if t <= t_lim] or list(fr.jn[q].values())
        for v in nd: fr.load(v, [0, 0, s*1000/len(nd), 0, 0, 0])
    fr.solve(); open_ = np.mean([fr.u[v*6+2] for t, v in fr.jn['P05'].items() if t <= t_lim])-np.mean([fr.u[v*6+2] for t, v in fr.jn['P06'].items() if t <= t_lim]); M = gf.moments(fr.spring_forces()); kf = 1000/open_; o = dict(frame_stiffness_N_per_mm=float(kf), total_gap_mm=2*cp.SEAT_GAP, overlap_width_mm=round(w_ov, 1), design_mc_max_percent=cp.MC_MAX)
    dp = cp.SPAN-2*cp.SEAT_GAP; ks = 820.*w_ov*30/dp; o['seat_stiffness_N_per_mm'] = float(ks)                 # flat sawn: tangential direction runs front to back, bearing on the left overlap width w_ov
    for nm, b in (('flat sawn (chosen), 0.38 % per 1 % moisture', cp.K_T),):
        f = dp*b/(1/kf+1/ks); o[nm] = dict(MC_at_which_gap_closes=cp.SEAT_MC+2*cp.SEAT_GAP/(dp*b), MC_rise_to_close_gap=2*cp.SEAT_GAP/(dp*b), force_per_extra_percent_N=float(f), worst_joint_moment_per_extra_percent_Nm=float(f/1000*max(M.values())), worst_joint=max(M, key=M.get))
    out['seat_gap'] = o; return out
PAIRS = [('J01', ('P05L', 'P08f')), ('J03', ('P06L', 'P08r'))]+[(gf.JID[j], (j,)) for j in JT if j not in ('P05L', 'P08f', 'P06L', 'P08r')]          # two rails in one shared corner count together, as in joint_report.py
KSN = 0.0802; LEFT = dict(D1=1-KSN*np.log10(25000), D2=1-KSN*np.log10(20000))                                                                       # share of the strength left after the load cycles, as in global_summary.py
def all_forces(M, rel, nom):
    """share of the simulated chairs with at least one overloaded joint when bending, twist, pull and shear act together.
    The median chair gets the use with all end forces of joint_report.py (utilisation_static_v2.csv). In a random chair the bending part of that use changes by as much as the bending moment changes in the beam model;
    the part from twist, pull and shear stays the same (it follows the loads, and their size is fixed). The sum is divided by the random joint strength.
    A pure ratio of the moments was tried too: same shares within 3 points, except in S5b and D2, where it fails because a joint with almost no bending in the median chair (J02, J10) gets a huge ratio.
    'larger' = larger of beam and solid model (as in joints.md), 'solid' = solid model where it was calculated"""
    rows = list(csv.DictReader(open(ROOT+'/fea/joint/utilisation_static_v2.csv'))); out = {}; ix = {j: i for i, j in enumerate(JT)}; keepu = {}
    pick = dict(larger=lambda r: float(r['util_mean']), solid=lambda r: float(r['util_mean_solid_forces'] or r['util_mean']))
    for w, f in pick.items():
        U = {(r['case'].split()[0], r['joint']): f(r) for r in rows}; q = {}
        for c in CASES:
            us = np.empty((len(rel), len(PAIRS)))
            for i, (g, js) in enumerate(PAIRS): k = [ix[j] for j in js]; b0 = (np.array([nom[c][j] for j in js])/CAP[c][k]).sum(); bs = M[c][:, k]/CAP[c][k]; us[:, i] = np.maximum(U[(c, g)]+bs.sum(1)-b0, 0)*(bs/rel[:, k]).sum(1)/bs.sum(1)
            a = us.max(1)/LEFT.get(c, 1.); n = np.bincount(us.argmax(1), minlength=len(PAIRS))/len(a); q[c] = dict(share_overloaded=float((a > 1).mean()), use_p5_50_95=np.percentile(a, [5, 50, 95]).tolist(), governing={PAIRS[i][0]: float(n[i]) for i in np.argsort(-n)[:3]}); keepu[(w, c)] = a
        q['any_static_test'] = float((np.max([keepu[(w, c)] for c in STATIC], 0) > 1).mean()); out[w] = q
    bl = {}                                                                 # bending alone, for comparison, D1 and D2 also against the strength left after the load cycles
    for c in CASES: a = (M[c]/(CAP[c][None]*rel)).max(1)/LEFT.get(c, 1.); bl[c] = dict(share_overloaded=float((a > 1).mean()), use_p5_50_95=np.percentile(a, [5, 50, 95]).tolist())
    out['bending_only'] = bl
    return dict(n=len(rel), note='share of the simulated chairs in which at least one joint is overloaded, bending, twist, pull and shear together; D1 and D2 against the strength left after the load cycles', **out)
def show(q):
    for w in ('larger', 'solid'): print('all end forces,', w, {c: f"{100*v['share_overloaded']:.1f} %" for c, v in q[w].items() if c != 'any_static_test'}, 'any static test %.1f %%'%(100*q[w]['any_static_test']))
if __name__ == '__main__':
    if 'allforces' in sys.argv:
        Q = ROOT+'/fea/global/sensitivity.json'; T = json.load(open(Q)); Z = np.load(ROOT+'/fea/global/work/mc.npz'); T['all_forces'] = all_forces({c: Z['M_'+c] for c in CASES}, Z['relative_strength'], {c: T['nominal'][c]['M'] for c in CASES}); show(T['all_forces']); json.dump(T, open(Q, 'w'), indent=1); sys.exit()
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000; t = time.time(); print('joint strength source:', CAPSRC); nom = nominal(); base = one(nom); print('nominal largest moments', {c: (JT[int(np.argmax(v[0]))], round(max(v[0]), 1), 'sway %.1f mm'%v[1], 'stress %.0f'%v[2]) for c, v in base.items()})
    P = sample(n); W = ROOT+'/fea/global/work/mc.npz'
    if 'reuse' in sys.argv and os.path.exists(W) and len(np.load(W)['cap']) == n: Z = np.load(W); M, U, S = ({c: Z[f'{q}_{c}'] for c in CASES} for q in 'MUS'); print('moments taken from the last Monte Carlo run')
    else:
        with Pool(4) as pool: R = pool.map(one, P, chunksize=20)
        M = {c: np.array([r[c][0] for r in R]) for c in CASES}; U = {c: np.array([r[c][1] for r in R]) for c in CASES}; S = {c: np.array([r[c][2] for r in R]) for c in CASES}
    rel = np.array([p['cap'] for p in P])[:, None]*np.array([p['cj'] for p in P]); cap = {c: CAP[c][None]*rel for c in CASES}; out = dict(n=n, capacity_source=CAPSRC, capacity_table=CAPTAB, capacity_by_case={c: dict(zip(JT, CAP[c].round(2).tolist())) for c in CASES}, variables={k: dict(median=v[0], spread=v[2], text=v[3]) for k, v in VAR.items()}, cases={}, nominal={c: dict(M=dict(zip(JT, v[0])), sway=v[1], stress=v[2]) for c, v in base.items()})
    for c in CASES:
        m = M[c].max(1); ut = (M[c]/cap[c]).max(1); w = np.bincount((M[c]/cap[c]).argmax(1), minlength=14); out['cases'][c] = dict(moment_p5_50_95=np.percentile(m, [5, 50, 95]).tolist(), util_p5_50_95=np.percentile(ut, [5, 50, 95]).tolist(), prob_overload=float((ut > 1).mean()), sway_p5_50_95=np.percentile(U[c], [5, 50, 95]).tolist(), member_stress_p5_50_95=np.percentile(S[c], [5, 50, 95]).tolist(), governing={JT[i]: float(w[i]/n) for i in np.argsort(-w)[:3]}, joint_p95=dict(zip(JT, np.percentile(M[c], 95, axis=0).round(2).tolist())))
        v = {k: np.array([p[k] for p in P]) for k in VAR}; out['cases'][c]['rank_correlation_util'] = {k: float(ss.spearmanr(v[k], ut)[0]) for k in VAR}; out['cases'][c]['rank_correlation_sway'] = {k: float(ss.spearmanr(v[k], U[c])[0]) for k in VAR if k != 'cap'}
        q = out['cases'][c]; print(f"{c:4s} max joint moment 5/50/95 % {np.round(q['moment_p5_50_95'],1)} N.m  utilisation {np.round(q['util_p5_50_95'],2)}  P(moment > strength) {q['prob_overload']:.4f}  sway {np.round(q['sway_p5_50_95'],1)} mm  governing {q['governing']}")
    allu = np.max([(M[c]/cap[c]).max(1) for c in STATIC], 0); out['prob_any_static_test'] = float((allu > 1).mean()); np.savez_compressed(ROOT+'/fea/global/work/mc.npz', **{f'M_{c}': M[c].astype(np.float32) for c in CASES}, **{f'U_{c}': U[c].astype(np.float32) for c in CASES}, **{f'S_{c}': S[c].astype(np.float32) for c in CASES}, relative_strength=rel.astype(np.float32), **{k: np.array([p[k] for p in P]) for k in VAR})
    out['all_forces'] = all_forces(M, rel, {c: dict(zip(JT, v[0])) for c, v in base.items()}); show(out['all_forces'])
    # tornado: one variable at a time at its 5 % and 95 % value
    T = {}; z = 1.645
    for k, (m, t_, s, _) in VAR.items():
        r = []
        for sg in (-1, 1):
            p = dict(nom); p[k] = m*np.exp(sg*z*s) if t_ == 'logn' else m*(1+sg*z*s) if t_ == 'norm' else m+sg*z*s; o = one(p); cc = p['cap']; r.append(dict(value=p[k], util={c: max(np.array(o[c][0])/CAP[c])/cc for c in CASES}, sway={c: o[c][1] for c in CASES}, en1022_sideways=sb.en1022(p['theta'] if k == 'theta' else None, p['rho']*1e-9)['Sideways, lean side (7.3.4)']['net_Nm']))
        T[k] = r
    p = dict(nom); p['theta'] = 9.5; o = one(p); T['theta_9.5'] = [dict(value=9.5, util={c: max(np.array(o[c][0])/CAP[c]) for c in CASES}, sway={c: o[c][1] for c in CASES})]*2
    out['tornado'] = T; out['tornado_nominal'] = dict(util={c: max(np.array(base[c][0])/CAP[c]) for c in CASES}, sway={c: base[c][1] for c in CASES})
    for k, r in T.items(): print(f"tornado {k:9s} S5a util {r[0]['util']['S5a']:.2f} .. {r[1]['util']['S5a']:.2f} | S2 util {r[0]['util']['S2']:.2f} .. {r[1]['util']['S2']:.2f} | U1 sway {r[0]['sway']['U1']:.1f} .. {r[1]['sway']['U1']:.1f}")
    # joint stiffness sweep
    out['stiffness_sweep'] = {f'{kj:g}': {c: dict(M=dict(zip(JT, v[0])), sway=v[1]) for c, v in one({**nom, 'kj': kj}).items()} for kj in (5e5, 1e6, 2e6, 4e6, 8e6, 2e7)}
    for kj, v in out['stiffness_sweep'].items(): print('joint stiffness', kj, {c: (max(q['M'], key=q['M'].get), round(max(q['M'].values()), 1), round(q['sway'], 1)) for c, q in v.items()})
    out['tolerance'] = tolerance(); q = out['tolerance']; print('twist stiffness %.1f N per mm of foot gap, %.2f N.m locked per mm'%(q['twist_stiffness_N_per_mm'], q['twist_moment_Nm_per_mm'])); print(json.dumps(q['rocking'], indent=1)); print(json.dumps(q['seat_gap'], indent=1)); print('foot loads 80 kg', q['foot_loads_80kg']); 
    for j, r in q['angle'].items(): print(j, {a: (round(b['rock_mm'], 3), round(b['lean_deg'], 3), round(b['locked_Nm'], 2)) for a, b in r.items()})
    json.dump(out, open(ROOT+'/fea/global/sensitivity.json', 'w'), indent=1); print('samples', n, 'time %.0f s'%(time.time()-t))
