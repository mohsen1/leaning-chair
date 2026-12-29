/* Step 4: glue the left side frame. The frame lies on the jig board, outer face down. This file is the model for the other scenes. */
import { LEFT, seg, lerp } from '../film.js';
const JOINTS = ['J07', 'J08', 'J11', 'J12'];
export default {
  beats: [
    { d: 3.4, li: 0, cap: 'Poly-taped or HDPE dummy plugs fill the open mortises (never wax!)', cam: [-30, 34, 1560, [-40, 40, 20]] },
    { d: 4.6, li: 1, cap: 'Coat both loose tenons, rounded edges and mortise walls with structural epoxy', cam: [-38, 38, 560, [-105, 50, 120]] },
    { d: 3.2, li: 2, cap: 'Stretcher and seat rail go into the rear post', cam: [-26, 40, 1800, [-50, 20, 0]] },
    { d: 3.0, li: 2, cap: 'Then the front leg onto both. Keep the tenons going in evenly' },
    { d: 3.0, li: 3, cap: 'Push both feet against the foot fence', cam: [-50, 38, 1720, [-90, 20, 0]] },
    { d: 4.4, li: 4, cap: 'One clamp at each rail. A firm hand turn is enough', cam: [-24, 34, 1760, [-30, 40, 0]] },
    { d: 3.4, li: 5, cap: 'Measure at once, while the clamps can still be moved', cam: [-12, 62, 1560, [-60, 30, 0]] },
    { d: 4.4, li: 6, cap: 'Wipe squeeze-out with alcohol. Pull the plugs at gel stage (2 to 3 hours)', cam: [-40, 36, 1100, [30, 60, 0]] },
  ],
  draw(k, b) {
    k.pose('boardL'); k.show(LEFT); k.board();
    const open = 105 * (1 - b(2, .1, .9)), leg = 105 * (1 - b(3, .1, .85)), up = 34 * (1 - b(4, .15, .65));                     // how far the joints still stand open; distance from the foot fence
    k.off(['P08', 'P10'], [0, 0, open]); k.off('P03', [0, 0, open + leg]); k.off(LEFT, [0, up, 0]);
    /* dummies: pushed in at the start, pulled out at the end */
    const in1 = b(0, .12, .6), in2 = b(0, .3, .78), out = b(7, .5, .95), fade = 1 - b(7, .85, 1);
    k.framed('dummy_J03', b(0, .05, .3) * fade, [95 * (1 - in1) + 95 * out, up, 0]); k.framed('dummy_J01', b(0, .22, .45) * fade, [95 * (1 - in2) + 95 * out, up, open + leg]);
    k.label('dum', 'dummy plug, poly-taped (no wax)', k.at('P01', [62, 430, -185]), b(0, .6, .8) * (1 - b(1, 0, .15)));
    /* glue: first the joint the camera looks at, then the others */
    const s = b(1, .12, .8), dry = 1 - b(5, .75, 1); k.glue('J11', b(1, .15, .6) * dry); k.glue(['J07', 'J08', 'J12'], b(1, .45, .85) * dry);
    if (b(1) > 0 && b(1) < 1) { const q = k.prop('brush', b(1, 0, .12) * (1 - b(1, .86, 1))), n = s * 7, u = n % 1, w = Math.floor(n) % 2 ? 1 - u : u; q.position.copy(k.at('P10', [9.5 - 1.5 * Math.sin(s * 9), lerp(268, 292, s), lerp(-172, -192, w)])); q.rotation.set(-.62, .3, .35); }
    /* arrows show the direction of each push */
    const arrow = (key, f, z0, z1, i) => k.arrow(key, k.w([25, f, z0], 'boardL'), k.w([25, f, z1], 'boardL'), b(i, 0, .15) * (1 - b(i, .6, .85)));
    arrow('a1', 280, 330 + open, 262 + open, 3); arrow('a2', 430, 330 + open, 262 + open, 3);
    for (const [key, f, z] of [['f1', 840, -185], ['f2', 485, 185]]) k.arrow(key, k.w([0, f + 70, z], 'boardL'), k.w([0, f, z], 'boardL'), b(4, 0, .15) * (1 - b(4, .7, .9)));
    /* clamps, and the beads that show that there is enough glue */
    const clamp = (f, reach) => ({ a: [0, f, -200], b: [0, f, 200], side: [1, 0, 0], reach }); k.clamp('c1', clamp(280, 60), b(5, 0, .6)); k.clamp('c2', clamp(430, 95), b(5, .25, .9));
    k.beads(JOINTS, b(5, .55, 1) * (1 - b(7, .08, .42)));
    /* width and diagonals of the opening */
    const m = b(6, .2, .4) * (1 - b(7, 0, .12)), L = (key, z0, z1, p) => { if (p > 0) k.line(key, k.w([17, 296, z0], 'boardL'), k.w([17, lerp(296, 414, p), lerp(z0, z1, p)], 'boardL'), { color: 0xd22a1e, w: 1.7, alpha: 1 - b(7, 0, .12) }); };
    k.dim('left-w', k.w([17, 60, -200], 'boardL'), k.w([17, 60, 200], 'boardL'), '400 mm', m, [1, 0, 0]); L('left-d1', -169, 169, b(6, .35, .6)); L('left-d2', 169, -169, b(6, .5, .75)); k.label('left-eq', 'equal within 0.4 mm', k.w([17, 356, 0], 'boardL'), b(6, .72, .86) * (1 - b(7, 0, .12)), 'good');
    k.label('reach', 'reach at least 90 mm', k.w([120, 430, 40], 'boardL'), b(5, .8, 1) * (1 - b(6, 0, .15)));
    const t = b(2, 0, .1) * (1 - b(4, 0, .3)); for (const [id, at] of [['P01', [15, 620, -185]], ['P03', [15, 90, 185]], ['P08', [15, 430, 0]], ['P10', [15, 280, 0]]]) k.label(id, id, k.at(id, at), t);
  },
};
