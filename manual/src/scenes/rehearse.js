/* Step 7: rehearse the closing step without glue, first slowly, then again with a timer. */
import { tap, blows, carried, clamps, cauls, painted, LEFT, RIGHT, RAILS, SEAT, E, seg, lerp } from './closing_shared.js';
/* where the taps go: over J02, J04 and J06, on the outer face of the right frame, always over a piece of scrap wood */
const TAPS = [[430, 185], [430, -185], [785, -185]], L = E.linear, RED = 0xd22a1e;
export default {
  beats: [
    { d: 2.5, li: 0, cap: 'No glue yet. Lay the left frame on two blocks, inner face up', cam: [-32, 28, 1740, [-10, 120, 0]] },
    { d: 3.6, li: 0, cap: 'Front, rear and top rail go straight down into it', cam: [-32, 22, 1950, [20, 285, 0]] },
    { d: 2.6, li: 0, cap: 'Then the seat between them, with its loose tenons' },
    { d: 2.6, li: 1, cap: 'Lower the right frame onto everything at once', cam: [-32, 20, 2080, [10, 335, 0]] },
    { d: 3.3, li: 1, cap: 'Tap it down over a piece of scrap wood', cam: [-28, 25, 2100, [115, 395, 0]] },
    { d: 2.6, li: 2, cap: 'Lift the chair and turn it upright', cam: [-28, 13, 3000, [0, 610, 0]] },
    { d: 2.6, li: 2, cap: 'Lower it into the closing jig. The right feet stand on the higher step', cam: [-26, 12, 1900, [0, 335, 40]] },
    { d: 3.9, li: 3, cap: 'Set all four clamps and write down where each one goes', cam: [-30, 17, 2280, [40, 495, 0]] },
    { d: 2.5, li: 3, cap: 'Then take it all apart again', cam: [-30, 17, 2600, [60, 460, 0]] },
    { d: 2.8, li: 3, cap: 'Do it again, this time with a timer', cam: [-30, 17, 2560, [110, 410, 0]] },
    { d: 3.0, li: 3, cap: 'Under 8 minutes from the first joint to the last clamp: ready for glue', cam: [-30, 15, 2720, [190, 525, 0]] },
  ],
  draw(k, b) {
    k.wax(); const H = k.H, again = b(9) > 0, r = (a, z, e) => b(8, a, z, e), s = (a, z, e) => b(9, a, z, e), u = (a, z, e) => b(10, a, z, e);
    /* progress of each action: the slow run, and the timed run in the last two beats */
    const P = again ? { rail: i => s(.06 + i * .09, .3 + i * .09), seat: s(.36, .58), right: s(.52, .76), tap: s(.72, .99, L), n: 2, carry: u(.06, .48, L), caul: u(.44, .55), clamp: i => u(.5 + i * .09, .7 + i * .09, L) }
      : { rail: i => b(1, .06 + i * .25, .4 + i * .25), seat: b(2, .06, .85), right: b(3, .05, .85), tap: b(4, .16, .92, L), n: 3, carry: .72 * b(5, 0, 1, L) + .28 * b(6, 0, .52), caul: b(7, 0, .18), clamp: i => b(7, .1 + i * .17 + (i > 2) * .06, .36 + i * .17 + (i > 1) * .06, L) * (1 - r(0, .24)) };
    /* taking it apart: right frame, seat and rails are pulled off to the right, one after the other, then the left frame goes back onto the blocks */
    const pull = i => again ? 0 : r(.18 + i * .09, .48 + i * .09), away = i => 1 - (again ? 0 : r(.36 + i * .09, .48 + i * .09, L)), carry = again ? P.carry : P.carry * (1 - r(.6, 1));
    k.pose(carried(k, carry));
    /* the left frame comes down onto the blocks */
    k.show(LEFT, b(0, 0, .3)); k.off(LEFT, [70 * (1 - b(0, .1, .75)), 0, 0]); k.prop('blocks', 1 - seg(carry, .16, .34));
    RAILS.forEach((id, i) => { const p = P.rail(i); k.show(id, seg(p, 0, .25) * away(2)); k.off(id, [170 * (1 - p) + 170 * pull(2), 0, 0]); });
    k.show(SEAT, seg(P.seat, 0, .2) * away(1)); k.off(SEAT, [230 * (1 - P.seat) + 230 * pull(1), 0, 0]); painted(k);
    const T = blows(P.tap, P.n), gap = 9 * (1 - T.done); k.show(RIGHT, seg(P.right, 0, .25) * away(0)); k.off(RIGHT, [gap + 170 * (1 - P.right) + 230 * pull(0), 0, 0]);
    /* numbers of the parts */
    RAILS.forEach((id, i) => k.label(id, id, k.at(id, [215, i > 1 ? 850 : 482, i ? -185 : 185]), again ? 0 : b(1, .16 + i * .25, .3 + i * .25) * (1 - b(2, 0, .2)))); k.label('P12', 'seat P12', k.at('P12', [215, 450, 0]), again ? 0 : b(2, .35, .5) * (1 - b(3, 0, .2)));
    /* taps over scrap wood */
    const m = again ? s(.68, .74) * (1 - u(0, .07)) : b(4, .02, .14) * (1 - b(4, .92, 1));
    if (m > 0) { const i = T.i, h = seg(T.move, 0, .3), at = TAPS[Math.max(0, i - 1)].map((v, n) => lerp(v, TAPS[i][n], i ? h : 1)); tap(k, k.w([385 + gap, ...at]), 40 * Math.sin(Math.PI * h) * (i > 0), T.up, m, i > 1 ? lerp(-58, -104, h) : -58); }
    k.label('scrap', 'scrap wood', k.w([400, 318, 185]), again ? 0 : b(4, .1, .2) * (1 - b(4, .34, .42)));
    /* closing jig, its step, and the clamps */
    k.framed('closing', seg(carry, .4, .56), [0, 0, 0], 'jig'); cauls(k, P.caul * (1 - (again ? 0 : r(.1, .26)))); clamps(k, P.clamp);
    if (!again) { const st = b(6, .5, .72) * (1 - b(7, 0, .12)), at = (e, f) => k.w([e, f, 201], 'jig'); k.line('t1', at(16, 0), at(lerp(16, 135, st), 0), { w: 1.3, color: RED, alpha: st }); k.line('t2', at(354, H), at(lerp(354, 75, st), H), { w: 1.3, color: RED, alpha: st }); k.dim('step', at(105, 0), at(105, H), '', st, [1, 0, 0]); k.label('stepL', `${H.toFixed(2)} mm`, at(240, H / 2), st, 'dim'); }
    [['1 front', 185, 398, 245], ['2 rear', 565, 478, -236], ['3 middle, light', -70, 325, 0], ['4 top rail', 520, 850, -245]].forEach(([t, ...q], i) => k.label('n' + i, t, k.w(q, 'jig'), b(7, .28 + i * .17 + (i > 1) * .06, .38 + i * .17 + (i > 1) * .06) * (1 - r(0, .1))));
    /* the clock runs from the first joint to the last clamp */
    if (again) { const v = (s(.12, 1, L) * 2.46 + u(0, .97, L) * 2.91) / 5.37, sec = Math.round(v * 450); k.readout(`${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')} of 8:00`); }
  },
};
