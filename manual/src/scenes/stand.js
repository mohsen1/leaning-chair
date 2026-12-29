/* Step 9: out of the closing jig, onto a flat stone top. The chair tips to its lean by itself; check the lean and the fourth foot. */
import { ALL, seg, lerp } from '../film.js';
const JIG = -700, FEET = [['P01', 0, -185], ['P03', 0, 185], ['P02', 65.24, -185], ['P04', 65.24, 185]];                              // the jig stands to the left of the stone top; foot ends: part, height along the legs, depth
export default {
  beats: [
    { d: 3.4, li: 0, cap: 'The next day, take off the four clamps and the long pads', cam: [-30, 16, 2380, [JIG + 10, 446, 0]] },
    { d: 3.4, li: 0, cap: 'Lift the chair straight up out of the jig', cam: [-28, 13, 2850, [JIG + 40, 575, 0]] },
    { d: 3.8, li: 0, cap: 'Put it on a flat stone or glass top', cam: [-22, 14, 3060, [-235, 530, 0]] },
    { d: 3.6, li: 1, cap: 'It leans by itself now. That is correct', cam: [-14, 10, 2220, [0, 408, 0]] },
    { d: 4.0, li: 1, cap: 'Each foot stands on its lower right edge. Do not cut the feet level', cam: [10, 5, 270, [126, 27, 190]] },
    { d: 3.6, li: 2, cap: 'Hold the 10° gauge against front leg P04', cam: [8, 9, 1040, [205, 165, 170]] },
    { d: 3.0, li: 3, cap: 'Press on three feet', cam: [26, 24, 1420, [-40, 130, 0]] },
    { d: 4.0, li: 3, cap: 'Check the fourth foot with a feeler gauge', cam: [30, 12, 420, [186, 30, 185]] },
  ],
  draw(k, b) {
    /* ---- the way of the chair: jig, up, across, down, tip about the lower right edge of the left feet ---- */
    const jig = k.moved('jig', [JIG, 0, 0]), land = k.moved('stand', [-251.83 + 185, 0, 0]), rise = 262 * b(1, .16, .92), go = b(2, .08, .62), sink = b(2, .56, .96), tip = seg(b(3, .14, .6), 0, 1, x => x * x * (3 - 2 * x));
    const start = jig.p, x = lerp(start.x, land.p.x, go), y = lerp(start.y + rise, 0, sink), pose = tip > 0 ? k.turned(land, [0, 0, 1], -10 * tip, [-236.83, 0, 0]) : { p: start.clone().set(x, y, 0), q: start && jig.q };
    k.pose(tip >= 1 ? 'lean' : pose); k.show(ALL); k.hidden();
    const gone = 1 - b(3, 0, .14); k.framed('closing', gone, [0, 0, 0], jig);
    const slab = k.prop('slab', b(1, .5, .9)); slab.position.set(0, .25, 0);
    /* ---- clamps and pads come off ---- */
    const off = i => 1 - b(0, .1 + i * .13, .46 + i * .13), long = { small: false, P: jig }, C = (z, side) => ({ a: [-33, 442, z], b: [403, 442, z], side, ...long });
    k.clamp('stand_top', { a: [-15, 785, -185], b: [385, 785, -185], side: [0, 0, -1], P: jig }, off(0)); k.clamp('stand_front', C(176, [0, 0, 1]), off(1)); k.clamp('stand_rear', C(-176, [0, 0, -1]), off(1.6)); k.clamp('stand_mid', C(0, [0, -1, 0]), off(.6));
    const pad = b(0, .72, .96); k.framed('caulL', 1 - b(0, .86, .98), [-90 * pad, 0, 0], jig); k.framed('caulR', 1 - b(0, .86, .98), [90 * pad, 0, 0], jig);
    k.arrow('up', k.w([185, 540, 40]), k.w([185, 680, 40]), b(1, .02, .16) * (1 - b(1, .72, .9)));
    /* ---- the lean: a plumb line at the front left foot, and the leg beside it ---- */
    const lean = b(3, .62, .8) * (1 - b(4, 0, .15)), s = Math.sin(k.theta), c = Math.cos(k.theta), foot = [-236.8, 0, 200], L = 380;
    k.line('plumb', foot, [foot[0], L * b(3, .6, .85), 200], { w: 1.5, color: 0xd22a1e, alpha: lean }); k.line('along', [foot[0], 0, 200.6], [foot[0] + L * s, L * c, 200.6], { w: 1.5, color: 0xd22a1e, alpha: lean });
    k.label('ten', '10°', [foot[0] - 34, 250, 200], b(3, .74, .88) * (1 - b(4, 0, .15)), 'dim');
    /* ---- one foot from close by: it stands on its lower right edge ---- */
    const near = b(4, .3, .5) * (1 - b(5, 0, .12)), E0 = [138.9, .5, 200.5], cut = b(4, .56, .74) * (1 - b(5, 0, .12));
    k.make('stand_gap', T => { const h = new T.Shape(); h.moveTo(109.4, .3); h.lineTo(109.4, 5.3); h.lineTo(138.6, .3); const o = new T.Mesh(new T.ExtrudeGeometry(h, { depth: 28.6, bevelEnabled: false }).translate(0, 0, 170.7), new T.MeshBasicMaterial({ color: 0x4a4e52, depthWrite: false })), g = new T.Group(); o.noShadow = true; g.add(o); return g; }, (.62 * b(4, .1, .4)) * (1 - b(5, 0, .3)));      // the dark gap under the raised side of the foot
    k.line('edge', E0, [138.9, .5, lerp(200.5, 169.5, b(4, .32, .56))], { w: 3.2, color: 0xd22a1e, alpha: near }); k.label('edge', 'stands on this edge', [176, -7, 185], near);
    k.line('cut', [109.4 - 4, 6.2, 200.6], [140 + 4, 6.2, 200.6], { w: 1.2, alpha: cut }); k.label('cut', 'do not cut level', [90, 19, 205], cut, 'bad');
    /* ---- gauge on the stone, slid against the right face of P04 ---- */
    const near2 = b(5, .16, .66), leave = b(6, 0, .22); k.gauge(b(5, .08, .24) * (1 - b(6, .06, .26)), 150 * (1 - near2) + 150 * leave);
    k.label('P04', 'P04', k.at('P04', [330, 300, 200]), b(5, .2, .36) * (1 - b(6, 0, .1))); k.label('g', '10° ± 0.2°', [262, 330, 188], b(5, .7, .84) * (1 - b(6, 0, .1)), 'good');
    k.arrow('ga', [330, 90, 188], [275, 90, 188], b(5, .14, .26) * (1 - b(5, .56, .7)));
    /* ---- press on three feet, feel under the fourth ---- */
    const press = b(6, .3, .5) * (1 - b(7, 0, .2)), push = 26 * b(6, .5, .95); FEET.forEach(([id, f, z], i) => { if (id === 'P04') return; const e = i < 2 ? 0 : 370, q = k.at(id, [e, f + 34, z + 15]); k.arrow('p' + i, [q.x + 4, 190 - push, q.z + 12], [q.x + 4, 80 - push, q.z + 12], press); });
    k.label('4', 'the fourth foot', [212, 2, 214], b(6, .55, .72) * (1 - b(7, 0, .15)));
    const f = k.prop('feeler', b(7, .1, .24)), into = b(7, .2, .52), slide = b(7, .56, .92); f.rotation.z = 7 * Math.PI / 180; f.position.set(139.3 + 60 * (1 - into), .4, lerp(191, 178, slide));
    k.label('gap', 'gap at most 0.30 mm', [205, 58, 190], b(7, .5, .66), 'good');
  },
};
