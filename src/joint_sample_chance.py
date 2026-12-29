"""How likely is each outcome of the nine sample joints if the joints are exactly as strong as calculated?  Three samples per type, single joints spread by 10, 15 or 19 % (published groups 4 to 19 %).
Limits and expected means come from fea/summary.json.  usage: joint_sample_chance.py -> fea/joint/sample_chance.json"""
import json, pathlib
import numpy as np
F = pathlib.Path(__file__).resolve().parent.parent/'fea'
S = json.loads((F/'summary.json').read_text())['sample_test']
C = json.loads((F/'joint_capacity.json').read_text())
N = 200000


def chance(sd, factor=1., seed=1):
    r = np.random.default_rng(seed)
    good = np.ones(N, bool); stop = np.zeros(N, bool); out = {}
    for t in ('type_A', 'type_CB', 'type_KA'):
        q = S[t]; m = C[q['joint']]['M_mean_Nm']*factor
        x = m*np.exp(r.normal(-sd*sd/2, sd, (N, 3)))                                   # log-normal with the arithmetic mean m
        a = x.mean(1); g = (a >= q['go_mean_Nm']) & (x.min(1) >= q['go_min_Nm']); s = a < q['stop_below_Nm']
        out[q['joint']] = dict(as_calculated=round(float(g.mean()), 2), weaker=round(float((~g & ~s).mean()), 2), do_not_build=round(float(s.mean()), 2)); good &= g; stop |= s
    out['all three types, the worst counts'] = dict(as_calculated=round(float(good.mean()), 2), weaker=round(float((~good & ~stop).mean()), 2), do_not_build=round(float(stop.mean()), 2))
    return out


if __name__ == '__main__':
    R = {f'joints as calculated, spread {100*s:.0f} %': chance(s) for s in (.10, .15, .19)}
    R.update({f'joints {100*(f-1):+.0f} %, spread 15 %': chance(.15, f) for f in (.9, 1.1, 1.2, 1.3)})
    (F/'joint/sample_chance.json').write_text(json.dumps(R, indent=1))
    for k, v in R.items(): print(k, v)
