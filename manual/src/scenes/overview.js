/* The opening film: the whole build in one flowing move, no labels. It loops, so the last beat takes the chair apart again and ends exactly on the first picture.
   The slow turn is a turn of everything about the middle axis, one swing there and back per round. */
import { LEFT, RIGHT, DOM, ALL, lerp } from '../film.js';
const D = [2.6, 2.6, 2.6, 2.5, 2.5, 4.2], TOTAL = D.reduce((a, b) => a + b), START = [-30, 18, 2600, [0, 426, 0]];
const SIDE = 165, DEEP = 95, MEET = 100;                                                        // how far the parts float apart: sideways, front to back; where the left half waits
const FLOAT = { P01: [0, 0, -DEEP], P03: [0, 0, DEEP], P02: [0, 0, -DEEP], P04: [0, 0, DEEP], P05: [0, -46, 128], P06: [0, -24, -96], P07: [0, 74, -40], P12: [0, 58, 0] };

export default {
  pace: 1,      // the times below are used as they are
  still: D.slice(0, 5).reduce((a, b) => a + b) - .05,
  beats: [
    { d: D[0], cap: 'Two side frames', cam: START },
    { d: D[1], cap: 'Three rails and a seat', cam: [-30, 17, 2540, [0, 424, 0]] },
    { d: D[2], cap: 'Close it', cam: [-30, 15, 2740, [0, 520, 0]] },
    { d: D[3], cap: 'It leans by itself', cam: [-30, 13, 2480, [6, 424, 0]] },
    { d: D[4], cap: 'Paint it', cam: [-30, 12, 2360, [6, 404, 0]] },
    { d: D[5], cap: 'The finished chair', cam: START },
  ],
  draw(k, b, t) {
    const round = Math.PI * 2 * t / TOTAL, swing = 16 * Math.cos(round), all = P => k.turned(P, [0, 1, 0], swing), away = (a, z) => b(5, a, z);
    /* where the whole chair is: upright over the jig, straight up out of it, tipped onto its feet, and back */
    const up = b(2, .6, 1), tip = b(3, 0, .74), out = away(.38, .97), high = 150 * up * (1 - b(3, .08, .78)) + 34 * Math.sin(Math.PI * out);
    k.pose(all(k.moved(k.mixP('jig', 'lean', tip * (1 - out)), [0, high, 0])));
    /* the parts in order: frames front to back, then rails and seat to the left frame, then both halves together */
    k.show(ALL); const zl = 1 - b(0, .26, .82) + away(.55, 1), zr = 1 - b(0, .38, .96) + away(.55, 1), mid = 1 - b(1, 0, .52) + away(.58, 1), peg = 1 - b(1, .04, .42) + away(.52, .98), shut = b(2, 0, .6), part = away(.36, .94);
    const left = lerp(lerp(-SIDE, -MEET, b(1, .34, .96)), 0, shut) - SIDE * part, right = SIDE * (1 - shut) + SIDE * part, join = lerp(lerp(0, -MEET, b(1, .34, .96)), 0, shut);
    k.off(LEFT, [left, 0, 0]); k.off(RIGHT, [right, 0, 0]); k.off(['P05', 'P06', 'P07', 'P12', ...DOM], [join, 0, 0]);
    for (const [id, v] of Object.entries(FLOAT)) { const p = id === 'P01' || id === 'P03' ? zl : id === 'P02' || id === 'P04' ? zr : mid; k.off(id === 'P12' ? ['P12', ...DOM] : id, v.map(x => x * p)); }
    DOM.forEach((d, i) => k.off(d, [(i < 3 ? -58 : 58) * peg, 0, 0]));
    /* they breathe a little while they float */
    const breath = (ids, a, p) => k.off(ids, [0, 6 * a * Math.sin(3 * round + p), 0]); breath(['P01', 'P03', 'P08', 'P10'], Math.min(1, zl), 0); breath(['P02', 'P04', 'P09', 'P11'], Math.min(1, zr), 1.9); breath('P05', mid, 3); breath('P06', mid, 4.1); breath('P07', mid, 5); breath(['P12', ...DOM], mid, 2.5);
    k.framed('closing', b(1, .4, .54) * (1 - b(2, .62, .86)), [0, 0, -330 * (1 - b(1, .42, .96))], all('jig')).traverse(o => { o.renderOrder = 2; });      // slides in from behind between the two frames; drawn after the floor, so that its shadow stays while it fades
    /* paint from the feet up; at the end the wood comes back everywhere at once */
    const fade = away(.44, .94); if (fade > 0) k.paint(lerp(1e5, -1e5, fade), [0, 1, 0], 1e5); else k.paint(lerp(-140, 1010, b(4, .02, .86)), [.3, .954, 0], 55);
  },
};
