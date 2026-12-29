"""Wood around the twin tenons at the calculated failure moment: rib between the two tenons, side walls, blind wall, cover above open-end mortises, tenon bending.
Stresses in the post are averages over spheres of 3 mm radius, from the elastic state of the joint model scaled to the failure moment.
usage: joint_twin_wood.py [A B FL RL]   -> fea/joint/twin_wood.json"""
import os
[os.environ.__setitem__(k, '1') for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import sys, json, time
import numpy as np
import joint_twin as tw
import joint_twin_corner as twc
import joint_capacity as cap, joint_real as jr
MODEL = {'A': ('twin_2', ['P06R'], tw.V[2][2]), 'B': ('twin_6', ['P07L'], tw.V[6][2]), 'FL': ('twc_FL_c_wood', *twc.V['FL_c'][:2]), 'RL': ('twc_RL_c_wood', *twc.V['RL_c'][:2])}


def region(J, k):
    """name of the zone of every observation point with respect to rail k"""
    r = J.rails[k]; P = J.oP; x = r['dir'] == 'x'
    s = r['sgn']*(P[:, 0] if x else P[:, 2]); t = (P[:, 2] if x else P[:, 0])-r['OFF']
    depth = 15.-s                                            # from the post face into the post
    ym = r['yc']-r['h']/2+r['LO']+r['H']/2; y = P[:, 1]-ym; inh = np.abs(y) <= r['H']/2; a, b = r['TW']/2-r['T']/2, r['TW']/2+r['T']/2
    n = np.full(len(P), 'elsewhere', dtype=object)
    ind = (depth >= 0) & (depth <= r['MD'])
    n[ind & inh & (np.abs(t) < a)] = 'rib'
    n[ind & inh & (np.abs(t) > b)] = 'side walls'
    n[(depth > r['MD']) & inh] = 'blind wall'
    n[ind & (y > r['H']/2)] = 'above the tenons'
    n[ind & (y < -r['H']/2)] = 'below the tenons'
    return n


def main(m):
    t0 = time.time(); name, ids, ov = MODEL[m]; p = cap.params(); J = jr.reduce_one(name, ids, ov, lc=5.5, obs=True); f = tw.OUT/'twin_wood.json'
    for k, jid in enumerate(ids):
        z = region(J, k)
        for lab, sg in (('plus', 1e3), ('minus', -1e3)):
            q = cap.loadq(J, {jid: np.array([0, 0, 0, 0, sg, 0.])}); (lam, mode), R, st = cap.fail(J, q, p)
            el = R['el']; r = np.zeros(3*J.ng+J.nc); r[3*J.ng:] = el['p']*J.A[J.ci]*lam; s = jr.post_stress(J, q, lam, r)
            s90 = (s[:, 1]+s[:, 2])/2+np.hypot((s[:, 1]-s[:, 2])/2, s[:, 5]); tl = np.hypot(s[:, 3], s[:, 4]); tr = np.abs(s[:, 5])
            et, eb = cap.edge_forces(J, R['best']['D'], R['best']['d'], k); rr = J.rails[k]
            o = dict(joint=jid, id=jr.JO[jid]['id'], direction=lab, M_raw_Nm=round(float(lam), 1), mode=mode, tenon_edge_stress=round(st[k], 1), edge_force_top_N=round(et), edge_force_bottom_N=round(eb),
                     zones={g: dict(tension_across_grain=round(float(s90[z == g].max()), 2), shear_along_grain=round(float(tl[z == g].max()), 2), rolling_shear=round(float(tr[z == g].max()), 2)) for g in dict.fromkeys(z.tolist()) if (z == g).any()})
            if jr.JO[jid]['type'] == 'B' or jid in ('P05L', 'P08f', 'P07L'):
                cov = rr['h']-rr['LO']-rr['H']; A = 2*cov*rr['LEN']+cov*(rr['TW']+rr['T'])       # plug above the pair: two side planes and the end plane
                o['cover'] = dict(cover_mm=cov, shear_area_mm2=round(A), strength_N=round(A*13.), force_N=round(et))
            d = json.loads(f.read_text()) if f.exists() else {}; d[f'{jid} {lab}'] = o; f.write_text(json.dumps(d, indent=1)); print(json.dumps(o), '%.0f s' % (time.time()-t0), flush=True)


if __name__ == '__main__':
    for a in sys.argv[1:] or MODEL: main(a)
