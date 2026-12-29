"""Natural frequencies of the empty chair from the solid model, and racking / torsion stiffness from the stiffness cases of global_run.py.
usage: global_dyn.py [h] ; writes fea/global/dynamics.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sla, pypardiso, global_run as gr
from global_fe import Chair, RHO
def modes(c, support, shoulders, n=8):
    """support: 'free' (hanging on a soft cord) or 'standing' (feet held at the contact edge in all directions); shoulders closed (tight, no slip apart) or open"""
    c.build_contacts(()); B = c.B[:c.nstruct]; k = c.kk[:c.nstruct]*(1. if shoulders == 'closed' else 0.); d = np.zeros(c.n)
    if support == 'standing':
        for f in c.foot.values():
            for i in range(3): np.add.at(d, 3*f['edge']+i, 5e4*f['w'])
    M = np.repeat(c.nv*RHO, 3); K = c.Ku+sp.triu(B.T@sp.diags(k)@B)+sp.diags(d); sh = (2*np.pi*(5. if support == 'standing' else 8.))**2*(0 if support == 'standing' else -1); A = (K-sp.diags(M*sh)).tocsr(); A.sort_indices(); ps = pypardiso.PyPardisoSolver(mtype=2); ps.factorize(A)
    Kf = K+sp.triu(K, 1).T; op = sla.LinearOperator((c.n, c.n), matvec=lambda b: ps.solve(A, b)); w, V = sla.eigsh(Kf, k=n+(6 if support == 'free' else 0), M=sp.diags(M).tocsc(), sigma=sh, OPinv=op, which='LM'); ps.free_memory(everything=True)
    f = np.sqrt(np.maximum(w, 0))/2/np.pi; o = np.argsort(f); f, V = f[o], V[:, o]
    if support == 'free': rb, f, V = f[:6], f[6:], V[:, 6:]; print('   rigid body frequencies (should be near 0)', rb.round(3))
    return f, V
def describe(c, v):
    """which world direction the back rail, the seat rails and the seat move in"""
    U = v.reshape(-1, 3)@c.Q.T; U /= np.abs(U).max(); m = c.m; b = lambda p: U[np.unique(m.conn[m.elb == m.nb[p]])].mean(0); q = {p: b(p) for p in ('P07', 'P05', 'P06', 'P08', 'P09', 'P12')}; return {p: x.round(2).tolist() for p, x in q.items()}
if __name__ == '__main__':
    h = float(sys.argv[1]) if len(sys.argv) > 1 else 10.; c = Chair(h); print('mesh mass %.3f kg'%(c.nv.sum()*RHO*1000)); out = dict(h=h, mass_kg=float(c.nv.sum()*RHO*1000), modes={}); sv = {}
    for sup in ('standing', 'free'):
        for sho in ('closed', 'open'):
            f, V = modes(c, sup, sho); out['modes'][f'{sup}, shoulders {sho}'] = dict(f_Hz=f[:8].round(2).tolist(), shapes=[describe(c, V[:, i]) for i in range(4)]); print(sup, sho, f[:8].round(1)); [print('    mode', i+1, describe(c, V[:, i])) for i in range(4)]; sv[f'{sup}_{sho}'] = V[:, :4].astype(np.float32)
    p = os.path.join(gr.OUT, f'solid_h{h:g}.json'); D = json.load(open(p)); d = lambda k, w: np.array(D[k]['disp_world_mm'][w])
    if 'R0' in D:
        s = {}; sr = lambda k: (d(k, 'left side rail centre')+d(k, 'right side rail centre'))/2; dx = lambda k: sr(k)-sr('R0')
        for k, ax, nm in (('RX+', 0, 'sideways, towards the lean side'), ('RX-', 0, 'sideways, away from the lean side'), ('RZ+', 2, 'forwards'), ('RZ-', 2, 'backwards')): s[nm] = dict(N_per_mm_at_seat=float(100/abs(dx(k)[ax])), seat_move_mm_per_100N=float(dx(k)[ax]), back_rail_move_mm_per_100N=float((d(k, 'back rail centre')-d('R0', 'back rail centre'))[ax]))
        a = d('RT', 'left side rail centre')-d('R0', 'left side rail centre'); b = d('RT', 'right side rail centre')-d('R0', 'right side rail centre'); ang = (a[2]-b[2])/370/np.cos(np.radians(10)); s['torsion about the vertical axis'] = dict(Nm_per_deg=float(100*.400*np.cos(np.radians(10))/abs(np.degrees(ang)))); out['stiffness_with_800N_seat_load_feet_held'] = s
        H = {p: D['R0']['reactions'] for p in ('x',)}['x']; out['held_feet_horizontal_reactions_800N'] = {k[4:7]+k[-1]: v[0 if k[-1] == 'x' else 2] for k, v in H.items() if k.startswith('stop')}; out['held_feet_vertical_800N'] = {k[-3:]: v[1] for k, v in H.items() if k.startswith('floor')}; print(json.dumps(s, indent=1)); print(out['held_feet_horizontal_reactions_800N'], out['held_feet_vertical_800N'])
    json.dump(out, open(os.path.join(gr.OUT, 'dynamics.json'), 'w'), indent=1); np.savez_compressed(os.path.join(gr.WK, f'modes_h{h:g}.npz'), **sv)
