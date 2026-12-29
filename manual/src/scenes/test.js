/* Step 2: glue and break the sample joints. Shown on sample J01: leg piece with the open end up, short stub, long rail.
   The pieces are made on the bench top, wait there for seven days beside the samples of the other two kinds and then go into the vice. */
import { seg, lerp, E } from '../film.js';
import { PROPS } from '../props.js';
const X = 315, HANG = 50, LEN = 650 - HANG - 418;                                   // where the bucket hangs, its height above the floor, length of the rope
const D2R = Math.PI / 180, SPECS = [22, 15, 2040, [175, 318, 0]];                       // camera for the glasses: they move up to the eyes of the viewer
const film = (T, boxes) => { const m = new T.MeshStandardMaterial({ color: 0xe89a10, roughness: .14, emissive: 0x8a4a00, emissiveIntensity: .3 }); m.baseOpacity = .9; return addBoxes(T, boxes, m); };
const addBoxes = (T, boxes, m) => { const g = new T.Group(); for (const [a, b] of boxes) { const o = new T.Mesh(new T.BoxGeometry(...b.map((v, i) => v - a[i])), m); o.position.set(...a.map((v, i) => (v + b[i]) / 2)); o.noShadow = true; g.add(o); } g.matrixAutoUpdate = false; return g; };
export default {
  beats: [
    { d: 4.0, li: 0, cap: 'Epoxy the short stub first. A poly-taped or HDPE plug keeps epoxy out (no wax!)', cam: [34, 36, 590, [-492, 604, 92]] },
    { d: 4.6, li: 0, cap: 'Pull the plug at gel stage (2 to 3 h). Epoxy the long rail a day later', cam: [30, 38, 1150, [-335, 585, 70]] },
    { d: 3.4, li: 0, cap: 'Glue three samples of each kind and cure epoxy 72 hours at 21 °C', cam: [20, 46, 1300, [-320, 570, 5]] },
    { d: 3.4, li: 1, cap: 'Clamp the leg piece upright in the vice, open end up', cam: [28, 22, 1900, [-70, 560, 0]] },
    { d: 3.4, li: 1, cap: 'Hang bucket 300 mm from joint, <= 30 mm above a solid catch pad', cam: [22, 13, 1880, [150, 372, 0]] },
    { d: 2.6, li: 1, cap: 'Wear eye protection and keep your feet away', cam: SPECS },
    { d: 4.2, li: 2, cap: 'Add 1 kg every ten seconds. For J01, only 0.5 kg from about 7 kg on', cam: [20, 26, 1860, [190, 372, 0]] },
    { d: 2.4, li: 2, cap: 'Go on until the joint breaks. J09 needs sand or weights, not water' },
    { d: 4.0, li: 3, cap: 'Weigh bucket and cord. The weight in kg times 2.94 is the strength in N·m', cam: [18, 17, 1900, [260, 402, 0]] },
  ],
  draw(k, b) {
    const flat = k.moved(k.turned(k.moved('stand', [185, 0, 0]), [1, 0, 0], 90), [-540, 755, -305]), up = k.moved('stand', [185, 205, -185]);
    /* ---- where the sample is: on the bench, then upright in the vice ---- */
    const rise = b(3, .12, .36), over = b(3, .28, .68), down = b(3, .64, .84), shut = b(3, .82, 1), late = b(3) >= 1;
    const P = late ? up : k.mixP(k.moved(flat, [0, 160 * rise, 0]), k.moved(up, [5 * (1 - shut), 160 * (1 - down), 0]), over);
    const bench = k.prop('bench', 1, 'test_bench'), gap = 13 * (1 - shut), turn = (1 - shut) * 5; [32.5, 25, 53.5, 80, 90, 90, 90].forEach((x, i) => { bench.children[4 + i].position.x = x + gap; });
    bench.children[8].rotation.x = Math.PI / 2 + turn; [1, -1].forEach((s, i) => { const c = bench.children[9 + i]; c.position.y = 397 - s * 100 * Math.sin(turn); c.position.z = s * 100 * Math.cos(turn); c.rotation.x = Math.PI / 2 + turn; });
    /* ---- break: the rail turns about the lower edge of its shoulder until the bucket stands on the floor ---- */
    const fall = seg(b(7, .16, .42, E.linear), 0, 1, E.in), broken = b(7, .16, .2), slope = Math.asin((HANG - .4) / 300) / D2R * fall;
    const R = slope ? k.turned(up, [0, 0, 1], -slope, [15, 620, 0]) : P;
    const hang = k.w([X, 445, 185], R);                                              // top of the rail where the rope lies
    /* ---- the three pieces ---- */
    const stub = 78 * (1 - b(0, .52, .86)), stubIn = b(0, .22, .4), rail = 118 * (1 - b(1, .62, .82)), railIn = b(1, .4, .54);
    k.framed('s_leg', 1, [0, 0, 0], P); k.framed('s_stub', stubIn, [0, 0, -stub], P); k.framed('s_rail', railIn, [rail, 0, 0], R);
    const put = (g, off, Q) => { g.matrix.copy(k.matrix(Q, off)); g.matrixWorldNeedsUpdate = true; return g; }, S = [[-9, 418, 170], [-3, 438, 179]], S2 = [[3, 418, 170], [9, 438, 179]], J = k.joints.J01.tenons.map(t => [t.map(r => r[0]), t.map(r => r[1])]), fat = ([p, q], d) => [p.map(v => v - d), q.map(v => v + d)];
    put(k.make('test_stubTenon', T => addBoxes(T, [S, S2], new T.MeshStandardMaterial({ color: 0xcfa878, roughness: .72 })), stubIn * (stub > .5 ? 1 : 0)), [0, 0, -stub], P);
    put(k.make('test_stubHoles', T => addBoxes(T, [S, S2].map(([p, q]) => [[p[0], p[1], 169.7], [q[0], q[1], 170.2]]), new T.MeshStandardMaterial({ color: 0x4a3a2a, roughness: 1 })), stub > .5 ? 1 : 0), [0, 0, 0], P);
    /* glue on stub and rail: tenons, shoulder, mouths of the mortises */
    const g1 = b(0, .4, .52) * (stub > .3 ? 1 : 0), g2 = b(1, .5, .6) * (rail > .3 ? 1 : 0);
    put(k.make('test_glueStub', T => film(T, [fat(S, .3), fat(S2, .3), [[-14, 416, 169.6], [14, 444, 170.3]]]), g1), [0, 0, -stub], P);
    put(k.make('test_glueRail', T => film(T, [...J.map(j => fat(j, .3)), [[14.6, 416, 171], [15.3, 444, 199]]]), g2), [rail, 0, 0], P);
    /* dummy tenon: in before the stub, out before the rail */
    const dIn = b(0, .06, .36), dOut = b(1, .04, .24); k.framed('dummy_J01', b(0, 0, .14) * (1 - b(1, .2, .28)), [92 * (1 - dIn) + 92 * dOut, 0, 0], P);
    k.label('dum', 'dummy plug, poly-taped (no wax)', k.w([62 + 92 * (1 - dIn), 472, 200], P), b(0, .3, .42) * (1 - b(1, 0, .06)));
    k.label('leg', 'leg piece of sample J01', k.w([72, 262, 176], P), b(0, .02, .12) * (1 - b(0, .8, .92)));
    k.label('stub', 'short stub', k.w([46, 430, 138 - stub], P), b(0, .36, .48) * (1 - b(1, 0, .08)));
    k.label('rail', 'long rail', k.w([190 + rail, 486, 200], P), b(1, .6, .7) * (1 - b(2, 0, .1)));
    k.clamp('test_c', { a: [-15, 430, 185], b: [352, 430, 185], side: [0, 0, -1], reach: 82, P: flat }, b(1, .78, .99, E.linear) * (1 - b(2, .02, .2, E.linear)));
    /* ---- one night between stub and rail, seven while the samples dry ---- */
    const days = seg(b(2, .22, .96, E.linear), 0, 1, E.linear) * 7, one = b(1, .26, .34) * (1 - b(1, .42, .52));
    k.night(Math.max(.75 * one, days > 0 && days < 7 ? .27 * (1 - Math.cos(days * 2 * Math.PI)) : 0));
    if (b(1, .02, .04) > 0 && b(1, .5, .52) < 1) k.readout(b(1, .3, .32) > 0 ? '1 day' : '2 to 3 h');
    if (b(2, .1, .2) > 0 && b(3, 0, .12) < 1) { const n = Math.max(1, Math.min(3, Math.floor(days * 3 / 7) + 1)); k.readout(n === 1 ? '1 day' : n + ' days'); }
    /* one sample of each of the two other kinds: J09 without stub, J03 with stub. Both have the post going on above and below the rail */
    const kinds = b(2, .06, .24), wood = (T, boxes) => { const g = new T.Group(); for (const [p, q] of boxes) { const o = new T.Mesh(new T.BoxGeometry(...q.map((v, i) => v - p[i])), new T.MeshStandardMaterial({ color: 0xcfa878, roughness: .72 })), e = new T.LineSegments(new T.EdgesGeometry(o.geometry), new T.LineBasicMaterial({ color: 0x2b2118, transparent: true, opacity: .34 })); e.isEdge = true; o.add(e); o.position.set(...p.map((v, i) => (v + q[i]) / 2)); g.add(o); } return g; };
    k.make('test_J09', T => wood(T, [[[-130, 555, -50], [-100, 585, 150]], [[-467, 555, 35], [-130, 585, 65]]]), kinds);
    k.make('test_J03', T => wood(T, [[[-500, 555, -225], [-470, 585, -25]], [[-470, 555, -140], [-133, 585, -110]], [[-500, 585, -140], [-470, 625, -110]]]), kinds);
    const three = b(2, .16, .28) * (1 - b(3, 0, .1)); k.label('n1', '3 × J01', [-330, 566, 176], three); k.label('n2', '3 × J09', [-58, 590, 20], three); k.label('n3', '3 × J03', [-300, 625, -128], three);
    k.label('open', 'open end up', k.w([-6, 482, 185], P), b(3, .72, .86) * (1 - b(4, 0, .12)));
    /* ---- rope and bucket ---- */
    const come = b(4, .06, .46), here = b(4, 0, .16), slip = 230 * (1 - come), kg = this.mass(b), weigh = 135 * b(8, .06, .3), lift = 62 * b(8, .42, .62);
    const rope = k.make('test_rope', () => PROPS.rope(k.mat, LEN), here); rope.position.set(hang.x + slip + weigh, hang.y + lift, 0);
    const bucket = k.prop('bucket', here), drop = HANG * fall; bucket.level(Math.min(1, kg / 12.9)); bucket.position.set(hang.x + slip + weigh, HANG - drop + lift, 0);
    const d1 = b(4, .5, .66) * (1 - b(7, .1, .16)); k.dim('d300', [15, 688, 0], [X, 688, 0], '', d1); k.label('t300', '300 mm', [(15 + X) / 2, 730, 0], d1, 'dim'); const d2 = b(4, .66, .82) * (1 - b(6, 0, .08));
    k.dim('d50', [X + 175, 0, 0], [X + 175, HANG, 0], '', d2, [1, 0, 0]); k.line('d50b', [X + 60, HANG, 0], [X + 184, HANG, 0], { w: 1.1, alpha: d2 }); k.label('t50', 'catch pad <= 30 mm', [X + 205, 116, 0], d2, 'dim');
    /* ---- glasses go to the eyes of the viewer; a ring on the floor marks where feet must not be ---- */
    const [az, el, far, aim] = SPECS, A = az * D2R, H = el * D2R, eye = [Math.sin(A) * Math.cos(H), Math.sin(H), Math.cos(A) * Math.cos(H)], gl = b(5, .16, .86), q0 = [-330, 575.5, 108], q1 = aim.map((v, i) => v + eye[i] * far * .86);
    const specs = k.prop('glasses', b(4, .1, .3) * (1 - b(5, .66, .82)), 'test_specs'); specs.position.set(...q0.map((v, i) => lerp(v, q1[i], gl))); specs.rotation.order = 'YXZ'; specs.rotation.set(H * gl, Math.PI + lerp(.25, A, gl), 0);
    const ring = b(5, .2, .45) * (1 - b(6, 0, .12)); k.make('test_ring', T => { const m = new T.Mesh(new T.RingGeometry(268, 276, 72), new T.MeshBasicMaterial({ color: 0xd22a1e, toneMapped: false, side: T.DoubleSide })); m.rotation.x = -Math.PI / 2; m.position.set(X, 1.2, 0); m.noShadow = true; const g = new T.Group(); g.add(m); return g; }, ring); k.label('feet', 'no feet in here', [X + 40, 2, 262], ring, 'bad');
    /* ---- a jug pours water in small steps ---- */
    const jug = b(6, 0, .1) * (1 - b(6, .94, 1)), flow = b(6, .08, .14) * (1 - b(6, .88, .93)), j = k.make('test_jug', T => { const m = new T.MeshStandardMaterial({ color: 0xdfe6e6, roughness: .25, side: T.DoubleSide }); m.transparent = true; m.opacity = .62; const c = new T.Mesh(new T.CylinderGeometry(58, 48, 150, 36, 1, true), m), f = new T.Mesh(new T.CylinderGeometry(48, 48, 3, 36), m), h = new T.Mesh(new T.TorusGeometry(38, 6, 10, 28, Math.PI), m), l = new T.Mesh(new T.CylinderGeometry(10, 20, 26, 12, 1, true, Math.PI, Math.PI), m); c.position.set(58, -75, 0); f.position.set(58, -150, 0); h.position.set(112, -75, 0); h.rotation.z = -Math.PI / 2; l.position.set(3, -12, 0); const g = new T.Group(); g.add(c, f, h); return g; }, jug);
    j.position.set(X + 66, 452, 0); j.rotation.z = lerp(.5, 1.42, flow);
    const top = 460 - 6, low = 63 + Math.min(1, kg / 12.9) * 262; k.make('test_water', T => { const g = new T.Group(), m = new T.Mesh(new T.CylinderGeometry(4.2, 3.2, 1, 14), new T.MeshStandardMaterial({ color: 0x7fb2c6, roughness: .08 })); m.noShadow = true; m.position.y = -.5; g.add(m); return g; }, flow > .5 ? 1 : 0); const w = k.made.test_water; w.position.set(X + 62, top, 0); w.scale.set(1, top - low, 1);
    if (b(6) > 0 && b(8, .86, .88) === 0) k.readout(kg ? kg.toFixed(kg < 7 ? 0 : 1) + ' kg' : ''); else if (b(8, .5, .56) > 0) k.readout('41 N·m');
    k.label('ex', 'example: J01', [560, 742, 0], b(6, 0, .1) * (1 - b(8, 0, .1)));
    /* ---- broken: a crack through the thin wood above the tenons, the shoulder stands open ---- */
    const C = [[15, 640.5], [7, 642], [1, 640], [-5, 643.5], [-9, 650.2]]; for (let i = 0; i < 4; i++) { k.line('cr' + i, [...C[i], 15.4], [...C[i + 1], 15.4], { w: .85, alpha: broken }); }
    k.line('cr9', [-9, 650.4, 15], [-9, 650.4, -12], { w: .85, alpha: broken });
    k.label('open2', 'joint broken', [120, 700, 0], b(7, .4, .56) * (1 - b(8, .2, .32)), 'bad');
    /* ---- the cord slides off the rail together with the bucket, the scale takes it by the loop ---- */
    const sc = k.prop('scale', b(8, .26, .38)); sc.rotation.z = Math.PI / 2; sc.position.set(rope.position.x - 3, rope.position.y - 1.5 + 70 * (1 - b(8, .26, .42)), 0);
    k.label('sum', '13.9 kg × 2.94 = 41 N·m', [rope.position.x, 800, 0], b(8, .7, .82), 'dim'); k.label('ex2', 'example', [rope.position.x + 105, 706, 0], b(8, .66, .78));
  },
  /* kg poured in: steps of 1 kg up to 7, then steps of 0.5 kg up to 12.5. On the scale at the end bucket and cord count too */
  mass(b) { const p = b(6, .1, .9, E.linear); if (!p) return 0; if (b(8, .58, .6) > 0) return 13.9; return p < .42 ? Math.min(7, 1 + Math.floor(p / .42 * 6.999)) : Math.min(12.5, 7 + .5 * Math.floor((p - .42) / .58 * 11.999)); },
};
