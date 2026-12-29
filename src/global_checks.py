"""Hand calculation of the lean mechanism (pure statics) against the solid and frame models. usage: global_checks.py [solid_h10.json]; writes fea/global/hand_check.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def hand(R, key):
    """free body of one side frame, cut at the shoulders of the left-right rails. Moments about the shoulder point Q of the seat-level rails (e = 15 or 355, f = 430).
    Only floor reactions and applied loads are used, no stiffness. Returns N.m needed at the left and right cut"""
    H = {'S5a': 300., 'S5b': -300., 'RX+': 100., 'RX-': -100.}.get(key, 0.); out = {}
    QL, QR = np.array(cp.to_world((15, 430, 0))), np.array(cp.to_world((355, 430, 0))); fL, fR = np.array(cp.to_world((15, 0, 0))), np.array(cp.to_world((385, cp.derived()['h'], 0)))
    for nm, Q, F, feet in (('left', QL, fL, ('P01', 'P03')), ('right', QR, fR, ('P02', 'P04'))):
        V = sum(R['reactions']['floor'+p][1] for p in feet); X = sum(R['reactions'].get('stop'+p+'x', [0, 0, 0])[0] for p in feet); r = F-Q; m = r[0]*V-r[1]*X; q = 0.
        if H > 0 and nm == 'left': p = np.array(cp.to_world((-15, 430, 0)))-Q; m += -p[1]*H
        if H < 0 and nm == 'right': p = np.array(cp.to_world((385, 430+cp.derived()['h'], 0)))-Q; m += -p[1]*H
        out[nm] = dict(vertical_N=V, horizontal_N=X, lever_X_mm=float(-r[0]), lever_Y_mm=float(-r[1]), moment_Nm=float(-m/1000))
    return out
if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else 'solid_h10.json'; D = json.load(open(f'{ROOT}/fea/global/{f}')); out = {}
    for k in ('S1', 'S3', 'U1', 'S5a', 'S5b', 'D2'):
        if k not in D: continue
        R = D[k]; h = hand(R, k); J = R['joints']; hL, hR = h['left'], h['right']; sg = {}
        for s, side in (('L', 'left'), ('R', 'right')):
            m = {r: J[r+s]['M'][2] for r in ('P05', 'P06', 'P07')}; n7 = J['P07'+s]['F'][0]; arm = 785-430.; sg[side] = dict(rail_moments={a: round(b, 2) for a, b in m.items()}, sum_rails=sum(m.values()), top_rail_axial_couple=n7*arm/1000)
        tot_hand = hL['moment_Nm']+hR['moment_Nm']; rails = abs(sum(sg['left']['rail_moments'].values()))+abs(sum(sg['right']['rail_moments'].values())); couple = abs(sg['left']['top_rail_axial_couple']+sg['right']['top_rail_axial_couple'])
        out[k] = dict(hand=h, hand_total_Nm=tot_hand, solid=sg, solid_rail_end_sum_Nm=float(sum(sg['left']['rail_moments'].values())+sum(sg['right']['rail_moments'].values())), average_per_rail_end_hand=tot_hand/6)
        print(f"{k:4s} hand: left {hL['vertical_N']:.0f} N x {hL['lever_X_mm']:.1f} mm = {hL['moment_Nm']:.1f}, right {hR['vertical_N']:.0f} N x {hR['lever_X_mm']:.1f} mm + {hR['horizontal_N']:.0f} N x {hR['lever_Y_mm']:.0f} mm = {hR['moment_Nm']:.1f}; total {tot_hand:.1f} N.m | solid: six rail ends add up to {out[k]['solid_rail_end_sum_Nm']:.1f} N.m; left {sg['left']}, right {sg['right']}")
    json.dump(out, open(ROOT+'/fea/global/hand_check.json', 'w'), indent=1)
