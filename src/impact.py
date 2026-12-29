"""Time-stepping model of seat impacts on the beam-frame model (calibrated to the solid model when fea/global/frame_calibration.json exists).
(1) EN 1728 seat impactor: 25 kg, 180 mm drop: 17 kg body on springs (6.9 N/mm, preload 1040 N) above an 8 kg striking head.
    The striking pad (sand in leather) lies on 25 mm of foam; their joint stiffness is not published. 200 N/mm is taken as the base value (about 15 mm travel), 100 to 1000 N/mm as the range.
(2) a 110 kg person dropping into the chair: single mass on a spring and damper with body constants scaled from seated-human vibration models.
Chair: all beam masses, joint springs, one-way feet on a hard floor, no floor friction, no stops. Newmark, constant step. Writes fea/global/impact.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, scipy.linalg as la, global_frame as gf, frame3d as f3, chair_params as cp
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); JT = gf.JT; g = 9810.; KF = 5e4
def springs(soft=1.):
    p = ROOT+'/fea/global/frame_calibration.json'
    if not os.path.exists(p): return f3.K, 0., 'default springs of frame3d.py'
    v = json.load(open(p))['values']; b = dict(f3.K); b['kax'] = b['ksh'] = v['kax_ksh']; b['kt'] = v['kt']; return gf.kset({j: v['kb_'+j]*soft for j in JT}, v['kw_all']*soft, b), v['seat_rot'], 'springs fitted to the solid model'
class Dyn:
    def __init__(s, x=7.8, z=5., dt=5e-5, zeta=.03, soft=1.):
        k, sf, s.src = springs(soft); s.fr = fr = f3.chair(k=k, seat_fix=sf, nsub=2); f3.seat_load(fr, 1., x, z); K, w = gf.stiffness(fr); s.Ks = K.tocsr(); K = K.toarray(); s.w = w.copy(); m = gf.mass(fr); m[m == 0] = 1e-12; s.feet = [fr.post[p]['foot']*6+1 for p in ('P01', 'P02', 'P03', 'P04')]
        for p in ('P01', 'P02', 'P03', 'P04'): n = fr.post[p]['foot']; K[n*6, n*6] += .5; K[n*6+2, n*6+2] += .5       # drift springs
        s.K, s.m, s.dt = K, m, dt; w1, w2 = 2*np.pi*20, 2*np.pi*400; s.a0 = 2*zeta*w1*w2/(w1+w2); s.a1 = 2*zeta/(w1+w2); s.C = s.a1*K+np.diag(s.a0*m); s.grav = np.zeros(len(m)); s.grav[1::6] = -m[1::6]*g; s.grav[1::6][m[1::6] < 1e-11] = 0
        gam, bet = .5, .25; s.gam, s.bet = gam, bet; Ke = K+s.C*gam/(bet*dt)+np.diag(m)/(bet*dt*dt); s.lu = la.cho_factor(Ke); s.Ki = la.cho_solve(s.lu, np.eye(len(m))); W = np.zeros((len(m), 5)); W[:, 0] = s.w
        for i, d in enumerate(s.feet): W[d, i+1] = 1.
        s.W = W; s.KW = s.Ki@W; s.S = W.T@s.KW; s.sp = [(a, b, R, kk, t) for a, b, R, kk, t in fr.sp if t in JT]; s.jT = {t: (np.kron(np.eye(4), R), kk, np.r_[a*6:a*6+6, b*6:b*6+6]) for a, b, R, kk, t in s.sp}
        A = np.zeros((2*len(JT), len(m)))
        for i, t in enumerate(JT):
            T, kk, ix = s.jT[t]; D = np.hstack([-np.eye(6), np.eye(6)])@T; A[2*i, ix] = kk[4]*D[4]; A[2*i+1, ix] = kk[5]*D[5]
        s.A = A/1000                                                                                                  # joint moments N.m from u
    def static(s, F):
        """static solution with one-way feet, vertical load F through the seat pad"""
        K = s.K.copy(); act = np.ones(4, bool)
        for _ in range(20):
            Q = K.copy()
            for i, d in enumerate(s.feet): Q[d, d] += KF*act[i]
            u = np.linalg.solve(Q, s.w*F+s.grav); n = u[s.feet] < 0
            if (n == act).all(): break
            act = n
        return u
    def run(s, contact, T=.25, keep=1):
        """contact(t, dt, seat_disp_down, seat_vel_down) -> force on the seat (explicit coupling)"""
        dt, gam, bet = s.dt, s.gam, s.bet; u = s.static(0.); v = np.zeros_like(u); a = np.zeros_like(u); n = int(T/dt); H = dict(t=[], F=[], M=[], feet=[], y=[]); y0 = s.w@u
        cm = s.m; Kd = s.Ks; dg = s.a1*(np.diag(s.K)-Kd.diagonal())+s.a0*s.m; Cm = lambda q: s.a1*(Kd@q)+dg*q; S4 = s.S[1:, 1:]; ff = np.maximum(0, -KF*u[s.feet])
        for i in range(n):
            t = i*dt; d, vd = (s.w@u-y0), s.w@v; F = contact(t, dt, d, vd)                                           # w points down (load direction)
            rhs = s.grav+cm*(u/(bet*dt*dt)+v/(bet*dt)+(1/(2*bet)-1)*a)+Cm(u*gam/(bet*dt)+v*(gam/bet-1)+dt*a*(gam/(2*bet)-1)); uf = s.Ki@rhs+s.KW[:, 0]*F; df = uf[s.feet]; act = ff > 0
            for _ in range(12):                                                                                       # one-way feet, implicit
                f = np.zeros(4); ix = np.where(act)[0]
                if len(ix): f[ix] = np.linalg.solve(np.eye(len(ix))/KF+S4[np.ix_(ix, ix)], -df[ix])
                dd = df+S4@f; new = np.where(act, f > 0, dd < 0)
                if (new == act).all(): break
                act = new
            ff = f; un = uf+s.KW[:, 1:]@f; an = (un-u)/(bet*dt*dt)-v/(bet*dt)-(1/(2*bet)-1)*a; v = v+dt*((1-gam)*a+gam*an); u, a = un, an
            if i % keep == 0: M = s.A@u; H['t'].append(t*1000); H['F'].append(F); H['M'].append(np.hypot(M[0::2], M[1::2])); H['feet'].append(f.copy()); H['y'].append(s.w@u-y0)
        return {k: np.array(q) for k, q in H.items()}
def impactor(drop=180., kpad=500., kst=5000., k=6.9, pre=1040., mb=.017, ms=.008, cpad=.05):
    """forces of the EN 1728 impactor; semi-implicit integration of its two masses (t, N, mm)"""
    v = np.sqrt(2*g*drop); st = dict(xb=0., xs=0., vb=v, vs=v); d0 = pre/kst
    def f(t, dt, d, vd):
        c = st['xb']-st['xs']; Fs = max(0., kst*c) if c < d0 else pre+k*(c-d0); Fs += 2*.03*np.sqrt(kst*ms)*(st['vb']-st['vs'])*(c > 0 and c < d0)
        p = st['xs']-d; F = max(0., kpad*p+2*cpad*np.sqrt(kpad*ms)*(st['vs']-vd)) if p > 0 else 0.
        st['vb'] += dt*(g-Fs/mb); st['vs'] += dt*(g+(Fs-F)/ms); st['xb'] += dt*st['vb']; st['xs'] += dt*st['vs']; return F
    f.st = st; return f
def person(kg=110., share=.83, drop=100., ramp=True, k0=44.13, c0=1.485, m0=43.4):
    """body constants k 44.1 N/mm, c 1.485 N.s/mm for 43.4 kg moving mass (Wei & Griffin 1998, secondary source), scaled so that frequency and damping ratio stay the same.
    ramp True: the damping builds up with the compression and is complete at the static compression m*g/k (about 10 mm), so the force starts at zero as it must for soft tissue. ramp False: full damping from first touch, which gives a force step c*v; run as a second assumption"""
    m = kg*share/1000; r = m*1000/m0; k, c = k0*r, c0*r; ps = m*g/k; st = dict(x=0., v=np.sqrt(2*g*drop))
    def f(t, dt, d, vd):
        p = st['x']-d; F = max(0., k*p+c*(st['v']-vd)*(min(1., p/ps) if ramp else 1.)) if p > 0 else 0.; st['v'] += dt*(g-F/m); st['x'] += dt*st['v']; return F
    f.st = st; return f
def strength():
    """estimated mean strength of every joint in its weaker direction, N.m (fea/joint_capacity.json, twin tenons)"""
    d = json.load(open(ROOT+'/fea/joint_capacity.json')); return np.array([d[gf.JID[j]]['M_mean_Nm'] for j in JT])
def summary(D, H): u = H['M'].max(0)/strength(); ju = int(np.argmax(u)); i = int(np.argmax(H['F'])); pk = H['M'].max(0); j = int(np.argmax(pk)); m = H['M'].max(1); q = np.where(H['F'][i:] < .05*H['F'].max())[0]; e = i+(int(q[0]) if len(q) else len(m)-i-1); uf = H['M'][:e].max(0)/strength(); jf = int(np.argmax(uf)); return dict(first_hit_use=float(uf[jf]), first_hit_use_joint=gf.JID[JT[jf]], highest_use=float(u[ju]), highest_use_joint=gf.JID[JT[ju]], highest_use_moment_Nm=float(H['M'].max(0)[ju]), use_per_joint={gf.JID[j]: round(float(v), 3) for j, v in zip(JT, u)}, first_hit_moment_Nm=float(m[:e].max()), after_rebound_moment_Nm=float(m[e:].max()), end_of_first_hit_ms=float(H['t'][e]), peak_force_N=float(H['F'].max()), t_peak_ms=float(H['t'][i]), peak_seat_deflection_mm=float(H['y'].max()), peak_joint_moment_Nm=dict(zip(JT, pk.round(2).tolist())), worst_joint=JT[j], worst_moment_Nm=float(pk[j]), peak_foot_N=H['feet'].max(0).round(0).tolist())
def soft_run(out, k=1000.):
    """the same impacts with joints about as soft as published tests (mean joint stiffness k in N.m per radian)"""
    v = json.load(open(ROOT+'/fea/global/frame_calibration.json'))['values']; f = k*1000/np.exp(np.mean([np.log(v['kb_'+j]) for j in JT])); D = Dyn(soft=f); o = dict(joint_stiffness_Nm_per_rad=k, static_stiffness_at_pad_N_per_mm=float(1000/(D.w@D.static(1000.)-D.w@D.static(0.))))
    for nm, c, T in (('EN1728_pad200', impactor(kpad=200.), .25), ('person110_drop25', person(drop=25.), .15), ('person110_drop50', person(drop=50.), .15)): s = summary(D, D.run(c, T=T)); o[nm] = s; print(f"soft joints ({k:.0f} N.m/rad), {nm}: peak force {s['peak_force_N']:.0f} N, worst joint {s['worst_joint']} first hit {s['first_hit_moment_Nm']:.1f} N.m, after rebound {s['after_rebound_moment_Nm']:.1f} N.m, highest use {s['highest_use_joint']} {100*s['highest_use']:.0f} %")
    out['soft_joints'] = o
if __name__ == '__main__':
    out = {}; D = Dyn(); print(D.src); out['springs'] = D.src; g0 = D.w@D.static(1000.)-D.w@D.static(0.); out['static_stiffness_at_pad_N_per_mm'] = 1000/g0; print('static stiffness at the pad %.0f N/mm'%(1000/g0)); M0 = lambda P: dict(zip(JT, np.hypot(*(D.A@D.static(P)).reshape(-1, 2).T)))
    # verification: impulsive check of the integrator with an elastic mass on the chair, energy conserving limit handled in the sweep of dt
    hist = {}
    for kp in (100., 200., 500., 1000.):
        H = D.run(impactor(kpad=kp)); s = summary(D, H); s['static_moment_at_peak_force'] = float(max(M0(s['peak_force_N']).values())); s['dynamic_factor_on_moment'] = s['first_hit_moment_Nm']/s['static_moment_at_peak_force']; out[f'EN1728_pad{kp:g}'] = s; hist[f'imp{kp:g}'] = H; print(f"EN 1728 impact, pad {kp:.0f} N/mm: peak force {s['peak_force_N']:.0f} N, seat {s['peak_seat_deflection_mm']:.1f} mm, worst joint {s['worst_joint']} {s['worst_moment_Nm']:.1f} N.m, first hit {s['first_hit_moment_Nm']:.1f}, feet landing again {s['after_rebound_moment_Nm']:.1f} (static moment for the same force {s['static_moment_at_peak_force']:.1f}), first hit {s['first_hit_use_joint']} {100*s['first_hit_use']:.0f} %, highest use {s['highest_use_joint']} {100*s['highest_use']:.0f} %")
    for dt in (1e-4, 2.5e-5): D2 = Dyn(dt=dt); s = summary(D2, D2.run(impactor(kpad=200.))); out[f'step_check_dt{dt:g}'] = dict(F=s['peak_force_N'], M=s['worst_moment_Nm']); print('step size check dt', dt, round(s['peak_force_N']), round(s['worst_moment_Nm'], 1))
    D3 = Dyn(x=100., z=5.); s = summary(D3, D3.run(impactor(kpad=200.), T=.25)); out['EN1728_second_point_lean_side_x100'] = s; print('second impact point X 100 (about 80 mm from the lean-side seat edge)', s['worst_joint'], round(s['worst_moment_Nm'], 1), round(s['peak_force_N']), 'use', s['highest_use_joint'], round(s['highest_use'], 2)); D4 = Dyn(x=7.8, z=70.); s = summary(D4, D4.run(impactor(kpad=200.))); out['EN1728_second_point_front_z70'] = s; print('second impact point 100 mm behind the front edge', s['worst_joint'], round(s['worst_moment_Nm'], 1), round(s['peak_force_N']), 'use', s['highest_use_joint'], round(s['highest_use'], 2))
    for h in (5., 10., 15., 25., 50., 100., 200.):
        H = D.run(person(drop=h), T=.3, keep=2); s = summary(D, H); s['ratio_to_body_weight'] = s['peak_force_N']/(110*9.81); s2 = summary(D, D.run(person(drop=h, ramp=False), T=.08)); s['second_assumption_full_damping'] = dict(peak_force_N=s2['peak_force_N'], ratio_to_body_weight=s2['peak_force_N']/(110*9.81), worst_moment_Nm=s2['worst_moment_Nm'], highest_use=s2['highest_use'], highest_use_joint=s2['highest_use_joint'], highest_use_moment_Nm=s2['highest_use_moment_Nm']); out[f'person110_drop{h:g}'] = s; hist[f'per{h:g}'] = H
        print(f"110 kg person, free drop {h:.0f} mm: peak force {s['peak_force_N']:.0f} N = {s['ratio_to_body_weight']:.2f} x body weight, worst joint {s['worst_joint']} {s['worst_moment_Nm']:.1f} N.m | full damping from first touch: {s2['peak_force_N']:.0f} N, {s2['worst_moment_Nm']:.1f} N.m | use of the mean strength {s['highest_use_joint']} {100*s['highest_use']:.0f} %, second assumption {s2['highest_use_joint']} {100*s2['highest_use']:.0f} %")
    soft_run(out)
    json.dump(out, open(ROOT+'/fea/global/impact.json', 'w'), indent=1); os.makedirs(ROOT+'/fea/global/work', exist_ok=True); np.savez_compressed(ROOT+'/fea/global/work/impact_hist.npz', **{f'{k}_{q}': v.astype(np.float32) for k, H in hist.items() for q, v in H.items()})
