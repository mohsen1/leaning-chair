"""Shared left-hand corners with a doubled short tenon, and a taller long tenon at the open leg end.
usage: joint_twin_corner.py <name> ...   names: see V      -> fea/joint/twincorner_<name>.json"""
import sys, json, time
import joint_twin as tw            # installs the twin-capable joint_core
import numpy as np, joint_real as jr, joint_capacity as cap

SHORT = dict(T=6., TW=12., OFF=0., LEN=13.5, MD=14.)
V = {
    'FL_a': (['P05L', 'P08f'], {'P08f': dict(SHORT)}, 'short tenon doubled, long tenon as v1'),
    'FL_b': (['P05L', 'P08f'], {'P08f': dict(SHORT, H=22., LO=3.), 'P05L': dict(H=22., LO=3.)}, 'both 22 high, 5 mm cover, short tenon doubled'),
    'RL_a': (['P08r', 'P06L'], {'P06L': dict(SHORT)}, 'short tenon doubled, long tenon as v1'),
    'RL_b': (['P08r', 'P06L'], {'P06L': dict(SHORT, H=26., LO=2.), 'P08r': dict(H=26., LO=2.)}, 'both 26 high, short tenon doubled'),
    'FL_c': (['P05L', 'P08f'], {'P05L': dict(T=5., TW=9., OFF=2., H=20., LO=3., LEN=23., MD=24.), 'P08f': dict(T=6., TW=12., OFF=0., H=20., LO=3., LEN=9., MD=10.5)}, 'long twin 2 x 5 x 20 x 23, short twin 2 x 6 x 20 x 9'),
    'RL_c': (['P08r', 'P06L'], {'P08r': dict(T=5., TW=9., OFF=-2., H=26., LO=2., LEN=23., MD=24.), 'P06L': dict(T=6., TW=12., OFF=0., H=26., LO=2., LEN=9., MD=10.5)}, 'long twin 2 x 5 x 26 x 23, short twin 2 x 6 x 26 x 9'),
    # option, NOT built: three short tenons of 4 mm (pitch 8) instead of two of 6 mm: same wood section, 1.5 x the glued area, walls 5 mm, ribs 4 mm
    'RL_t': (['P08r', 'P06L'], {'P08r': dict(T=5., TW=9., OFF=-2., H=26., LO=2., LEN=23., MD=24.), 'P06L': dict(T=4., TW=8., NT=3, OFF=0., H=26., LO=2., LEN=9., MD=10.5)}, 'long twin as RL_c, short triple 3 x 4 x 26 x 9'),
}
if __name__ == '__main__':
    for name in sys.argv[1:]:
        ids, ov, note = V[name]
        t0 = time.time()
        p = cap.params()
        J = jr.reduce_one('twc_'+name, ids, ov, lc=5.5, obs=False)
        r = dict(variant=name, note=note, over=ov)
        for jid in ids:
            for lab, v in (('strong+', 1e3), ('strong-', -1e3)):
                (lam, mode), R, st = cap.fail(J, cap.loadq(J, {jid: np.array([0, 0, 0, 0, v, 0])}), p)
                r[f'{jid} {lab}'] = [round(float(lam), 1), mode]
                print(name, jid, lab, r[f'{jid} {lab}'], round(time.time()-t0), 's', flush=True)
                (tw.OUT/f'twincorner_{name}.json').write_text(json.dumps(r, indent=1))
