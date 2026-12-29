"""The designer's triangle claim in the solid model: how much stiffer sideways is the frame because the level seat ties the two leaning side frames together?
Same test as triangle_test.py (beam model): all feet rest on the floor, the two lean-side feet are held sideways, 100 N push to the lean side at the middle of the left side rail.
The chair is first loaded with 800 N, put on the two side RAILS (not on the seat), so that the same load works with and without the seat. The stiffness is taken from the
difference between push and no push.
 with     real chair: centre loose tenons glued, outer ones sliding, seat ends press on the rails
 without  seat cut free from both side rails (its stiffness divided by a million, no contact)
 shoulders 'tight' = one-way contact as in all other runs, 'open' = only the glued tenons connect the parts (softer joints)
usage: global_triangle.py [h]   -> fea/global/triangle_solid.json"""
import os, sys, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, global_run as gr
from global_fe import Chair


def rails_down(c, P):
    """vertical load on the top faces of the two side rails, half on each"""
    F = 0
    for b, e, f1 in (('P08', 0., c.m.M['P08']['box'][1][1]), ('P09', 370., c.m.M['P09']['box'][1][1])):
        F = F+c.rail_push(b, lambda X, f1=f1: abs(X[:, 1]-f1) < 1e-6, (100, 100, 100), [0, -P/2, 0])
    return F


def run(h=10.):
    out = dict(h=h, note=__doc__.split('usage')[0].strip(), cases={})
    for sh in ('tight', 'open'):
        for seat in (True, False):
            t = time.time(); drop = ([] if sh == 'tight' else ['shoulder'])+([] if seat else ['seat', 'slot'])
            c = Chair(h, seat_scale=1. if seat else 1e-6, drop=drop, verbose=False)
            stops = [('P02', 0, 1), ('P04', 0, 1), ('P02', 2, 1), ('P02', 2, -1), ('P04', 2, 1), ('P04', 2, -1)]
            u = []; act = None
            for H in (0., 100.):
                F = rails_down(c, 800.)
                if H: F = F+c.rail_push('P08', lambda X: abs(X[:, 0]+15) < 1e-6, (50, 50, 50), [H, 0, 0])
                c.solve(F, stops, act0=act); act = c.act; k = gr.keypoints(c); jf = c.joint_forces(); u.append(k)
                print(sh, 'seat', seat, 'push', H, 'it', c.nit, 'unconverged', c.unconv, {a: round(b[0], 3) for a, b in k.items()}, '%.0f s' % (time.time()-t), flush=True)
            d = {k: u[1][k][0]-u[0][k][0] for k in u[0]}
            out['cases'][f"{sh}, {'with' if seat else 'without'} seat"] = dict(push_mm=d, N_per_mm_front_rail=100/d['front rail centre'], N_per_mm_back_rail=100/d['back rail centre'], sway_800N_front_rail_mm=u[0]['front rail centre'][0], joint_moment_800N_push_Nm={a: round(float(np.hypot(*b['M'][1:])), 1) for a, b in jf.items()})
            json.dump(out, open(os.path.join(gr.OUT, 'triangle_solid.json'), 'w'), indent=1)
        q = out['cases']; a, b = q[f'{sh}, with seat'], q[f'{sh}, without seat']; out[f'gain_percent_{sh}'] = 100*(a['N_per_mm_front_rail']/b['N_per_mm_front_rail']-1)
        print(sh, 'sideways stiffness with seat %.1f N/mm, without %.1f N/mm, gain %.0f %%' % (a['N_per_mm_front_rail'], b['N_per_mm_front_rail'], out[f'gain_percent_{sh}']), flush=True)
    json.dump(out, open(os.path.join(gr.OUT, 'triangle_solid.json'), 'w'), indent=1)


if __name__ == '__main__': run(float(sys.argv[1]) if len(sys.argv) > 1 else 10.)
