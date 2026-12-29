/* Step 5: glue the right side frame. Mirror image of step 4: the front leg P04 lies at the side fence, no dummy tenons. At the end both frames stand side by side. */
import { LEFT, RIGHT, E, seg, lerp } from '../film.js';
import { cloth, glue, brushing, done } from './closing_shared.js';
const JOINTS = ['J09', 'J10', 'J13', 'J14'], RED = 0xd22a1e, L = E.linear;
export default {
  beats: [
    { d: 3.6, li: 0, cap: 'Same board, outer face down. This time the front leg lies at the side fence', cam: [-30, 36, 1820, [-60, 30, 10]] },
    { d: 4.0, li: 1, cap: 'Glue all four joints as before. This frame needs no dummy tenons', cam: [-34, 40, 590, [-48, 40, -322]] },
    { d: 2.8, li: 2, cap: 'Stretcher and seat rail go into the front leg', cam: [-26, 40, 1800, [-50, 20, 0]] },
    { d: 2.7, li: 2, cap: 'Then the rear post onto both. Keep the tenons going in evenly' },
    { d: 2.5, li: 3, cap: 'Push both feet against the foot fence', cam: [-46, 38, 1760, [-70, 20, 0]] },
    { d: 3.2, li: 3, cap: 'One clamp at each rail', cam: [-24, 36, 1760, [-20, 30, 0]] },
    { d: 2.7, li: 3, cap: 'Wipe off the small beads of glue', cam: [34, 43, 520, [25, 40, 125]] },
    { d: 2.5, li: 3, cap: 'Measure both diagonals of the opening', cam: [0, 74, 1020, [-40, 30, 0]] },
    { d: 2.7, li: 4, cap: 'Let both frames rest for 24 hours before you load them', cam: [-22, 40, 2500, [10, 10, -250]] },
    { d: 4.8, li: 4, cap: 'Side by side, feet level: the right mortises sit 65 mm lower', cam: [0, 5, 2060, [0, 425, 0]] },
  ],
  draw(k, b) {
    const H = k.H, stand = b(9, .04, .5), X = k.poses.jig.p.constructor, Q = k.poses.jig.q.constructor;
    k.pose('boardR'); k.show(RIGHT); k.board(1 - b(9, 0, .14));
    const open = 105 * (1 - b(2, .1, .85)), post = 105 * (1 - b(3, .16, .88)), up = 34 * (1 - b(4, .15, .7));                    // how far the joints still stand open; distance from the foot fence
    k.off(['P09', 'P11'], [0, 0, -open]); k.off('P02', [18 * (1 - b(3, 0, .16)), 0, -(open + post)]); k.off(RIGHT, [0, up, 0]);          // the rear post first lies on the table behind the board, 18 mm lower
    /* the four parts are laid down one after the other, the front leg first */
    ['P04', 'P11', 'P09', 'P02'].forEach((id, i) => { const p = b(0, .04 + i * .16, .4 + i * .16); k.show(id, seg(p, 0, .3)); k.off(id, [-150 * (1 - p), 0, 0]); });
    k.label('fence', 'side fence', [-60, 0, 300], b(0, .1, .22) * (1 - b(0, .6, .68)));
    const t = b(0, .7, .85) * (1 - b(1, 0, .12)) + b(2, .1, .3) * (1 - b(4, 0, .3)); for (const [id, at] of [['P04', [355, 160, 185]], ['P02', [355, 690, -185]], ['P09', [355, 495, 0]], ['P11', [355, 345, 0]]]) k.label(id, id, k.at(id, at), t);
    /* glue: mortises and tenons of the two joints at the rear post, one after the other. The two at the front leg have theirs when the camera is back */
    if (b(1) > 0) {
      const s = b(1, .1, .93, L), dry = 1 - b(5, .8, 1), m = i => done(s, i, 4) * dry; glue(k, 'J13', m(0), m(1)); glue(k, 'J09', m(3), m(2)); k.glue(['J10', 'J14'], b(1, .55, .8) * dry);
      const mort = f => ({ at: k.at('P02', [368, f, -168]), run: [9, 0, 0], tilt: [.95, 0, -.25], n: 2 }), ten = (id, f) => ({ at: k.at(id, [360, f, -182]), run: [9, 0, 0], tilt: [-.35, .3, .3], n: 2 });
      if (b(1) < 1) brushing(k, [mort(280 + H), ten('P11', 280 + H), ten('P09', 430 + H), mort(430 + H)], s, b(1, .02, .1) * (1 - b(1, .93, 1)));
    }
    /* arrows show the direction of each push */
    const arrow = (key, f, z0, z1, i) => k.arrow(key, k.w([345, f + H, z0], 'boardR'), k.w([345, f + H, z1], 'boardR'), b(i, 0, .15) * (1 - b(i, .6, .85)));
    arrow('a1', 280, -330 - open - post, -262 - open - post, 3); arrow('a2', 430, -330 - open - post, -262 - open - post, 3);
    for (const [key, f, z] of [['f1', 840, -185], ['f2', 485, 185]]) k.arrow(key, k.w([370, f + H + 70, z], 'boardR'), k.w([370, f + H, z], 'boardR'), b(4, 0, .15) * (1 - b(4, .7, .9)));
    k.label('foot', 'foot fence', [-420, 40, 30], b(4, .3, .45) * (1 - b(5, 0, .15)));
    /* clamps, beads, cloth */
    const off = b(8, 0, .4), clamp = f => ({ a: [370, f + H, -200], b: [370, f + H, 200], side: [-1, 0, 0], reach: 60 }); k.clamp('right-c1', clamp(280), b(5, 0, .6) - off); k.clamp('right-c2', clamp(430), b(5, .25, .9) - off);
    const w = b(6, .34, .92, L), wet = b(5, .55, 1); k.beads('J10', wet * (1 - seg(w, .12, .6))); k.beads(['J09', 'J13', 'J14'], wet * (1 - b(6, .6, .95)));
    if (w > 0 && w < 1) { const a = b(6, .34, .44) * (1 - b(6, .84, .93)), c = cloth(k, k.w([360 - 3 * Math.sin(w * 20), 446 + H + 60 * (1 - a), 159 + 9 * Math.cos(w * 20)], 'boardR'), a); c.scale.setScalar(.8); c.quaternion.setFromAxisAngle(new X(1, 1, 1).normalize(), -Math.PI * 2 / 3); }      // the joint line at the open end of the frame, where no clamp is in the way
    /* diagonals of the opening between stretcher and seat rail */
    const m = (key, z0, z1, a) => { const A = k.w([353, 295 + H, z0], 'boardR'), B = k.w([353, 415 + H, z1], 'boardR'); k.line(key, A, A.clone().lerp(B, Math.max(.001, a)), { w: 1.6, color: RED, alpha: Math.min(1, a * 5) * (1 - b(8, 0, .15)) }); };
    m('d1', -170, 170, b(7, .4, .62)); m('d2', 170, -170, b(7, .52, .74)); k.label('diag', 'equal within 0.4 mm', k.w([353, 355 + H, 0], 'boardR'), b(7, .72, .84) * (1 - b(8, 0, .15)), 'dim');
    /* a day of rest, the left frame from step 4 lies behind the board */
    if (b(8) > 0 && b(9) <= 0) { const h = b(8, .3, .85); k.night(Math.sin(Math.PI * h) * .8); k.readout(`${Math.round(h * 24)} h`); }
    const face = s => new Q().setFromAxisAngle(new X(0, 1, 0), s * Math.PI / 2), rest = k.moved('boardL', [0, -18, -560]);
    if (b(8) > 0) { k.show(LEFT, b(8, .04, .3)); k.set(LEFT, rest); }
    const n1 = b(8, .4, .55) * (1 - b(9, 0, .1)), n2 = b(9, .52, .66); k.label('L', 'left frame', n2 ? [-285, 530, 0] : k.w([15, 190, 0], rest), n1 + n2); k.label('R', 'right frame', n2 ? [285, 530, 0] : k.w([355, 190, 0], 'boardR'), n1 + n2);
    /* both frames upright, inner faces to the viewer, rear posts in the middle */
    if (b(9) > 0) {
      k.set(RIGHT, k.mixP('boardR', { p: new X(285, -H, 355), q: face(1) }, stand, 165)); k.set(LEFT, k.mixP(rest, { p: new X(-285, 0, -15), q: face(-1) }, stand, 165));
      const a = b(9, .52, .66), g = b(9, .66, .82), y0 = 430, y1 = 430 - H, z = 5;
      k.line('floor', [-lerp(0, 510, b(9, .44, .58)), 1, 15], [lerp(0, 510, b(9, .44, .58)), 1, 15], { w: 1, alpha: b(9, .44, .52) });
      const ring = (n, x, y, h, w = 13) => [[-w, -h, w, -h], [w, -h, w, h], [w, h, -w, h], [-w, h, -w, -h]].forEach(([p, q, r, s], i) => k.line(n + i, [x + p, y + q, z], [x + r, y + s, z], { w: 1.8, color: RED, alpha: a }));      // frames round the mortises for the front and rear rail
      ring('r1', -100, y0, 17); ring('r3', -470, y0 - 2, 14); ring('r2', 100, y1, 17); ring('r4', 470, y1, 17);
      k.line('h1', [-87, y0, z], [lerp(-87, 14, g), y0, z], { w: 1.2, color: RED, alpha: g }); k.line('h2', [87, y1, z], [lerp(87, -14, g), y1, z], { w: 1.2, color: RED, alpha: g });
      k.dim('H', [0, y1, z], [0, y0, z], '', g, [1, 0, 0]); k.label('Ht', '65 mm', [0, y1 - 42, z], g, 'dim');
      
    }
  },
};
