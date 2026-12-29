"""Meshes for the step animations of the manual: jigs, dummy tenons and the sample joint, straight from jigs.py and chair_cad.py.
Frame coordinates (e, f, z) in mm unless marked 'local'. Writes manual/build/film.json. Run: python src/manual_film.py"""
import os, sys, json, base64; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
import numpy as np, cadquery as cq
import chair_params as cp, chair_cad as cc, jigs, export_cad as ex
S, SP, H = cp.S, cp.SPAN, cp.derived()['h']

def mesh(solid, tol=.12, ang=.5):
    v, t = solid.tessellate(tol, ang); V = np.array([p.toTuple() for p in v]); T = np.array(t); assert abs(V).max()*32 < 32767, 'int16 overflow'
    b = lambda a: base64.b64encode(a.tobytes()).decode(); return dict(v=b(np.round(V*32).astype('<i2')), t=b(T.astype('<u2').ravel()))

def sample():
    """sample J01 of the test protocol: leg piece 200 long with the open end up, rail piece, glued stub of the side rail"""
    j = next(q for q in cp.joints() if q['id'] == 'J01'); M = cp.members(); (e0, e1), (f0, f1), (z0, z1) = M['P05']['box']; lb = M['P03']['box']; r = cp.ARRIS; c = r*1.05
    leg = cc.rbox((lb[0], (f1-200, f1), lb[2])).edges('|Y').fillet(r).union(cc.rbox(((lb[0][1]-c, lb[0][1]), (f0, f1), lb[2])))
    rail = cc.rbox(((e0, e0+360-j['length']), (f0, f1), (z0, z1))).edges('|X').fillet(r); q = M['P08']['box']; stub = cc.rbox((q[0], q[1], (q[2][1]-40, q[2][1]))).edges('|Z').fillet(r)
    for k in cc.mortise_solids(j): leg = leg.cut(k)
    for k in cc.tenon_solids(j): rail = rail.union(k)
    return dict(leg=leg.val(), rail=rail.val(), stub=stub.val())

def main():
    out = dict(meshes={}, info={}); m = out['meshes']
    for k, s in jigs.board().items(): m[k] = mesh(s)                                   # local: x along the legs from the board edge, y across, z up
    for k, s in jigs.closing().items(): m[k] = mesh(s)
    LC, T = jigs.LC, jigs.T
    for i, e in enumerate((-S/2-T, SP+1.5*S)): m[f'G07_{"LR"[i]}'] = mesh(jigs.flat('G07').moved(cq.Location(cq.Plane(origin=(e, 442-LC[1]/2, LC[0]/2), xDir=(0, 0, -1), normal=(1, 0, 0)))))
    for k, s in jigs.gauge().items(): m[k] = mesh(s)                                   # local: x along the floor, z up, sloping edge starts at the origin
    for i in jigs.DUM: m['G11_'+i] = mesh(jigs.dummy_in_place(i))
    for k, s in sample().items(): m['S_'+k] = mesh(s)
    out['info'] = dict(boardFR=jigs.FR, boardT=jigs.T, base=jigs.BASE, boardW=jigs.BW, boardL=jigs.BL, tongues={i: d['L'] for i, d in jigs.DUM.items()})
    p = os.path.join(H_, '../manual/build/film.json'); json.dump(out, open(p, 'w'), separators=(',', ':')); print('film.json', os.path.getsize(p)//1024, 'kB', {k: len(base64.b64decode(v['t']))//6 for k, v in m.items()})
if __name__ == '__main__': main()
