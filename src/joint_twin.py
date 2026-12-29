"""Loose twin tenons (two milled ash loose tenons side by side, bonded with slow-set structural toughened epoxy) in the calibrated joint model.
usage: joint_twin.py <variant number> ... | list      -> fea/joint/twin_<n>.json

Patches joint_core.py for:
  1. Twin tenon pairs (TW = centre distance) on BOTH post mortise and rail-end mortise (LR, MDR loose tenon embedment).
  2. Structural toughened epoxy bondline stiffness (t = 0.10 mm per cheek, G = 450 MPa, E = 1200 MPa -> ks = 4500, kn = 12000 N/mm3).
  3. Conservative cohesive strength retained from Kasal calibration (S = 5.7 MPa, Gf = 0.13 N/mm, pcap = 8.0 MPa, 0.80 twin factor)
     so epoxy's higher hardwood shear capacity acts as uncounted margin while eliminating PVAc open-time, gap-collapse, and creep hazards."""
import os
[os.environ.__setitem__(k, '1') for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import sys, json, pathlib, types, time
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent/'fea/joint'
import numpy as np

src = (HERE/'joint_core.py').read_text()
PATCH = [
    ("GLUE=dict(G=177.,E=460.,t=.05)", "GLUE=dict(G=450.,E=1200.,t=.10)"),
    ("def stadium(r,s0,s1):", "def stadium(r,s0,s1,off=None):"),
    ("c=r['OFF']; pt=lambda y,t: o.addPoint", "c=r['OFF'] if off is None else off; pt=lambda y,t: o.addPoint"),
    ("t=stadium(r,s0,s1)\n", "t=[v for o_ in ([r['OFF']] if not r.get('TW') else [r['OFF']-r['TW'],r['OFF'],r['OFF']+r['TW']] if r.get('NT')==3 else [r['OFF']-r['TW']/2,r['OFF']+r['TW']/2]) for v in stadium(r,s0,s1,o_)]\n"),
    ("if r.get('LR'): rb=o.cut(rb,stadium(r,0.,r['MDR']))[0]; bodies+=[rb,stadium(r,-r['LEN'],r['LR'])]; owner+=[('rail',k),('tenon',k)]",
     "if r.get('LR'): rb=o.cut(rb,tenon(r,0.,r['MDR'],True))[0]; bodies+=[rb,tenon(r,-r['LEN'],r['LR'])]; owner+=[('rail',k),('tenon',k)]"),
    ("t=p@th-r['OFF']; c=np.clip(y,-hs,hs)", "t=p@th-r['OFF']; t=t-(np.round(t/r['TW'])*r['TW'] if r.get('NT')==3 else np.where(t>0,1,-1)*r.get('TW',0.)/2); c=np.clip(y,-hs,hs)"),
]
for a, b in PATCH:
    assert src.count(a) == 1, (src.count(a), a)
    src = src.replace(a, b)
jc = types.ModuleType('joint_core')
jc.__file__ = str(HERE/'joint_core.py')
sys.modules['joint_core'] = jc
exec(compile(src, jc.__file__, 'exec'), jc.__dict__)
import joint_calib as cal, joint_real as jr, joint_capacity as cap

_section = cal.section


def tenon_stress(r, sec):
    """edge stress at the mouth; two loose ash tenons share N and both moments"""
    if not r.get('TW'):
        A, Wt, Wy = _section(r['T'], r['H'])
    else:
        A1, W1, Wy1 = _section(r['T'], r['H'])
        if r.get('NT') == 3: return np.abs(sec[..., 0])/(3*A1) + np.abs(sec[..., 4])/(3*W1) + np.abs(sec[..., 5])*(r['TW']+r['T']/2)/(3*Wy1*r['T']/2 + 2*A1*r['TW']**2)
        A, Wt = 2*A1, 2*W1
        I = 2*(Wy1*r['T']/2 + A1*(r['TW']/2)**2)
        Wy = I/(r['TW']/2 + r['T']/2)
    return np.abs(sec[..., 0])/A + np.abs(sec[..., 4])/Wt + np.abs(sec[..., 5])/Wy


cal.tenon_stress = tenon_stress


def ten(T, H, L, TW=0., LO=None, MD=None, LR=25., MDR=27.):
    return {'*': dict(T=T, H=H, LEN=L, MD=MD or L+2., LR=LR, MDR=MDR, LO=(30.-H)/2 if LO is None else LO, TW=TW)}


V = [  # name, joint, geometry, note
    ('control: single 10x24x23', 'P06R', {'*': dict(T=10., H=24., LEN=23., MD=24., LO=3., TW=0.)}, 'single integral tenon control'),
    ('loose twin 6x24x23+25, rib 6', 'P06R', ten(6., 24., 23., 12.), 'side walls 6 mm, blind wall 5 mm'),
    ('loose twin 6x26x23+25 (type A / H02)', 'P06R', ten(6., 26., 23., 12.), 'Version 3 type A: 23 post + 25 rail, 2 mm epoxy pockets'),
    ('loose twin 6x26x25+25', 'P06R', ten(6., 26., 25., 12., MD=26.), 'deeper post mortise variant'),
    ('loose twin 7x26x25+25', 'P06R', ten(7., 26., 25., 13., MD=26.), 'thicker tenon variant'),
    ('loose twin 6x22x25+25 open end', 'P07L', ten(6., 22., 25., 12., LO=3., MD=26.), '5 mm cover'),
    ('loose twin 6x20x23+25 open end (type B / H03)', 'P07L', ten(6., 20., 23., 12., LO=3.), 'Version 3 type B: 7 mm cover, 23 post + 25 rail'),
]


def one(i, loads=('strong+', 'strong-', 'weak+', 'weak-', 'withdrawal')):
    name, jid, ov, note = V[i]
    t0 = time.time()
    p = cap.params()
    J = jr.reduce_one(f'v3_twin_{i}', [jid], ov, lc=5.5, obs=True)
    vec = {'strong+': [0, 0, 0, 0, 1e3, 0], 'strong-': [0, 0, 0, 0, -1e3, 0], 'weak+': [0, 0, 0, 0, 0, 1e3], 'weak-': [0, 0, 0, 0, 0, -1e3], 'withdrawal': [1., 0, 0, 0, 0, 0]}
    r = dict(variant=name, joint=jid, note=note, geometry=ov['*'], info={k: float(v) for k, v in J.info.items()})
    f = OUT/f'twin_{i}.json'
    for lab in loads:
        q = cap.loadq(J, {jid: np.array(vec[lab], float)})
        (lam, mode), R, st = cap.fail(J, q, p)
        w = cap.wood(J, q, min(lam, R['peak']), R, p)
        r[lab] = dict(capacity=round(float(lam), 1), mode=mode, glue=round(float(R['peak']), 1), runs=[round(x, 1) for x in R['runs']], tenon_stress=round(max(st), 1), post={k: round(v, 2) for k, v in w.items()})
        r['seconds'] = round(time.time()-t0)
        f.write_text(json.dumps(r, indent=1))
        print(name, lab, r[lab], r['seconds'], 's', flush=True)


if __name__ == '__main__':
    if sys.argv[1] == 'list':
        [print(i, v[0], v[3]) for i, v in enumerate(V)]
    else:
        for a in sys.argv[1:]:
            one(int(a))
