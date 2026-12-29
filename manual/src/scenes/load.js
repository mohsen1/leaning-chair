/* Step 12: load the finished chair with dead weight before anyone sits on it. */
import { ALL, seg, lerp } from '../film.js';
const CRATE = 236.6, STACKS = [[-64, -62], [91, 62]];                                  // left face of the box, 20 mm from the seat rail P09; where the two stacks of wood stand (x, z)
const ROUND = ['J01', 'J08', 'J12', 'J11', 'J07', 'J03', 'J05', 'J06', 'J04', 'J09', 'J13', 'J14', 'J10', 'J02'];      // the fourteen joints, once round the chair
const RED = 0xd22a1e;
export default {
  beats: [
    { d: 2.8, li: 0, cap: 'Write down the seat height. Stack wood under the seat, 20 mm below it', cam: [-58, 3, 1330, [6, 276, 0]] },
    { d: 2.8, li: 0, cap: 'A heavy box on the leaning side, 20 mm from the seat rail', cam: [4, 13, 1800, [160, 318, 0]] },
    { d: 3.8, li: 1, cap: 'Load the middle of the seat: 25, 50 and 75 kg for one minute each', cam: [-15, 17, 2260, [105, 418, 0]] },
    { d: 3.0, li: 1, cap: 'Then 100 kg for five minutes. Stop here if your samples were weaker' },
    { d: 2.6, li: 1, cap: 'Only if they were as strong as calculated: 115 kg for 5, 130 kg for 10 minutes' },
    { d: 3.2, li: 2, cap: 'Water only for the first 50 kg: more of it stands too high and can fall over', cam: [-13, 9, 3250, [80, 672, 0]] },
    { d: 2.8, li: 3, cap: 'With 100 kg on the seat, pull the back gently with a luggage scale', cam: [-104, 13, 2320, [0, 412, -25]] },
    { d: 2.8, li: 3, cap: 'Then the sides. After that, 100 kg off and on again, 50 times', cam: [-24, 17, 2280, [40, 410, 0]] },
    { d: 2.4, li: 4, cap: 'Unload, wait half an hour, measure the seat height again', cam: [-20, 16, 2280, [66, 408, 0]] },
    { d: 2.6, li: 4, cap: 'Try the feeler gauge at all fourteen joint lines', cam: [-24, 12, 2200, [48, 396, 0]] },
    { d: 3.2, li: 5, cap: 'Only then sit down, in the middle, holding on to a table', cam: [-20, 12, 2260, [10, 402, 0]] },
  ],
  draw(k, b) {
    const free = b(10, 0, .16), turn = -56 * b(10, .1, 1), pose = k.turned('lean', [0, 1, 0], turn, [13.5, 0, 0]);
    k.pose(b(10) > 0 ? pose : 'lean'); k.show(ALL); k.hidden(); k.paint();
    const s = Math.sin(k.theta), c = Math.cos(k.theta), box = (T, w, h, d, m, x = 0, y = 0, z = 0) => { const o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); return o; };
    /* ---- two stacks of wood, block by block; 389 high, 20 mm of air below the seat ---- */
    STACKS.forEach(([x, z], j) => { for (let i = 0; i < 9; i++) { const p = b(0, .06 + i * .055 + j * .04, .2 + i * .055 + j * .04), g = k.make(`load_blk${j}${i}`, T => { const q = new T.Group(); q.add(box(T, i % 2 ? 90 : 100, 42.2, i % 2 ? 100 : 90, new T.MeshStandardMaterial({ color: 0xd3b78e, roughness: .85 }))); return q; }, p * (1 - free)); g.position.set(x + (i * 37 % 7) - 3, 21.6 + i * 43.2 + 12 * (1 - p), z + (i * 53 % 9) - 4); } });
    const air = b(0, .72, .86) * (1 - b(1, 0, .15)), ax = -118, az = -62; k.dim('air', [ax, 389.5, az], [ax, 408.2, az], '', air, [0, 0, 1], 0xffffff); k.label('air', '20 mm', [ax - 58, 392, az - 98], air, 'dim');
    /* ---- heavy box on the leaning side ---- */
    const q = b(1, .12, .72), crate = k.prop('crate', b(1, .08, .28) * (1 - free)); crate.position.set(CRATE + 330 * (1 - q), 0, 0); crate.scale.y = .88;
    const side = b(1, .74, .92) * (1 - b(2, 0, .12)); k.dim('side', [216, 462, 200], [CRATE, 462, 200], '', side, [0, 1, 0]); k.label('side', '20 mm', [252, 506, 200], side, 'dim');
    /* ---- pad and iron plates: two plates are 25 kg ---- */
    const top = k.w([185, 477.62, 0], 'lean'), tilt = Math.atan2(k.w([355, 510.24, 0], 'lean').y - k.w([15, 445, 0], 'lean').y, 340), up = [-Math.sin(tilt), Math.cos(tilt)], un = i => b(8, .04 + (7 - i) * .055, .2 + (7 - i) * .055), put = (g, h) => { g.position.set(top.x + up[0] * h, top.y + up[1] * h, 0); g.rotation.z = tilt; };
    const padIn = b(2, .02, .2), padOut = b(8, .62, .8), iron = 1 - b(5, 0, .14) * (1 - b(6, .04, .24)); put(k.prop('pad', padIn * (1 - padOut) * iron), .3 + 90 * (1 - padIn) + 90 * padOut);
    for (let i = 0; i < 8; i++) { const n = i >> 1, t0 = n < 3 ? .16 + n * .26 + (i % 2) * .06 : .06 + (i % 2) * .08, p = b(n < 3 ? 2 : 3, t0, t0 + (n < 3 ? .17 : .22)), o = un(i); put(k.prop('plate', Math.min(1, 1.6 * p) * (1 - o) * iron, 'plate' + i), 38.4 + 34 * i + 120 * (1 - p) + 120 * o); }
    const kg = b(3, .32, .36) > 0 ? 100 : [0, 1, 2].reduce((v, n) => b(2, .39 + n * .26, .4 + n * .26) > 0 ? 25 * (n + 1) : v, 0);
    if (kg && b(8, .1, .12) < 1 && iron > .5) k.readout(kg + ' kg'); else if (b(8, .7, .72) > 0 && b(9) === 0) k.readout('30 min');
    /* the stop mark at the top of the stack, and two more plates that only strong samples allow */
    const stop = b(3, .4, .58) * (1 - b(4, 0, .16)), H = top.y + 312; k.line('stop', [-128, H, 134], [lerp(-128, 330, b(3, .4, .66)), H, 134], { w: 2.4, color: RED, alpha: stop }); k.label('stop', 'stop at 100 kg', [400, H, 134], b(3, .56, .7) * (1 - b(4, 0, .16)), 'bad');
    for (const i of [0, 1]) { const p = b(4, .12 + i * .26, .4 + i * .26); put(k.prop('plate', .42 * p * (1 - b(5, 0, .14)), 'load_more' + i), 38.4 + 34 * (8 + i) + 70 * (1 - p)); }
    k.label('more', 'only with strong samples', [390, H + 44, 60], b(4, .3, .46) * (1 - b(5, 0, .12)));
    /* ---- the same weight as water, in layers of 10 kg, stands much higher ---- */
    const gone = 1 - b(6, 0, .14); for (let i = 0; i < 10; i++) { const p = b(5, .12 + i * .06, .24 + i * .06), g = k.make('load_water' + i, T => { const q = new T.Group(), m = new T.MeshStandardMaterial({ color: i < 5 ? 0x5f9fb8 : 0xc7463a, roughness: .12 }), o = box(T, 336 - (i % 2) * 6, 84, 332 - (i % 3) * 4, m); m.transparent = true; m.opacity = i < 5 ? .8 : .62; q.add(o); return q; }, p * gone); g.position.set(13.5, 443 + 43.5 + 87 * i + 30 * (1 - p), 0); }
    k.label('w1', '50 kg of water', [330, 850, 168], b(5, .44, .56) * gone); k.label('w2', '100 kg: too high', [330, 1290, 168], b(5, .74, .86) * gone, 'bad'); k.label('hand', 'no hand or head in here', [0, 330, 200], b(5, .06, .18) * gone, 'bad');
    /* ---- luggage scale at the top rail, pulling to the rear ---- */
    const loop = (key, pts, a, r = 2.2) => { const g = k.make('load_' + key, T => { const G = new T.Group(), m = new T.MeshStandardMaterial({ color: 0x2c3a46, roughness: .9 }); pts.forEach((p, i) => { const A = new T.Vector3(...p), B = new T.Vector3(...pts[(i + 1) % pts.length]), d = B.clone().sub(A), o = new T.Mesh(new T.CylinderGeometry(r, r, d.length(), 10), m); o.position.copy(A).add(B).multiplyScalar(.5); o.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize()); G.add(o, new T.Mesh(new T.SphereGeometry(r, 10, 8), m).translateX(A.x).translateY(A.y).translateZ(A.z)); }); G.matrixAutoUpdate = false; return G; }, a); g.matrix.copy(k.matrix(k.main)); g.matrixWorldNeedsUpdate = true; };
    const back = b(6, .12, .3) * (1 - b(7, 0, .12)), pull = b(6, .5, .9), h1 = k.w([185, 785, -232], 'lean'); loop('strap1', [[185, 768, -167.6], [185, 802.4, -167.6], [185, 802.4, -202.4], [185, 785, -232], [185, 768, -202.4]], back);
    const s1 = k.prop('scale', back, 'scale1'); s1.position.copy(h1).add({ x: 0, y: 0, z: 3 - 70 * (1 - b(6, .12, .42)) }); s1.rotation.y = Math.PI / 2;
    k.arrow('pull1', [h1.x, h1.y, h1.z - 112], [h1.x, h1.y, h1.z - 160 - 60 * pull], b(6, .46, .56) * (1 - b(7, 0, .12)));
    const strip = (key, w, d) => T => { const G = new T.Group(); G.add(box(T, w, 11, d, new T.MeshStandardMaterial({ color: 0xd3b78e, roughness: .85 }), 0, 5.5, 0)); return G; }, s3 = k.make('load_stopRear', strip('r', 440, 26), back); s3.position.set(-64, 0, -214 - 50 * (1 - b(6, .12, .34)));
    k.label('st1', 'stop behind the feet', [-64, 34, -330], back * b(6, .3, .44));
    /* ---- the same at the side: a strap round both left legs at seat height, away from the lean ---- */
    const sd = b(7, .1, .24) * (1 - b(7, .56, .68)), pull2 = b(7, .3, .54), h2 = k.w([-120, 398, 0], 'lean'); loop('strap2', [[17.4, 398, -201], [17.4, 398, 201], [-17.4, 398, 202.4], [-120, 398, 0], [-17.4, 398, -202.4]], sd);
    const s2 = k.prop('scale', sd, 'scale2'); s2.position.copy(h2).add({ x: 3 - 60 * (1 - b(7, .1, .3)), y: 0, z: 0 }); s2.rotation.y = Math.PI;
    k.arrow('pull2', [h2.x - 112, h2.y, 0], [h2.x - 160 - 56 * pull2, h2.y, 0], b(7, .28, .36) * (1 - b(7, .56, .66)));
    const s4 = k.make('load_stopLeft', strip('l', 26, 440), sd); s4.position.set(-281, 0, 0); const other = b(7, .66, .78) * (1 - b(8, 0, .12)), s5 = k.make('load_stopRight', strip('l', 26, 440), other); s5.position.set(155.5, 0, 0);
    k.arrow('pull3', [236, 476, 60], [340 + 90 * b(7, .72, .96), 476, 60], other); k.label('st3', 'then this way', [350, 534, 60], other);
    /* ---- once round all joint lines ---- */
    const see = b(9) * (1 - b(10, 0, .1)); if (see > 0) { let n = 0; ROUND.forEach((id, i) => { const a = seg(b(9, .16, .9, x => x), i / 14, (i + 1.2) / 14.3); if (a > .5) n++; this.ring(k, id, a * (1 - b(10, 0, .1))); }); if (n) k.readout(n + ' of 14'); }
    /* ---- the chair alone ---- */
    const mark = b(10, .06, .2) * (1 - b(10, .6, .78)); const r = k.make('load_mark', T => { const G = new T.Group(), o = new T.Mesh(new T.RingGeometry(92, 97, 64), new T.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, side: T.DoubleSide })); o.rotation.x = -Math.PI / 2; o.noShadow = true; G.add(o); return G; }, mark); const m = k.w([185, 478.4, 0]); r.position.copy(m); r.rotation.set(0, 0, 0); r.rotation.order = 'YZX'; r.rotation.y = turn * Math.PI / 180; r.rotation.z = tilt; k.label('sit', 'the middle of the seat', [m.x, m.y + 64, m.z], mark);
  },
  /* line round the shoulder of a joint */
  ring(k, id, a) {
    const j = k.joints[id], K = j.dir === 'e' ? 0 : 2, o = 2 - K, T = j.tenons[0], x = (j.side < 0 ? T[K][1] : T[K][0]), lo = T[1][0] - j.LO, mid = K === 0 ? (T[2][0] > 0 ? 185 : -185) : (T[0][0] > 180 ? 370 : 0), P = [[-15.8, -.8], [15.8, -.8], [15.8, 30.8], [-15.8, 30.8]].map(([u, v]) => { const p = [0, 0, 0]; p[K] = x; p[o] = mid + u; p[1] = lo + v; return k.w(p); });
    const u = k.u.uPaint.value, pale = k.u.uRaw.value > 0 || .21 * u.r + .72 * u.g + .07 * u.b > .3;                    // dark lines on bare or light wood
    P.forEach((p, i) => k.line(id + i, p, P[(i + 1) % 4], { w: 2.4, color: pale ? 0x1b1c1e : 0xffffff, alpha: a }));
  },
};
