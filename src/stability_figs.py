"""Figures for docs/engineering/stability.md from fea/global/stability.json"""
import os, sys, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chair_params as cp, stability as sb
from global_style import *
from matplotlib.patches import Polygon, Rectangle
ROOT = sb.ROOT; D = os.path.join(ROOT, 'docs', 'engineering'); os.makedirs(D, exist_ok=True); R = json.load(open(ROOT+'/fea/global/stability.json')); r = R['10']; en = r['en1022']; c = r['cog']; xL, xR = r['contact']['xL'], r['contact']['xR']; W = lambda e, f, z: np.array(cp.to_world((e, f, z))); d = cp.derived()
def plan():
    fig, ax = plt.subplots(figsize=(8.2, 7.2)); ax.set_aspect('equal'); ax.grid(False)
    seat = [W(15, d['seat_left'][1], -170), W(355, d['seat_right'][1], -170), W(355, d['seat_right'][1], 170), W(15, d['seat_left'][1], 170)]; ax.add_patch(Polygon([(p[0], -p[2]) for p in seat], fc='#f4f4f4', ec=AXIS, lw=1))
    for pid in ('P05', 'P06', 'P08', 'P09'):
        b = cp.members()[pid]['box']; q = [W(b[0][i], b[1][1], b[2][j]) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]; ax.add_patch(Polygon([(p[0], -p[2]) for p in q], fc=WOOD, ec='none'))
    ax.add_patch(Rectangle((xL, -199), xR-xL, 398, fc=S1, alpha=.10, ec='none')); ax.plot([xL, xR, xR, xL, xL], [-199, -199, 199, 199, -199], color=S1, lw=1.5)
    fw = r['contact'].get('flat_foot_width_mm', 0.0)
    for x, sgn in ((xL, 1), (xR, -1)):
        for z in (-199, 171):
            if fw > 1.0:
                ax.add_patch(Rectangle((x if sgn > 0 else x-fw, -z-28), fw, 28, fc=INK, ec='none'))
            else:
                ax.plot([x, x], [-z, -z-28], color=INK, lw=4, solid_capstyle='butt')
    ax.plot(c[0], -c[2], 'o', ms=10, mfc='white', mec=INK, mew=2); ax.annotate('centre of gravity\nof the empty chair', (c[0], -c[2]), (-60, 158), ha='center', va='center', color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS))
    lab = {'Forwards (7.3.1)': ('Forwards\n+38.7', (0, -24), 'center'), 'Corner front, lean side (7.3.3)': None, 'Corner front, other side (7.3.3)': None, 'Sideways, lean side (7.3.4)': None, 'Sideways, other side (7.3.4)': None, 'Rearwards (7.3.6)': None}
    pos = {'Forwards (7.3.1)': (0, 14, 'center', 'bottom'), 'Corner front, lean side (7.3.3)': (14, 2, 'left', 'center'), 'Corner front, other side (7.3.3)': (0, 14, 'center', 'bottom'), 'Sideways, lean side (7.3.4)': (14, 0, 'left', 'center'), 'Sideways, other side (7.3.4)': (0, 13, 'center', 'bottom'), 'Rearwards (7.3.6)': (0, -13, 'center', 'top')}
    for k, v in en.items():
        if k[0] == '_': continue
        x, z = v['load_point_XZ']; ok = v['passes']; ax.plot(x, -z, 'o' if ok else 'X', ms=11, mfc=GOOD if ok else CRIT, mec='white', mew=1.5, zorder=5); dx, dy, ha, va = pos[k]; nm = k.split(' (')[0].replace('Corner front', 'Corner'); ax.annotate(f"{nm}\n{'pass' if ok else 'FAIL'}, {v['net_Nm']:+.1f} N·m", (x, -z), (dx, dy), textcoords='offset points', ha=ha, va=va, fontsize=8.8, color=INK, bbox=dict(fc='white', ec='none', alpha=.8, pad=1), zorder=6)
    x_side = en['Sideways, lean side (7.3.4)']['load_point_XZ'][0]; ov = x_side - xR
    ax.fill_between([xR, x_side], -250, -234, color=CRIT, lw=0); ax.plot([x_side, x_side], [-14, -252], color=CRIT, lw=1); ax.plot([xR, xR], [-205, -252], color=S1, lw=1); ax.text(x_side+8, -242, f'load point {ov:.0f} mm outside the foot line', va='center', fontsize=8.8)
    ax.text(-5, -272, 'FRONT (viewer stands here; the sitter looks this way)', ha='center', color=INK2, fontsize=9); ax.text(-5, 214, 'REAR', ha='center', color=INK2); ax.text(262, 150, "LEAN SIDE\nviewer's right\nsitter's LEFT hand", ha='left', va='center', color=INK2); ax.text(-262, 150, "OTHER SIDE\nviewer's left\nsitter's right hand", ha='right', va='center', color=INK2)
    ax.set_xlim(-390, 400); ax.set_ylim(-285, 230); ax.set_xticks([]); ax.set_yticks([]); [s.set_visible(False) for s in ax.spines.values()]; ax.set_title('View from above: support area of the feet (blue) and the EN 1022 load points'); save(fig, D+'/fig_stab_plan.png')
def polar():
    fig = plt.figure(figsize=(7.6, 7.2)); ax = fig.add_subplot(projection='polar'); ax.set_theta_direction(-1); H = sb.hull(sb.feet(None, cp.ARRIS)); P, Wc = 80*sb.G, r['mass_kg']*sb.G; cg = (P*np.array([r['seat_centre'][0], 5.])+Wc*np.array([c[0], c[2]]))/(P+Wc)      # drawn at 0.25 deg so that the corners are sharp; values in the table are at 5 deg
    th = np.radians(np.arange(0, 360.25, .25)); a = np.array([sb.reach(cg, H, t) for t in th])*(P+Wc)/P; b = np.array([sb.reach((c[0], c[2]), H, t) for t in th]); ax.plot(th, a, color=S1, label='80 kg person seated: how far their centre of gravity can move'); ax.fill(th, a, color=S1, alpha=.08); ax.plot(th, b, color=S2, label='empty chair: distance from its centre of gravity to the foot line')
    ax.set_rlim(0, 360); ax.set_rticks([100, 200, 300]); ax.set_yticklabels(['100', '200', '300 mm'], color=INK2, fontsize=8.5); ax.set_rlabel_position(67); ax.set_xticks(np.radians(np.arange(0, 360, 30))); ax.set_xticklabels(["lean side\n(sitter's left)", '30°', '60°', 'front', '120°', '150°', "other side\n(sitter's right)", '210°', '240°', 'rear', '300°', '330°']); ax.spines['polar'].set_visible(False); ax.tick_params(pad=8)
    for ang, off in ((0, (0, 16)), (90, (30, 8)), (180, (0, 12)), (270, (30, 7))):
        v = r['person80_shift_mm'][ang//5]; ax.plot(np.radians(ang), v, 'o', ms=8, color=S1, mec='white', mew=1.5); ax.annotate(f'{v:.0f} mm', (np.radians(ang), v), off, textcoords='offset points', ha='center', fontsize=9, bbox=dict(fc='white', ec='none', pad=1, alpha=.85))
    v = r['empty_reach_mm'][0]; ax.set_title('Tipping margin in every direction (seen from above)', pad=22); ax.legend(loc='upper center', bbox_to_anchor=(.5, -.08), ncol=1); save(fig, D+'/fig_stab_polar.png')
def front():
    fig, ax = plt.subplots(figsize=(8.4, 6.6)); ax.set_aspect('equal'); ax.grid(False); M = cp.members(); q = lambda b, z=0: [tuple(W(*p, z)[:2]) for p in ((b[0][0], b[1][0]), (b[0][1], b[1][0]), (b[0][1], b[1][1]), (b[0][0], b[1][1]))]
    def q(b, z=0):
        pts = [tuple(W(*p, z)[:2]) for p in ((b[0][0], b[1][0]), (b[0][1], b[1][0]), (b[0][1], b[1][1]), (b[0][0], b[1][1]))]
        if not cp.FLAT_FEET: return pts
        # Clip polygon at floor plane Y = 0 so flat-cut feet render flush on the floor
        out = []
        for a, c_ in zip(pts, pts[1:]+pts[:1]):
            if a[1] >= 0: out.append(a)
            if (a[1] < 0) != (c_[1] < 0):
                t_ = -a[1]/(c_[1]-a[1]); out.append((a[0]+t_*(c_[0]-a[0]), 0.0))
        return out
    for pid in ('P01', 'P02', 'P07', 'P03', 'P04', 'P05'): ax.add_patch(Polygon(q(M[pid]['box']), fc=WOOD if pid in ('P03', 'P04', 'P05') else '#eeeeee', ec='white', lw=1))
    s = [W(15, d['seat_left'][0], 0), W(355, d['seat_right'][0], 0), W(355, d['seat_right'][1], 0), W(15, d['seat_left'][1], 0)]; ax.plot([p[0] for p in s]+[s[0][0]], [p[1] for p in s]+[s[0][1]], color=INK2, lw=1)
    ax.plot([-330, 330], [0, 0], color=INK, lw=1.2); ax.plot([xR, xR], [0, 620], color=S1, lw=1.5, ls=(0, (6, 4))); ax.text(xR-6, 640, 'outer edge of the flat\nright-hand feet', ha='right', color=INK2, fontsize=9); ax.plot([xR, xL], [0, 0], 'o', ms=8, color=S1, mec='white')
    y = en['_geom']['seat_y']; x_side = en['Sideways, lean side (7.3.4)']['load_point_XZ'][0]; ov = x_side - xR
    ax.annotate('', (x_side, y+3), (x_side, y+120), arrowprops=dict(arrowstyle='-|>', color=CRIT, lw=2.2)); ax.text(x_side+8, y+112, '600 N\n(EN 1022)', color=INK, va='center'); ax.annotate('', (x_side+82, y+3), (x_side+6, y+3), arrowprops=dict(arrowstyle='-|>', color=CRIT, lw=1.6)); ax.text(x_side+88, y+3, '20 N', va='center')
    ax.plot([x_side, x_side], [0, y], color=CRIT, lw=1); ax.fill_between([xR, x_side], 62, 78, color=CRIT, lw=0); ax.text(x_side+8, 70, f'{ov:.0f} mm outside: the chair tips', va='center')
    ax.plot(c[0], c[1], 'o', ms=10, mfc='white', mec=INK, mew=2); ax.annotate(f"centre of gravity\nof the empty\nchair ({r['mass_kg']:.1f} kg)", (c[0], c[1]), (-100, 262), ha='center', color=INK2, arrowprops=dict(arrowstyle='-', color=AXIS)); xs = en['_geom']['seat_centre_x']; ax.annotate('', (xs, y+3), (xs, y+100), arrowprops=dict(arrowstyle='-|>', color=GOOD, lw=2.2)); ax.text(xs-8, y+98, 'person sitting\nin the middle', ha='right', va='center')
    ax.annotate('', (xs, 170), (xR, 170), arrowprops=dict(arrowstyle='<->', color=GOOD, lw=1.3)); ax.text(xs-8, 170, f'{xR-xs:.0f} mm inside\nthe foot line', ha='right', va='center'); ax.plot([xs, xs], [0, y], color=GOOD, lw=1)
    ax.set_xlim(-330, 400); ax.set_ylim(-25, 870); ax.set_xticks([]); ax.set_yticks([]); [k.set_visible(False) for k in ax.spines.values()]; ax.set_title('Front view: why the lean side is the weak side'); save(fig, D+'/fig_stab_front.png')
if __name__ == '__main__': plan(); polar(); front()
