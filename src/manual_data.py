"""Geometry and numbers for the HTML manual, all generated from chair_params / chair_cad."""
import sys, os, json, base64, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import chair_params as cp, chair_cad as cc, export_cad as ex
ROOT = os.path.join(H, '..')
def b64(a): return base64.b64encode(a.tobytes()).decode()
def tess(w, tol=.08, ang=.35):
    v, t = w.val().tessellate(tol, ang); V = np.array([p.toTuple() for p in v]); T = np.array(t); return V, T
def main():
    d = cp.derived(); parts = cc.build(); M = cp.members(); J = cp.joints(); JMAP = {j['id']: j for j in J}
    out = dict(params=dict(theta=cp.THETA, h=d['h'], pitch=d['pitch'], A=d['A'], S=cp.S, SPAN=cp.SPAN, Hpost=cp.H_POST, Hleg=cp.H_LEG, strc=cp.STR_C, gap=cp.SEAT_GAP, seat_left=d['seat_left'], seat_right=d['seat_right'], flat_feet=cp.FLAT_FEET, foot_bevel=d['foot_bevel'], foot_flat=d['foot_flat'], mc_max=cp.MC_MAX), parts=[])
    for k, w in parts.items():
        V, T = tess(w); assert abs(V).max()*32 < 32767, 'int16 overflow'; q = np.round(V*32).astype('<i2')
        extra = {}
        if k in M:
            nm, ax = M[k]['name'], M[k]['axis']
        elif k == 'P12':
            nm, ax = 'Seat', 'e'
        elif k.startswith('H01'):
            nm, ax = 'Seat loose tenon ' + k[4:], 'e'
        else:
            jid = k.split('_')[1][:-1]; j = JMAP[jid]
            nm = f"Frame loose tenon {k.split('_')[0]} ({jid})"
            ax = j['dir']
            extra = dict(rail=j['rail'], post=j['post'], jid=jid, dir=j['dir'], side=j['side'], loose=k.split('_')[0])
        out['parts'].append(dict(id=k, name=nm, axis=ax, v=b64(q), t=b64(T.astype('<u2').ravel()), vol=round(w.val().Volume()/1000, 1), **extra))
    out['joints'] = [dict(id=j['id'], rail=j['rail'], post=j['post'], dir=j['dir'], side=j['side'], type=j['type'], cls=j['cls'],
                          loose_part=j['loose_part'], tenons=j['tenons'], post_tenons=j['post_tenons'], mortises=j['mortises'], rail_mortises=j['rail_mortises'],
                          length=j['length'], rail_length=j['lr'], mdepth=j['mdepth'], rail_mdepth=j['rmdepth'],
                          TH=j['TH'], LO=j['LO'], T=j['T'], pitch=j['pitch'], off=j['off']) for j in J]
    out['dominos'] = cp.dominos()
    V, T = tess(cc.build(seat='even')['P12']); q = np.round(V*32).astype('<i2')
    out['altSeat'] = dict(id='P12', axis='e', v=b64(q), t=b64(T.astype('<u2').ravel()), vol=round(cc.build(seat='even')['P12'].val().Volume()/1000, 1))
    json.dump(out, open(f'{ROOT}/manual/build/chair.json', 'w'), separators=(',', ':'))
    print('chair.json', os.path.getsize(f'{ROOT}/manual/build/chair.json')//1024, 'kB', len(out['parts']), 'parts')
if __name__ == '__main__': main()
