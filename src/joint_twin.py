"""Twin tenons (two thin tenons side by side) in the calibrated joint model.  Outside of the chair unchanged.
usage: joint_twin.py <variant number> ... | list      -> fea/joint/twin_<n>.json

The solver, the calibration and the failure rule are those of joint_core / joint_capacity.  Only the tenon outline is new: rail option TW = distance between
the two tenon centres (option NT = 3: three tenons, TW = pitch).  joint_core.py is loaded from its source with five small replacements, so both files always share the same solver."""
import os
[os.environ.__setitem__(k, '1') for k in ('OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import sys, json, pathlib, types, time
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
OUT = HERE.parent/'fea/joint'
import numpy as np

src = (HERE/'joint_core.py').read_text()
PATCH = [
    ("def stadium(r,s0,s1):", "def stadium(r,s0,s1,off=None):"),
    ("c=r['OFF']; pt=lambda y,t: o.addPoint", "c=r['OFF'] if off is None else off; pt=lambda y,t: o.addPoint"),
    ("t=stadium(r,s0,s1)\n", "t=[v for o_ in ([r['OFF']] if not r.get('TW') else [r['OFF']-r['TW'],r['OFF'],r['OFF']+r['TW']] if r.get('NT')==3 else [r['OFF']-r['TW']/2,r['OFF']+r['TW']/2]) for v in stadium(r,s0,s1,o_)]\n"),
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
    """edge stress at the mouth; two tenons share N and both moments (weak axis: pair of forces plus own bending)"""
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


def ten(T, H, L, TW=0., LO=None, MD=None):
    return {'*': dict(T=T, H=H, LEN=L, MD=MD or L+1., LO=(30.-H)/2 if LO is None else LO, TW=TW)}


V = [  # name, joint, geometry, note
    ('control: single 10x24x23', 'P06R', ten(10., 24., 23.), 'must repeat the value in variants.csv (48 N.m)'),
    ('twin 6x24x23, rib 6', 'P06R', ten(6., 24., 23., 12.), 'side walls 6 mm, blind wall 6 mm'),
    ('twin 6x26x23, rib 6', 'P06R', ten(6., 26., 23., 12.), 'side walls 6 mm, blind wall 6 mm'),
    ('twin 6x26x25, rib 6', 'P06R', ten(6., 26., 25., 12.), 'side walls 6 mm, blind wall 4 mm'),
    ('twin 7x26x25, rib 6', 'P06R', ten(7., 26., 25., 13.), 'side walls 5 mm, blind wall 4 mm'),
    ('twin 6x22x25 open end', 'P07L', ten(6., 22., 25., 12., LO=3.), '5 mm cover'),
    ('twin 6x20x23 open end', 'P07L', ten(6., 20., 23., 12., LO=3.), '7 mm cover'),
]


def one(i, loads=('strong+', 'strong-', 'weak+', 'weak-', 'withdrawal')):
    name, jid, ov, note = V[i]
    t0 = time.time()
    p = cap.params()
    J = jr.reduce_one(f'twin_{i}', [jid], ov, lc=5.5, obs=True)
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
