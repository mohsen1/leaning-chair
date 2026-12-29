"""Packs fea/viewer/*.json for the offline manual -> manual/build/fe.json"""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
V = R/'fea/viewer'
ix = json.loads((V/'index.json').read_text())
m = json.loads((V/ix['mesh']).read_text())
out = dict(x=m['positions'], kx=m['positionScale'], t=m['indices'], t32=False, lo=-20, hi=20, unit='N/mm²', cases=[])
for c in ix['cases']:
    d = json.loads((V/c['file']).read_text())
    arrows = []
    for f in d['loads']:
        N = sum(v*v for v in f['force_N'])**.5
        if N > 1:
            arrows.append(dict(at=f['point'], dir=[v/N for v in f['force_N']], N=N))
    out['cases'].append(dict(id=c['id'], name=c['name'], u=d['displacement'], ku=d['displacementScale'], s=d['scalar'], ks=d['scalarScale'],
                             umax=d['maxDisplacement'], note=c['text'], arrows=arrows, worst=c['worstJoint'], worstNm=c['worstJointMoment_Nm']))
(R/'manual/build/fe.json').write_text(json.dumps(out, separators=(',', ':')))
print('fe.json', len(out['cases']), 'cases', [(c['id'], c['umax'], c['worst'], c['worstNm']) for c in out['cases']])
