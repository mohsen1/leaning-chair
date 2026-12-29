"""Check of the twin-tenon model against published tests.
Hajdarevic et al. 2020, BioResources 15(4) 8249-8267: beech corners, factory made, closing load, lever 205.06 mm.
 single: members 50 x 30, one tenon 10 x 30, flush post end;  double: members 50 x 40, two tenons 8 x 34 at 16 mm centres (16 read from figure 1b), post overhangs 30 mm.
The strength level of that factory fit is higher than the level used for our chair, so the RATIO double / single is compared, at two bond levels.
usage: joint_twin_valid.py 20 | 30      -> fea/joint/twin_validation_<length>.json"""
import sys, json, time
import joint_twin as tw                 # twin-capable joint_core
import numpy as np, joint_core as jc, joint_capacity as cap, joint_calib as cal

TEST = {20: dict(single=[204.13, 268.88, 223.74, 177.42, 209.78, 217.02], double=[350.42, 304.60, 375.29, 390.09, 362.32, 385.45]),
        30: dict(single=[288.27, 295.11, 286.70, 245.69, 243.31], double=[336.06, 377.78, 508.49, 430.27, 414.69, 340.58])}   # PVAc specimens, N.m


def joint(kind, L):
    if kind == 'single':
        post = dict(w=50., b=30., y0=-125., y1=25., fix_top=False)
        rail = dict(dir='x', sgn=1, b=30., h=50., yc=0., T=10., H=30., LO=10., LEN=float(L), MD=L+1., OFF=0., lr=100.)
    else:
        post = dict(w=50., b=40., y0=-125., y1=55., fix_top=False)
        rail = dict(dir='x', sgn=1, b=40., h=50., yc=0., T=8., H=34., LO=8., LEN=float(L), MD=L+1., OFF=0., lr=100., TW=16.)
    J = jc.Joint(post, [rail], lc=6., mat=jc.BEECH)
    J.ids = ['X']
    return J.slim()


if __name__ == '__main__':
    L = int(sys.argv[1])
    base = cap.params()
    c45 = np.cos(np.pi/4)
    d = .20506
    m = 1e3                              # N.mm at the crossing of the member axes per unit load factor (= 1 N.m)
    sh = 1-.025*c45/d
    f = json.load(open(tw.OUT/'calibration.json'))['chosen']['campaign_factor']['Haj']
    out = dict(source=__doc__.split('\n')[1], length=L, test_mean={k: round(float(np.mean(v)), 1) for k, v in TEST[L].items()}, test_ratio=round(float(np.mean(TEST[L]['double'])/np.mean(TEST[L]['single'])), 2), levels={})
    Js = {}
    for kind in ('single', 'double'):
        t0 = time.time()
        Js[kind] = joint(kind, L)
        print(kind, L, Js[kind].info, round(time.time()-t0), 's', flush=True)
    for lab, k in (('our chair level', 1.), ('level of these factory joints', f)):
        p = {**base, 'S': base['S']*k, 'Gf': base['Gf']*k*k, 'MOR': 105.0, 'pcap': 13. if k > 1 else base['pcap']}
        r = {}
        for kind, J in Js.items():
            q = J.lv(0, Mt=-m*sh, Vy=-m/1e3*c45/d, N=-m/1e3*c45/d)
            (lam, mode), R, st = cap.fail(J, q, p)
            r[kind] = round(float(lam), 1)
            r[kind+'_tenon_stress'] = round(max(st), 0)
            print(lab, kind, r, flush=True)
        r['ratio'] = round(r['double']/r['single'], 2)
        out['levels'][lab] = r
        (tw.OUT/f'twin_validation_{L}.json').write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
