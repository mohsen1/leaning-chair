/* Step 8: close the chair for good. The same moves as in rehearse.js, but close to the glue. From the jig on the chair is seen from behind, because the opening in the back is measured there. */
import { tap, blows, stood, behind, turnover, clamps, cauls, cloth, glue, brushing, done, seatGlue, painted, LEFT, RIGHT, RAILS, SEAT, E, seg, lerp } from './closing_shared.js';
const L = E.linear, RED = 0xd22a1e, TAPS = [[430, 185], [430, -185], [785, -185]], LJ = ['J01', 'J03', 'J05'], RJ = ['J02', 'J04', 'J06'], OPEN = 16;      // OPEN: how far the feet still stand above the steps before they are tapped down
export default {
  beats: [
    { d: 2.5, li: 0, cap: 'Left ends first: coat the rail mortises with slow-set structural epoxy', cam: [-20, 46, 1060, [205, 115, 20]] },
    { d: 2.8, li: 0, cap: 'Epoxy the middle slot and 70 mm on the bare seat end (zero glue on outer slots)', cam: [-66, 38, 760, [70, 225, 0]] },
    { d: 2.5, li: 0, cap: 'Put in the three rails, their tenons glued too, and the seat', cam: [-34, 24, 1800, [50, 325, 0]] },
    { d: 2.5, li: 1, cap: 'Then the right ends: mortises and middle slot of the right frame', cam: [-16, 55, 1050, [25, 25, -705]] },
    { d: 2.5, li: 1, cap: 'The rail ends, and 70 mm of the seat’s other side edge', cam: [-26, 32, 1180, [185, 430, 0]] },
    { d: 3.8, li: 1, cap: 'Turn the right frame over, lower it and tap it closed', cam: [-30, 18, 2150, [40, 385, -20]] },
    { d: 2.5, li: 2, cap: 'Stand the chair in the closing jig, seen from behind here', cam: [-26, 13, 2850, [0, 570, 0]] },
    { d: 2.5, li: 2, cap: 'Tap the feet down until all four sit on the steps', cam: [-24, 13, 1800, [0, 370, 20]] },
    { d: 2.5, li: 3, cap: 'Cards into both seat gaps, then four 600 mm clamps (middle clamp OVER the seat)', cam: [-34, 20, 2150, [-40, 545, 0]] },
    { d: 2.5, li: 4, cap: 'Both gaps must match your table. Then take the cards out again', cam: [-14, 32, 1120, [-15, 560, 0]] },
    { d: 2.9, li: 5, cap: 'Measure both diagonals of the back at once, then wipe off the glue', cam: [-8, 13, 1480, [0, 690, 185]] },
    { d: 2.5, li: 5, cap: 'Leave the chair in the jig overnight', cam: [24, 14, 2450, [0, 480, 0]] },
  ],
  draw(k, b) {
    const jig = b(6) > 0, H = k.H, B = behind(k); k.wax();
    const set = blows(b(7, .08, .72, L), 2), up6 = b(6, .02, .98, L); k.pose(!jig ? 'blocks' : b(7) > 0 ? k.moved(B, [0, OPEN * (1 - set.done), 0]) : stood(k, up6, OPEN));
    k.show(LEFT); k.prop('blocks', 1 - seg(up6, .1, .28));
    /* rails and seat: the seat is held flat at first so that its side edge can be brushed */
    RAILS.forEach((id, i) => { const p = b(2, .14 + i * .08, .44 + i * .08); k.show(id, seg(p, 0, .25)); k.off(id, [170 * (1 - p), 0, 0]); });
    const up = b(2, .42, .7), dn = b(2, .64, .97); k.show(SEAT, b(1, .05, .22)); k.off(SEAT, [lerp(190, 205, up) * (1 - dn), 62 * (1 - up), 0]); if (up < 1) k.spin(SEAT, [0, 0, 1], 100 * (1 - up), [15, 430, 0]); painted(k);
    /* right frame: flat on the table behind the blocks while it is glued, then turned over, lowered and tapped closed */
    const T = blows(b(5, .59, .97, L), 3), gap = 9 * (1 - T.done); k.show(RIGHT, b(3, 0, .18));
    if (!jig) k.set(RIGHT, turnover(k, b(5, .12, .6, L), gap));
    /* glue and brush */
    if (!jig) {
      const s0 = b(0, .08, .92, L), s1 = b(1, .2, .42), s2 = b(1, .52, .88, L), s3 = b(3, .3, .94, L), s4 = b(4, .16, .92, L), tilt = [.25, .3, .3], a = (i, p, q) => b(i, p, p + .08) * (1 - b(i, q, q + .08));
      LJ.forEach((j, i) => glue(k, j, done(s0, i, 3), b(2) > 0 ? 1 : 0)); seatGlue(k, 'L', s1, s2);
      if (b(3) > 0) { RJ.forEach((j, i) => glue(k, j, done(s3, [0, 2, 3][i], 4), done(s4, [0, 2, 3][i], 4))); seatGlue(k, 'R', done(s3, 1, 4), seg(s4 * 4 - 1, .28, 1, L)); }
      if (b(0) < 1) brushing(k, [['P03', 429, 185], ['P01', 429, -185], ['P01', 783, -185]].map(([id, f, z]) => ({ at: k.at(id, [9, f, z]), run: [8, 0, 0], tilt, n: 2 })), s0, a(0, .02, .91));
      if (b(1) > 0 && b(1) < 1) { const S = k.at('P12', [13.5, 438.5, lerp(-33, 33, s2)]), Q = k.at('P08', [8, 430, 0]), m = b(1, .42, .52), v = Q.clone().lerp(S, m), al = b(1, .08, .18) * (1 - b(1, .9, 1)); if (m <= 0) { v.z += 7 * Math.sin(s1 * 14); v.y += 10 * Math.abs(Math.cos(s1 * 9)); } else { v.x -= 60 * Math.sin(Math.PI * m); v.y += 3 * Math.sin(s2 * 24) * (s2 < 1); } v.x -= 40 * (1 - al) * (m > 0); const g = k.prop('brush', al); g.position.copy(v); g.rotation.set(0, lerp(.5, 0, m), lerp(.5, 1.15, m)); }
      if (b(3) > 0 && b(3) < 1) brushing(k, [['P04', 430, 185], ['P09', 430 + H, 0], ['P02', 430, -185], ['P02', 785, -185]].map(([id, f, z]) => ({ at: k.at(id, [360, f, z]), run: id === 'P09' ? [0, 0, 6] : [8, 0, 0], tilt, n: 2 })), s3, a(3, .24, .91));
      if (b(4) > 0 && b(4) < 1) brushing(k, [{ at: k.w([379, 430, 185]), run: [9, 0, 0], tilt, n: 2 }, { at: k.at('P12', [356.5, 421 + H, 0]), run: [0, 0, -30], tilt: [.1, .2, .45], sweep: true }, { at: k.w([379, 430, -185]), run: [9, 0, 0], tilt, n: 2 }, { at: k.w([379, 785, -185]), run: [9, 0, 0], tilt, n: 2 }], s4, a(4, .1, .91));
    }
    /* notes on the glue */
    const n1 = 1 - b(2, 0, .12); k.label('s1', 'middle slot only', k.w([15, 408, 0], 'blocks'), b(1, .34, .46) * n1); k.label('s2', 'waxed tenon, no glue', k.at('P12', [2, 470, -105]), b(1, .62, .74) * n1, 'soft');
    if (n1 > 0 && b(1) > 0) k.dim('s3', k.at('P12', [13, 408, -35]), k.at('P12', [13, 408, 35]), '70 mm', b(1, .84, .95) * n1, k.at('P12', [13, 440, 0]).sub(k.at('P12', [13, 408, 0])).toArray());
    /* taps over scrap wood: three on the right frame, two on the front legs in the jig */
    const m1 = b(5, .58, .64) * (1 - b(5, .95, 1)), m2 = b(7, .02, .12) * (1 - b(7, .72, .82));
    if (!jig && m1 > 0) { const i = T.i, h = seg(T.move, 0, .3), at = TAPS[Math.max(0, i - 1)].map((v, n) => lerp(v, TAPS[i][n], i ? h : 1)); tap(k, k.w([385 + gap, ...at]), 40 * Math.sin(Math.PI * h) * (i > 0), T.up, m1, i > 1 ? lerp(-58, -104, h) : -58); }
    if (m2 > 0) { const h = set.i ? seg(set.move, 0, .3) : 0; tap(k, k.w([370 * h, 445 + H * h, 185]), 30 * Math.sin(Math.PI * h), set.up * .7, m2, 20); }
    /* beads when the shoulders close */
    k.beads([...LJ, ...RJ], (b(5, .85, 1) * .5 + b(8, .3, .9) * .5) * (1 - b(10, .72, .94)));
    if (!jig) return;
    /* the jig with its step */
    const at = (e, f, z) => k.w([e, f, z], B); k.framed('closing', seg(up6, .4, .56), [0, 0, 0], B); const st = b(7, .74, .88) * (1 - b(8, 0, .14));
    k.line('t1', at(16, 0, -201), at(lerp(16, 135, st), 0, -201), { w: 1.3, color: RED, alpha: st }); k.line('t2', at(354, H, -201), at(lerp(354, 75, st), H, -201), { w: 1.3, color: RED, alpha: st }); k.dim('step', at(105, 0, -202), at(105, H, -202), '', st, [1, 0, 0]); k.label('stepL', `${H.toFixed(2)} mm`, at(240, H / 2, -202), st, 'dim');
    /* clamps */
    cauls(k, b(8, 0, .18)); clamps(k, i => b(8, [.08, .22, .34, .6][i], [.4, .54, .8, .94][i], L)); k.label('nofeet', 'no clamp at the feet', at(185, 130, -200), b(8, .7, .84) * (1 - b(9, 0, .12)), 'soft');
    /* cards in both gaps */
    const out = 1 - b(9, .82, .9), card = (key, z, i) => { const p = b(8, .02 + i * .07, .2 + i * .07) * (1 - b(9, .8 + i * .04, .96 + i * .04)), a = b(8, i * .07, .1 + i * .07) * (1 - b(9, .92, 1)); if (a <= 0) return; const g = k.make(key, T3 => { const g = new T3.Group(); g.add(new T3.Mesh(new T3.BoxGeometry(86, 90, 1.1), new T3.MeshStandardMaterial({ color: 0xa9cbe0, roughness: .9 }))); return g; }, a); g.position.copy(at(110, lerp(538, 463, p), z)); };
    card('closing-cardF', 169.25, 0); card('closing-cardR', -169.25, 1); k.label('gapF', 'front gap', at(110, 530, 169), b(9, .4, .5) * out, 'soft'); k.label('gapR', 'rear gap', at(110, 530, -169), b(9, .54, .64) * out, 'soft'); k.label('cards', 'moisture table ± 0.4 mm', at(215, 478, 0), b(9, .58, .7) * out, 'dim');
    /* back opening: diagonals, right post higher */
    const d = 1 - b(10, .62, .7), z = -202, dg = (key, P, Q, p) => k.line(key, P, P.clone().lerp(Q, Math.max(.001, p)), { w: 1.6, color: RED, alpha: Math.min(1, p * 5) * d });
    dg('d1', at(16, 446, z), at(354, 769, z), b(10, .2, .36)); dg('d2', at(354, 446, z), at(16, 769, z), b(10, .24, .42)); k.label('diag', 'equal within 0.5 mm', at(185, 607, z), b(10, .38, .46) * d, 'dim');
    const po = b(10, .34, .46), pl = b(10, .34, .38) * d; k.line('p1', at(16, 800, z), at(lerp(16, 336, po), 800, z), { w: 1.2, alpha: pl }); k.line('p2', at(354, 800 + H, z), at(lerp(354, 300, po), 800 + H, z), { w: 1.2, alpha: pl }); k.dim('post', at(318, 800, z), at(318, 800 + H, z), '', b(10, .42, .5) * d, [1, 0, 0]); k.label('postL', `right post ${H.toFixed(1)} mm higher`, at(185, 738, z), b(10, .42, .5) * d, 'dim');
    /* the cloth goes along the top rail, over the joint lines at both ends */
    const w = b(10, .66, .97, L); if (w > 0 && w < 1) { const a = b(10, .66, .72) * (1 - b(10, .92, .98)); cloth(k, at(lerp(27, 315, seg(w, .15, .8)), 800 + 40 * (1 - a), -185 + 4 * Math.sin(w * 26)), a); }
    k.night(b(11, .35, .95));
  },
};
