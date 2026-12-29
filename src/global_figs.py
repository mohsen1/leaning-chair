"""Charts for docs/engineering/structure.md. usage: global_figs.py [solid json, default solid_h10.json] [names of figures...]"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp, global_run as gr
from global_frame import JID, JT
from global_style import *
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Polygon
D = os.path.join(gr.ROOT, 'docs', 'engineering'); G = gr.OUT; J = lambda f: json.load(open(os.path.join(G, f))); SRC = sys.argv[1] if len(sys.argv) > 1 else 'solid_h10.json'
SHORT = dict(S1='S1 seat static', S2='S2 seat + back', S3='S3 front edge', S4='S4 leg forward', S5a='S5a sideways to lean', S5b='S5b sideways away', D1='D1 durability seat + back', D2='D2 durability corner', U1='U1 110 kg, centred', U2='U2 110 kg, off centre'); KEYS = list(SHORT); CAP = lambda: json.load(open(os.path.join(gr.ROOT, 'fea', 'joint_capacity.json'))); MA = lambda: CAP()['J02']['M_mean_Nm']; hyp = lambda b: float(np.hypot(b['M'][1], b['M'][2]))
def moments():
    R = J(SRC); ks = [k for k in KEYS if k in R]; A = np.array([[hyp(R[k]['joints'][j]) for j in JT] for k in ks]); fig, ax = plt.subplots(figsize=(10.6, 4.6)); cm = LinearSegmentedColormap.from_list('b', BLUES); im = ax.imshow(A, cmap=cm, vmin=0, vmax=62, aspect='auto'); ax.grid(False)
    for i in range(len(ks)):
        for j in range(14): ax.text(j, i, f'{A[i, j]:.0f}', ha='center', va='center', fontsize=9, color='white' if A[i, j] > 32 else INK, fontweight='bold' if A[i, j] >= 40 else 'normal')
    ax.set_xticks(range(14)); ax.set_xticklabels([f'{JID[j]}\n{j}' for j in JT], fontsize=8.5); ax.set_yticks(range(len(ks))); ax.set_yticklabels([SHORT[k] for k in ks]); ax.set_xticks(np.arange(-.5, 14), minor=True); ax.set_yticks(np.arange(-.5, len(ks)), minor=True); ax.grid(which='minor', color='white', lw=2); ax.tick_params(which='minor', length=0); [s.set_visible(False) for s in ax.spines.values()]
    cb = fig.colorbar(im, ax=ax, pad=.015, fraction=.03); cb.outline.set_visible(False); cb.set_label('bending moment, N·m'); ax.set_title('Bending moment in each joint, solid model (perfect joints)'); fig.text(.125, -.02, 'L / R = left / right end, r / f = rear / front end. P05 front rail, P06 rear rail, P07 back rail, P08 / P09 side rails, P10 / P11 low stretchers.', color=INK2, fontsize=8.5); save(fig, D+'/fig_global_moments.png')
def compare():
    C = J('frame_calibration.json')['compare']; fig, axs = plt.subplots(1, 2, figsize=(10, 4.6), sharey=True); ks = [k for k in KEYS if k in C]; y = np.arange(len(ks))[::-1]
    for ax, f, t in ((axs[0], lambda c, w: max(c[w].values()), 'Largest joint moment, N·m'), (axs[1], lambda c, w: c[{'solid': 'disp_solid', 'frame_default': 'disp_default', 'frame_fitted': 'disp_fitted'}[w]], 'Movement of the back rail, mm')):
        for w, col, lab, m in (('solid', S1, 'solid model', 'o'), ('frame_default', S2, 'frame3d.py, first joint springs', 's'), ('frame_fitted', S3, 'frame with springs fitted to the solid', 'D')): ax.plot([f(C[k], w) for k in ks], y, m, ms=8, color=col, mec='white', mew=1.2, label=lab, ls='none')
        ax.set_title(t); ax.grid(axis='y', visible=True); ax.set_xlim(0); ax.spines['left'].set_visible(False)
    axs[0].set_yticks(y); axs[0].set_yticklabels([SHORT[k] for k in ks]); axs[0].legend(loc='upper center', bbox_to_anchor=(1.05, -.08), ncol=3); save(fig, D+'/fig_global_compare.png')
def convergence():
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.6)); hs = [h for h in (30, 10, 6, 5) if os.path.exists(f'{G}/solid_h{h}.json')]; RR = {h: J(f'solid_h{h}.json') for h in hs}; ks = [('S2', S1, 'S2'), ('S5a', S2, 'S5a')]
    for ax, f, t in ((axs[0], lambda r: r['max_disp'], 'Largest movement, mm'), (axs[1], lambda r: max(hyp(b) for b in r['joints'].values()), 'Largest joint moment, N·m'), (axs[2], lambda r: max(b['sigma'] for b in r['nominal'].values()), 'Largest member stress, N/mm²')):
        for k, col, lab in ks:
            q = [(RR[h][k]['dof']/1000, f(RR[h][k])) for h in hs if k in RR[h]]; ax.plot(*zip(*q), '-o', color=col, ms=8, mec='white', mew=1.2); ax.annotate(lab, q[-1], (8, 0), textcoords='offset points', va='center')
        ax.set_title(t); ax.set_ylim(0, 1.12*ax.dataLim.y1); ax.set_xlim(0, 560); ax.set_xlabel('unknowns, thousands')
    fig.tight_layout(); save(fig, D+'/fig_global_convergence.png')
def sweep():
    T = J('sensitivity.json'); S = T['stiffness_sweep']; k = np.array([float(q) for q in S])/1e6; fig, ax = plt.subplots(figsize=(8.4, 4.8)); ax.axvspan(.5, 1.5, color=GRID, lw=0, alpha=.7); ax.axvspan(3.5, 11, color='#cce3fd', lw=0, alpha=.5); ax.set_xscale('log')
    for c, col, lab in (('S2', S1, 'S2 seat + back'), ('S5a', S2, 'S5a sideways to lean'), ('S4', S3, 'S4 leg forward'), ('S1', S5, 'S1 seat static')): v = [max(S[q][c]['M'].values()) for q in S]; ax.plot(k, v, '-o', color=col, ms=7, mec='white', mew=1.2); ax.annotate(lab, (k[-1], v[-1]), (9, 0), textcoords='offset points', va='center')
    ax.axhline(MA(), color=INK2, lw=1.5, ls=(0, (6, 4))); ax.text(.42, MA()+1.5, f'estimated mean strength of a type A joint, {MA():.0f} N·m', fontsize=8.8, color=INK2); ax.set_xticks([.5, 1, 2, 4, 8, 20]); ax.set_xticklabels(['500', '1,000', '2,000', '4,000', '8,000', '20,000']); ax.minorticks_off(); ax.set_xlim(.4, 60); ax.set_ylim(0, 80); ax.set_xlabel('joint stiffness, N·m per radian'); ax.set_ylabel('largest joint moment, N·m'); ax.text(.87, 3, 'published tests,\nsingle tenons', ha='center', fontsize=8.8, color=INK2); ax.text(6.2, 3, 'solid model\n(perfect glue)', ha='center', fontsize=8.8, color=INK2); ax.set_title('Stiffer joints attract more moment in the sideways test, not in the back test'); save(fig, D+'/fig_global_stiffness_sweep.png')
def tornado():
    T = J('sensitivity.json'); tor, nom = T['tornado'], T['tornado_nominal']; nm = dict(cap='joint strength (CoV 25 %)', kj='joint stiffness (1,000 to 11,500 N·m/rad)', E='stiffness of the wood (CoV 16 %)', sec='section 30 mm (± 0.16 mm)', theta='lean angle (± 0.25°)', dx='load position sideways (± 16 mm)', dz='load position front to back (± 16 mm)', rho='density (CoV 10 %)'); fig, axs = plt.subplots(1, 3, figsize=(12, 3.9), sharey=True)
    panels = ((axs[0], 'S5a', 'util', 'Sideways test: joint use'), (axs[1], 'S2', 'util', 'Back test: joint use'), (axs[2], 'U1', 'sway', 'Daily use: sway of the back, mm')); order = sorted(nm, key=lambda k: abs(tor[k][1]['util']['S5a']-tor[k][0]['util']['S5a'])); y = np.arange(len(order))
    for ax, c, q, t in panels:
        n = nom[q][c]
        for i, k in enumerate(order):
            a, b = tor[k][0][q][c], tor[k][1][q][c]
            for v, col in ((a, S1), (b, S2)): ax.barh(i, v-n, left=n, height=.5, color=col, edgecolor='white', lw=1)
        ax.axvline(n, color=INK2, lw=1); ax.set_title(t); ax.grid(axis='y', visible=False); ax.spines['left'].set_visible(False); ax.text(n, len(order)-.35, f'nominal {n:.2f}' if q == 'util' else f'nominal {n:.1f}', ha='center', fontsize=8.5, color=INK2, bbox=dict(fc='white', ec='none', pad=1.5))
        if q == 'util': ax.set_xlabel('moment / mean strength'); ax.axvline(1, color=INK2, lw=1.5, ls=(0, (6, 4)))
        ax.set_ylim(-.6, len(order)+.1)
    axs[0].set_yticks(y); axs[0].set_yticklabels([nm[k] for k in order]); fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=S1), plt.Rectangle((0, 0), 1, 1, color=S2)], labels=['input at its low value (5 %)', 'input at its high value (95 %)'], loc='lower center', ncol=2, bbox_to_anchor=(.5, -.07)); fig.tight_layout(); save(fig, D+'/fig_global_tornado.png')
def mc():
    T = J('sensitivity.json'); B, A = T['all_forces']['bending_only'], T['all_forces']['larger']; ks = ['S2', 'D1', 'S5b', 'S4', 'S5a', 'D2', 'U2', 'S1', 'S3', 'U1']; ks = [k for k in ks if k in B]; fig, ax = plt.subplots(figsize=(9.6, 5.6)); y = np.arange(len(ks))[::-1]; XM = 1.8; f = lambda p: f'{100*p:.0f} %' if p >= .01 else 'below 1 %'
    for i, k in zip(y, ks):
        for d, (lo, m, hi), col, p, x in ((.17, A[k]['use_p5_50_95'], S1, A[k]['share_overloaded'], XM+.05), (-.17, B[k]['use_p5_50_95'], S2, B[k]['share_overloaded'], XM+.42)): ax.plot([lo, hi], [i+d]*2, color=col, lw=5, solid_capstyle='round', alpha=.35); ax.plot(m, i+d, 'o', ms=8, color=col, mec='white', mew=1.5); ax.text(x, i, f(p), va='center', fontsize=9, color=INK, clip_on=False)
    ax.axvline(1, color=INK2, lw=1.5, ls=(0, (6, 4))); ax.text(1.015, len(ks)-.4, 'load = strength', fontsize=8.8, color=INK2); ax.text(XM+.05, len(ks)-.3, 'share overloaded:\nall forces', fontsize=8.8, color=INK2, va='center'); ax.text(XM+.42, len(ks)-.3, '\nbending only', fontsize=8.8, color=INK2, va='center')
    ax.set_yticks(y); ax.set_yticklabels([SHORT[k] for k in ks]); ax.set_xlim(0, XM); ax.set_xticks(np.arange(0, 1.76, .25)); ax.set_ylim(-.6, len(ks)-.2); ax.grid(axis='y', visible=False); ax.set_xlabel('highest joint use, load / strength (dot = middle value, bar = 5 % to 95 % of the simulated chairs)\nD1 and D2: against the strength that is left after the load cycles')
    ax.legend(handles=[plt.Line2D([], [], marker='o', ms=8, mec='white', color=c, lw=5, alpha=1) for c in (S1, S2)], labels=['all joint forces together (counts)', 'bending moment only'], loc='upper left', bbox_to_anchor=(0, -.16), ncol=2); ax.set_title(f"Spread of the highest joint use over {T['n']:,} simulated chairs", pad=16); ax.spines['left'].set_visible(False); save(fig, D+'/fig_global_montecarlo.png')
def impact():
    I = J('impact.json'); H = np.load(G+'/work/impact_hist.npz'); st = np.array([CAP()[JID[j]]['M_mean_Nm'] for j in JT]); fig, axs = plt.subplots(2, 2, figsize=(10.4, 6), sharex='col', sharey='row')
    for ax, sets, t, xl in ((axs[:, 0], (('imp100', S1, '100'), ('imp200', S2, '200'), ('imp500', S3, '500 N/mm')), 'EN 1728 impactor, 25 kg from 180 mm', 100), (axs[:, 1], (('per10', S1, '10'), ('per25', S2, '25'), ('per50', S3, '50 mm drop')), '110 kg person dropping onto the seat', 300)):
        for k, col, lab in sets:
            ax[0].plot(H[k+'_t'], H[k+'_F']/1000, color=col, label=lab); ax[1].plot(H[k+'_t'], 100*(H[k+'_M']/st).max(1), color=col)
        ax[0].set_title(t); ax[0].set_xlim(0, xl); ax[0].set_ylim(0, 4.2); ax[1].set_ylim(0, 290); ax[1].axhline(100, color=INK2, lw=1.5, ls=(0, (6, 4))); ax[1].set_xlabel('time after contact, ms')
    axs[0, 0].legend(title='stiffness of pad and foam', loc='upper right'); axs[0, 1].legend(title='free drop height', loc='upper right'); axs[0, 0].set_ylabel('force on the seat, kN'); axs[1, 0].set_ylabel('highest joint use, % of mean strength'); axs[1, 1].text(298, 106, 'moment = estimated mean strength', ha='right', fontsize=8.5, color=INK2); fig.tight_layout(); save(fig, D+'/fig_global_impact.png')
def mechanism():
    R = J(SRC)['S1']; h = J('hand_check.json')['S1']['hand']; hs = J('hand_check.json')['S1']; W = lambda e, f: np.array(cp.to_world((e, f, 0))[:2]); fig, axs = plt.subplots(1, 2, figsize=(11.6, 6)); M = cp.members()
    for ax in axs:
        ax.set_aspect('equal'); ax.grid(False); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.plot([-330, 330], [0, 0], color=INK, lw=1)
    ax = axs[0]; bx = lambda b: Polygon([W(b[0][0], b[1][0]), W(b[0][1], b[1][0]), W(b[0][1], b[1][1]), W(b[0][0], b[1][1])], fc=WOOD, ec='white')
    for p in ('P01', 'P02', 'P06', 'P07'): ax.add_patch(bx(M[p]['box']))
    fL, fR, qL, qR = W(15, 0), W(385, cp.derived()['h']), W(15, 430), W(355, 430)
    for f_, q, nm, V, lx, side in ((fL, qL, 'left', h['left']['vertical_N'], h['left']['lever_X_mm'], -1), (fR, qR, 'right', h['right']['vertical_N'], h['right']['lever_X_mm'], 1)):
        ax.annotate('', (f_[0], 2), (f_[0], -95), arrowprops=dict(arrowstyle='-|>', color=S1, lw=2.4)); ax.text(f_[0]+8, -70, f'{V:.0f} N', va='center'); ax.plot([f_[0], f_[0]], [0, q[1]], color=S1, lw=1.2); ax.plot(*q, 'o', ms=8, color=S2, mec='white', mew=1.2); ax.annotate('', (q[0], q[1]-70), (f_[0], q[1]-70), arrowprops=dict(arrowstyle='<->', color=S2, lw=1.4)); ax.text((f_[0]+q[0])/2+(46 if side < 0 else 78), q[1]-96, f'{lx:.0f} mm', ha='center')
    y = 520; ax.annotate('', (8, 445), (8, 590), arrowprops=dict(arrowstyle='-|>', color=S1, lw=2.4)); ax.text(16, 575, '1300 N on the seat'); ax.set_xlim(-330, 340); ax.set_ylim(-110, 870); ax.set_title('Each foot pushes up beside the joint, not under it')
    ax = axs[1]
    for p in ('P01', 'P02'): ax.plot(*zip(W(0 if p == 'P01' else 370, M[p]['box'][1][0]), W(0 if p == 'P01' else 370, M[p]['box'][1][1])), color=AXIS, lw=5, solid_capstyle='butt')
    for j, col, off, nm in (('P07', S3, 0, 'back rail'), ('P06', S2, 0, 'rear seat rail'), ('P05', S1, -120, 'front seat rail')):
        f = np.mean(M[j]['box'][1]); a, b = W(15, f), W(355, f); mL, mR = R['joints'][j+'L']['M'][2], R['joints'][j+'R']['M'][2]; n = np.array([np.sin(np.radians(10)), np.cos(np.radians(10))]); sh = np.array([0, off]); a, b = a+sh, b+sh; ax.plot(*zip(a, b), color=AXIS, lw=2); t = np.linspace(0, 1, 20); val = (-mL*(1-t)+mR*t)*4.0; P = a+(b-a)*t[:, None]; Q = P+val[:, None]*n; ax.fill(np.r_[P[:, 0], Q[::-1, 0]], np.r_[P[:, 1], Q[::-1, 1]], color=col, alpha=.25, lw=0); ax.plot(Q[:, 0], Q[:, 1], color=col); ax.text(*(a+[-32, 0]), f'{abs(mL):.1f}', ha='right', va='center', fontweight='bold'); ax.text(*(b+[34, 0]), f'{abs(mR):.1f} N·m', ha='left', va='center', fontweight='bold'); ax.text(*(a+(b-a)*(.24 if off or j == 'P07' else .74)+[0, -42 if off or j == 'P07' else 36]), nm, ha='center', va='center', color=INK2)
    ax.set_xlim(-330, 380); ax.set_ylim(-110, 870); ax.set_title(f"Six rail ends share {abs(hs['solid_rail_end_sum_Nm']):.0f} N·m (hand calculation {hs['hand_total_Nm']:.0f})"); ax.text(20, -45, 'S-shaped bending: the rails try to stop the side frames from folding over', ha='center', color=INK2, fontsize=9); fig.tight_layout(); save(fig, D+'/fig_global_mechanism.png')
def v1v2():
    """use of the estimated mean strength before and after the change to twin tenons (bending moment only)"""
    Q = json.load(open(os.path.join(gr.ROOT, 'fea', 'summary.json')))['v1_v2']; Q = sorted(Q, key=lambda q: q['moment_v1']/q['strength_v1']); fig, ax = plt.subplots(figsize=(8.6, .42*len(Q)+1.4)); y = np.arange(len(Q))
    a = np.array([100*q['moment_v1']/q['strength_v1'] for q in Q]); b = np.array([100*q['moment_v2']/q['strength_v2'] for q in Q]); ax.hlines(y, b, a, color=AXIS, lw=2); ax.plot(a, y, 's', ms=9, color=S2, mec='white', mew=1.2, label='version 1, one 10 mm tenon'); ax.plot(b, y, 'o', ms=10, color=S1, mec='white', mew=1.2, label='version 3, loose twin tenons'); ax.axvline(100, color=INK2, lw=1.5, ls=(0, (6, 4)))
    for i in range(len(Q)):
        for v, w, col in ((a[i], b[i], INK2), (b[i], a[i], INK)): r = v > w; ax.text(v+(2.6 if r else -2.6), i, f'{v:.0f} %', va='center', ha='left' if r else 'right', fontsize=8.8, color=col, bbox=dict(fc='white', ec='none', pad=1))
    ax.set_yticks(y); ax.set_yticklabels([f"{q['joint']}, {SHORT[q['case']]}" for q in Q]); ax.set_xlim(0, 140); ax.set_ylim(-.7, len(Q)-.3); ax.grid(axis='y', visible=False); ax.spines['left'].set_visible(False); ax.set_xlabel('bending moment as a share of the estimated mean joint strength, %'); ax.set_title('What the twin tenons changed'); ax.legend(loc='upper center', bbox_to_anchor=(.5, -.16), ncol=2); save(fig, D+'/fig_global_v1_v2.png')
def raster(P, T, C, eye, target, size=(760, 860), scale=1., edge=None, light=(.35, -.75, .9), ss=2):
    """small z-buffer renderer (parallel projection). P points (CAD axes, z up), T triangles, C colour per triangle corner (m,3,3), edge (m,3) = draw the side opposite to corner i"""
    e, t = np.array(eye, float), np.array(target, float); d = t-e; d /= np.linalg.norm(d); r = np.cross(d, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, d); W_, H_ = size[0]*ss, size[1]*ss; Q = np.stack([(P-t)@r*scale*ss+W_/2, H_/2-(P-t)@u*scale*ss, (P-t)@d], 1); img = np.ones((H_, W_, 3)); zb = np.full((H_, W_), np.inf); l = np.array(light)/np.linalg.norm(light)
    n = np.cross(P[T[:, 1]]-P[T[:, 0]], P[T[:, 2]]-P[T[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; n *= -np.sign(n@d)[:, None]; sh = .62+.38*np.clip(n@l, 0, 1)
    for k in range(len(T)):
        q = Q[T[k]]; x0, x1 = int(max(0, np.floor(q[:, 0].min()))), int(min(W_-1, np.ceil(q[:, 0].max()))); y0, y1 = int(max(0, np.floor(q[:, 1].min()))), int(min(H_-1, np.ceil(q[:, 1].max())))
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1+1)+.5, np.arange(y0, y1+1)+.5); A = (q[1, 0]-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(q[1, 1]-q[0, 1])
        if abs(A) < 1e-9: continue
        w1 = ((X-q[0, 0])*(q[2, 1]-q[0, 1])-(q[2, 0]-q[0, 0])*(Y-q[0, 1]))/A; w2 = ((q[1, 0]-q[0, 0])*(Y-q[0, 1])-(X-q[0, 0])*(q[1, 1]-q[0, 1]))/A; w = np.stack([1-w1-w2, w1, w2], -1); ins = (w > -1e-6).all(-1)
        if not ins.any(): continue
        z = w@q[:, 2]; zz = zb[y0:y1+1, x0:x1+1]; ok = ins & (z < zz-1e-9)
        if not ok.any(): continue
        c = (w@C[k])*sh[k]
        if edge is not None:
            L = [np.linalg.norm(q[(i+2) % 3, :2]-q[(i+1) % 3, :2]) for i in range(3)]
            for i in range(3):
                if edge[k][i]: c = np.where((w[..., i]*abs(A)/max(L[i], 1e-9) < .55*ss)[..., None], c*.45, c)
        zz[ok] = z[ok]; img[y0:y1+1, x0:x1+1][ok] = c[ok]
    return np.clip(img.reshape(size[1], ss, size[0], ss, 3).mean((1, 3)), 0, 1)
def stress3d():
    import base64; V = os.path.join(gr.ROOT, 'fea', 'viewer'); m = json.load(open(V+'/mesh.json')); dec = lambda s, t: np.frombuffer(base64.b64decode(s), t); P = dec(m['positions'], '<i2').reshape(-1, 3)*m['positionScale']; I = dec(m['indices'], '<u2').reshape(-1, 3).astype(int); ks = [q['id'] for q in json.load(open(V+'/index.json'))['cases']]; X = lambda q: q[:, [0, 2, 1]]*[1, -1, 1]
    cm = LinearSegmentedColormap.from_list('d', ['#0e3d7e', '#257de0', '#9dc8f7', '#efefef', '#f6b0ae', '#ec4647', '#8c1c1d']); fig, axs = plt.subplots(2, 3, figsize=(11.6, 9.4)); view = dict(eye=(700, -1750, 1000), target=(15, 0, 425), scale=.86)
    ghost = raster(X(P), I, np.full((len(I), 3, 3), .87), **view)
    for ax, k in zip(axs.ravel(), ks):
        c = json.load(open(f'{V}/case_{k}.json')); U = dec(c['displacement'], '<i2').reshape(-1, 3)*c['displacementScale']; s = dec(c['scalar'], '<i2')*c['scalarScale']; ex = c['suggestedExaggeration']; col = cm(np.clip(s/60+.5, 0, 1))[:, :3]; im = raster(X(P+ex*U), I, col[I], **view); back = (im > .999).all(-1); im[back] = ghost[back]*.45+.55; ax.imshow(im); ax.axis('off'); ax.set_title(SHORT[k], fontsize=10); ax.text(.02, -.01, f"largest movement {c['maxDisplacement']:.1f} mm, drawn {ex} times larger", transform=ax.transAxes, fontsize=8.5, color=INK2, va='top')
    fig.subplots_adjust(wspace=.02, hspace=.12); cb = fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(-30, 30), cmap=cm), ax=axs, orientation='horizontal', fraction=.025, pad=.05, aspect=50); cb.outline.set_visible(False); cb.set_label('stress along the grain, N/mm² (blue = compression, red = tension; mean strength of ash about 50 in compression, 105 in bending)'); save(fig, D+'/fig_global_stress.png')
def mesh():
    from global_mesh import Mesh; m = Mesh(10.); d = cp.derived(); X = (m.X@np.array([d['E'], d['F'], d['Z']])+np.array(d['A']))[:, [0, 2, 1]]*[1, -1, 1]; col = {'f': '#e3c08e', 'e': '#8fb8e8', 'z': '#a9dcb9', 's': '#f3e3c6'}; rgb = {k: np.array([int(v[i:i+2], 16)/255 for i in (1, 3, 5)]) for k, v in col.items()}; ec = m.X[m.conn[:, :8]].mean(1)
    typ = np.array(['s' if b == 'P12' else 'e' if b[0] == 'D' else m.M[b]['axis'] for b in m.bodies])[m.elb]
    def tris(sel):
        q = np.vstack([m.conn[sel][:, m.FACE[k][:4]] for k in range(6)]); t = np.tile(typ[sel], 6); _, inv, cnt = np.unique(np.sort(q, 1), axis=0, return_inverse=True, return_counts=True); k = cnt[inv.ravel()] == 1; q, t = q[k], t[k]; C = np.array([rgb[a] for a in t]); T = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); E = np.vstack([np.tile([1, 0, 1], (len(q), 1)), np.tile([1, 1, 0], (len(q), 1))]); return T, np.repeat(np.vstack([C, C])[:, None], 3, 1), E
    T, C, E = tris(np.ones(len(m.conn), bool)); a = raster(X, T, C, (700, -1750, 1000), (15, 0, 425), size=(1000, 1130), scale=1.16, edge=E)
    sel = (ec[:, 0] < 62) & (ec[:, 1] > 398) & (ec[:, 1] < 430) & (ec[:, 2] > 135); T, C, E = tris(sel); tg = X[np.unique(m.conn[sel])].mean(0); b = raster(X, T, C, (tg[0]+260, tg[1]-620, tg[2]+1250), tg, size=(1000, 1130), scale=9.6, edge=E)
    fig, axs = plt.subplots(1, 2, figsize=(11.4, 6.6))
    for ax, im, t in zip(axs, (a, b), (f'Middle mesh, {len(m.conn):,} bricks', 'Front-left corner, top sawn off: twin tenons of J01 and J08')): ax.imshow(im); ax.axis('off'); ax.set_title(t)
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in col.values()], labels=['grain along the legs', 'grain left to right (rails, seat tenons)', 'grain front to back (side rails, stretchers)', 'seat, grain left to right'], loc='lower center', ncol=4, fontsize=9); fig.tight_layout(rect=(0, .05, 1, 1)); save(fig, D+'/fig_global_mesh.png')
ALL = dict(moments=moments, compare=compare, convergence=convergence, sweep=sweep, tornado=tornado, mc=mc, impact=impact, mechanism=mechanism, stress3d=stress3d, mesh=mesh, v1v2=v1v2)
if __name__ == '__main__':
    for n in (sys.argv[2:] or ALL): ALL[n]()
