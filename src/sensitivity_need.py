"""Joint strength needed: by what factor must every joint be stronger than the estimated mean so that at most 5 % (and 1 %) of the simulated chairs overload a joint?
Uses the moments saved by sensitivity.py (fea/global/work/mc.npz). The factor is also given as mean strength of a type A joint (two tenons 6 x 26 x 23 mm), because a test sample would be made that way.
The same with all end forces is taken from 'all_forces' (sensitivity.py).
usage: sensitivity_need.py ; adds 'needed_strength' to fea/global/sensitivity.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, sensitivity as sn
P = sn.ROOT+'/fea/global/sensitivity.json'; T = json.load(open(P)); Z = np.load(sn.ROOT+'/fea/global/work/mc.npz'); rel = Z['relative_strength']; A = sn.CAPTAB['P05R']['low']; out = dict(type_A_now_Nm=A)
print(f'estimated mean strength of a type A joint now: {A:.1f} N.m, {sn.CAPSRC}\ncase   factor for 5 % / 1 % overload | as type A mean strength, N.m')
for c in sn.CASES:
    u = np.sort((Z['M_'+c]/(sn.CAP[c][None]*rel)).max(1)); f5, f1 = (float(u[int(np.ceil((1-q)*len(u)))-1]) for q in (.05, .01)); out[c] = dict(factor_5=f5, factor_1=f1, type_A_5=f5*A, type_A_1=f1*A); print(f'{c:4s}   {f5:.2f} / {f1:.2f} | {f5*A:.0f} / {f1*A:.0f}')
if 'all_forces' in T:                                                       # the same for the 5 % level with all end forces: the factor is the 95 % value of the use
    for c in sn.CASES: f = T['all_forces']['larger'][c]['use_p5_50_95'][2]; out[c].update(all_forces_factor_5=f, all_forces_type_A_5=f*A); print(f'{c:4s}   all end forces: {f:.2f} | {f*A:.0f}')
T['needed_strength'] = out; json.dump(T, open(P, 'w'), indent=1)
