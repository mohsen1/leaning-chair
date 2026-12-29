"""Fits the joint springs of the beam-frame model (frame3d.py) to the solid model, so that the Monte Carlo runs on a frame that behaves like the solid.
usage: global_calib.py solid_h10.json ; writes fea/global/frame_calibration.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, global_frame as gf, frame3d as f3, chair_params as cp
from scipy.optimize import least_squares
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JT = gf.JT
CASES = ['S1', 'S2', 'S3', 'S4', 'S5a', 'S5b', 'D1', 'D2', 'U1', 'U2']
def disp(fr): return np.r_[fr.u[fr.jn['P07'][.5]*6:][:3], fr.u[fr.jn['P05'][.5]*6:][:3], fr.u[fr.jn['P09'][.5]*6:][:3]]
def solid_vec(r): return np.array([[-r['joints'][j]['M'][1], -r['joints'][j]['M'][2]] for j in JT]), np.r_[r['disp_world_mm']['back rail centre'], r['disp_world_mm']['front rail centre'], r['disp_world_mm']['right side rail centre']]
def frame(p, key, **kw):
    kb = {j: np.exp(p[i]) for i, j in enumerate(JT)}; base = dict(f3.K); base['kax'], base['ksh'] = np.exp(p[16]), np.exp(p[16]); base['kt'] = np.exp(p[17]); return gf.case(key, k=gf.kset(kb, np.exp(p[14]), base), seat_fix=np.exp(p[15]), **kw)
P0 = np.r_[np.full(14, np.log(f3.K['kb'])), np.log(f3.K['kw']), np.log(1e5), np.log(6e4), np.log(1.2e6)]
def fit(D):
    keys = [k for k in CASES if k in D]; T = {k: solid_vec(D[k]) for k in keys}
    def res(p):
        o = []
        for k in keys:
            fr, r, sf = frame(p, k); M = np.array([gf.signed(sf)[j] for j in JT]); m, d = T[k]; s = 1+.1*abs(m).max(); o += [((M-m)/s).ravel(), (disp(fr)-d)/(.05*abs(d).max()+.05)]
        return np.r_[np.concatenate(o), .05*(p-P0)]
    # the fit has several local minima: start from the default springs and from stiffer side frames with a rotation-stiff seat, keep the best
    B = P0.copy(); B[:6] += np.log(2.3); B[6:14] += np.log(4.5); B[14] += np.log(5.); B[15] = np.log(8e5); B[16] = np.log(1.2e4); B[17] = np.log(1.4e5); best = None
    for x0 in (P0, B):
        s = least_squares(res, x0, bounds=(P0-3.5, P0+3.5), diff_step=1e-2, max_nfev=40); print('start', 'default' if x0 is P0 else 'stiff', 'cost %.4f' % s.cost, 'steps', s.nfev, flush=True)
        if best is None or s.cost < best.cost: best = s
    return best.x, keys, T
if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else 'solid_h10.json'; D = json.load(open(f'{ROOT}/fea/global/{f}')); p, keys, T = fit(D); names = ['kb_'+j for j in JT]+['kw_all', 'seat_rot', 'kax_ksh', 'kt']; out = dict(source=f, unit='kb, kw, kt, seat_rot N.mm/rad ; kax_ksh N/mm', values=dict(zip(names, np.exp(p).tolist())), compare={})
    print({n: '%.3g'%np.exp(v) for n, v in zip(names, p)}); print(f"{'case':5s} {'max M solid':>11s} {'frame default':>13s} {'fitted':>8s} {'rms diff default/fitted (N.m)':>30s}   back rail disp solid / default / fitted (mm)")
    for k in keys:
        m, d = T[k]; a, b = gf.case(k), frame(p, k); q = lambda sf: np.array([gf.signed(sf)[j] for j in JT]); h = lambda M: np.hypot(*M.T); A, B = q(a[2]), q(b[2]); u = lambda v: float(np.linalg.norm(v[:3])); da, db = disp(a[0]), disp(b[0])
        out['compare'][k] = dict(solid=dict(zip(JT, h(m).round(2).tolist())), frame_default=dict(zip(JT, h(A).round(2).tolist())), frame_fitted=dict(zip(JT, h(B).round(2).tolist())), disp_solid=u(d), disp_default=u(da), disp_fitted=u(db), rms_default=float(np.sqrt(((A-m)**2).mean())), rms_fitted=float(np.sqrt(((B-m)**2).mean())), feet_solid=[D[k]['reactions']['floor'+x][1] for x in ('P01', 'P02', 'P03', 'P04')], feet_fitted=gf.feet(b[0], b[1]), feet_default=gf.feet(a[0], a[1]))
        c = out['compare'][k]; print(f"{k:5s} {h(m).max():11.1f} {h(A).max():13.1f} {h(B).max():8.1f} {c['rms_default']:15.2f} / {c['rms_fitted']:.2f}               {u(d):.2f} / {u(da):.2f} / {u(db):.2f}")
    json.dump(out, open(f'{ROOT}/fea/global/frame_calibration.json', 'w'), indent=1)
