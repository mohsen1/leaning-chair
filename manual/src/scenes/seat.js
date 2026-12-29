/* Step 6: seat depth, rounded edges, tape, paint on the hidden faces, six loose tenons, wax.
   The seat P12 lies with its flat underside on two bearers, whichever form it has; P05 and P06 lie beside it, inner face up. */
import * as THREE from 'three';
import { DOM, lerp, mix, seg, E } from '../film.js';
import { cloth, border } from './sand.js';
const Y0 = 40, DL = ['H01_D1', 'H01_D2', 'H01_D3'], DR = ['H01_D4', 'H01_D5', 'H01_D6'], DUST = 0xb98a52, RED = 0xd22a1e;
const std = (color, roughness = .8, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, ...extra }), V = a => new THREE.Vector3(...a);
const aim = (g, w, h) => { const y = V(h).normalize(), x = V(w); x.addScaledVector(y, -x.dot(y)).normalize(); g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, x.clone().cross(y))); return g; };       // turn a tool: w = its width, h = its handle
const BM = (w, h, d, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); return o; };
const CM = (r, h, m, y = 0, n = 48) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, n), m); o.position.y = y; return o; };
const grp = (...o) => { const g = new THREE.Group(); if (o.length) g.add(...o); return g; };

function table(k) {      // everything follows from the seat form that is chosen on the page
  const C = k.data.chair.params, [l0, l1] = C.seat_left, r1 = C.seat_right[1], r0 = k.seatForm === 'even' ? r1 - (l1 - l0) : C.seat_right[0], at = (a, b) => e => lerp(a, b, (e - 15) / 340);
  const low = at(l0, r0), top = at(l1, r1), turn = -Math.atan2(r0 - l0, 340), P = k.turned('stand', [0, 0, 1], turn * 180 / Math.PI), c = k.w([185, low(185), 0], P);
  return { low, top, pose: k.moved(P, [-c.x, Y0 - c.y, 0]), tilt: Math.atan2(r1 - l1, 340) + turn, front: k.moved(k.turned('stand', [1, 0, 0], 90), [0, Y0 + 200, -155]), rear: k.moved(k.turned('stand', [1, 0, 0], -90), [0, Y0 + 200, 155]), r0, r1 };
}
/* paint and tape on the right side edge of the seat, frame coordinates. paint: how far the brush has come from the front edge, tape: 0..1 for each of the three pieces */
const PAINT = [[128, 167.5], [35, 102], [-102, -35], [-167.5, -128]], TAPE = [[102, 128], [-35, 35], [-128, -102]];
function rightEdge(k, T, paint, tape) {
  const g = k.make('st_end', () => { const o = { roughness: .5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }, p = std(0xffffff, .5, o), t = std(0x3d79a8, .85, o), G = grp(...PAINT.map(() => BM(.5, 1, 1, p)), ...TAPE.map(() => BM(1, 1, 1, t))); G.p = p; G.children.forEach(m => { m.noShadow = true; }); G.matrixAutoUpdate = false; return G; });
  g.matrix.copy(k.matrix(T.pose)); g.matrixWorldNeedsUpdate = true; g.p.color.copy(k.hiddenSkins[0].material.color);
  [...PAINT, ...TAPE].forEach(([a, z], i) => { const m = g.children[i], from = i < 4 ? Math.max(a, paint) : lerp(z, a, tape[i - 4]); m.visible = from < z - .01; if (!m.visible) return; const d = i < 4 ? .7 : .4; m.scale.set(1, T.r1 - T.r0 - 2 * d, z - from); m.position.set(i < 4 ? 355.05 : 355.3, (T.r0 + T.r1) / 2, (from + z) / 2); });
}

/* own small things */
const bearers = () => grp(...[-105, 105].map(x => BM(44, Y0, 630, std(0x64798a, .8), x, Y0 / 2, 0)));
const steelRule = () => { const s = std(0xb4babd, .38, { metalness: .18 }), d = std(0x2a2c2f, .6), g = grp(BM(380, 1.4, 28, s, 190, .7, 0)); for (let i = 1; i < 38; i++) { const n = i % 5 ? 6 : i % 10 ? 10 : 14, o = BM(.9, .3, n, d, i * 10, 1.55, 14 - n / 2); o.noShadow = true; g.add(o); } return g; };
const wet = () => { const g = grp(); for (let i = 0; i < 2; i++) { const o = BM(1, .5, 1, std(0x5b3c1c, .35, { transparent: true, opacity: .3, depthWrite: false })); o.noShadow = true; g.add(o); } return g; };
const roll = () => { const t = std(0x3d79a8, .8), o = grp(CM(30, 34, t), CM(19, 34.6, std(0xc9a877, .9)), CM(16, 35.2, std(0x3a3f45, .9))), g = grp(o); o.rotation.x = Math.PI / 2; return g; };
const peel = () => { const t = std(0x3d79a8, .85, { side: THREE.DoubleSide }), arc = new THREE.Mesh(new THREE.CylinderGeometry(13, 13, 34, 24, 1, true, 0, Math.PI * .86), t), tail = BM(1, .7, 34, t, 0, 0, 0); arc.rotation.x = Math.PI / 2; const g = grp(arc, tail); g.tail = tail; return g; };
const waxStick = () => { const w = std(0xf1e6c4, .35), a = CM(9, 46, w, 23, 32), b = CM(9.6, 26, std(0x2f5d50, .7), 46, 32); return grp(a, b); };
const paintTop = () => { const m = std(0xffffff, .3), o = CM(47, 2, m, 0); const g = grp(o); g.m = m; return g; };
const film = side => (THREE_, k) => { const m = std(0xe89a10, .14, { emissive: 0x8a4a00, emissiveIntensity: .3 }), g = new THREE.Group(); m.transparent = true; m.opacity = .9; const s = new THREE.Shape(); s.absarc(6.9, 0, 4.25, -Math.PI / 2, Math.PI / 2); s.absarc(-6.9, 0, 4.25, Math.PI / 2, Math.PI * 1.5); s.closePath();
  for (const d of k.data.chair.dominos.filter(d => d.into_seat === side)) { const x = new THREE.ExtrudeGeometry(s, { depth: 25.2, bevelEnabled: false, curveSegments: 10 }); x.rotateY(Math.PI / 2); const o = new THREE.Mesh(x, m); o.position.set(side > 0 ? 15 : 329.8, d.f, d.z); o.noShadow = true; g.add(o); } g.matrixAutoUpdate = false; return g; };

export default {
  beats: [
    { d: 3.4, li: 0, cap: 'Measure the seat depth. The right value depends on the wood moisture', cam: [22, 44, 1260, [-20, 50, 34]] },
    { d: 3.8, li: 1, cap: 'Round the long edges by about 1 mm, but stop at the joint lines', cam: [28, 38, 1090, [0, 48, 100]] },
    { d: 4.6, li: 1, cap: 'Sand to P180, dampen, let dry, take off the raised fibres', cam: [24, 40, 1100, [-16, 48, 78]] },
    { d: 3.1, li: 2, cap: 'Tape over tenons, shoulders, slots, glue faces, top and underside', cam: [36, 40, 1330, [-6, 46, 28]] },
    { d: 3.8, li: 3, cap: 'Paint the front and rear edge, then one thin coat on the side edges', cam: [42, 36, 1080, [8, 50, 72]] },
    { d: 3.3, li: 3, cap: 'Then the inner faces of P05 and P06. At most three thin coats', cam: [32, 40, 1330, [-14, 52, 24]] },
    { d: 2.5, li: 4, cap: 'When the paint is hard, take off the tape', cam: [36, 40, 1330, [-6, 46, 28]] },
    { d: 3.3, li: 4, cap: 'Glue all six loose tenons 25 mm deep into the seat', cam: [30, 50, 1110, [6, 46, 12]] },
    { d: 4.2, li: 5, cap: 'After 24 hours, wax the four outer ones. No wax on the middle ones', cam: [52, 40, 620, [165, 55, 6]] },
  ],
  draw(k, b, t) {
    const T = table(k), aside = b(6, .82, 1); k.pose(T.pose); k.show('P12'); k.show(['P05', 'P06'], 1 - aside); k.set('P05', k.moved(T.front, [0, 0, 70 * aside])); k.set('P06', k.moved(T.rear, [0, 0, -70 * aside])); k.make('st_bearers', bearers);
    const S = (e, z, up = 0) => k.at('P12', [e, T.top(e) + up, z]), col = k.hiddenSkins[0].material.color, dust = (key, p, dir, a, o = {}) => k.cloud(key, 'dust', p, dir, a, t, { reach: 110, spread: .8, size: 13, color: DUST, ...o });
    /* 0 depth: rule from the front edge, then the line of the table that belongs to the measured moisture */
    { const p = b(0, .04, .34, E.out), a = b(0, .02, .16) * (1 - b(1, 0, .14)), g = k.make('st_rule', steelRule, a), at = S(66, 168.5, .3); g.position.set(at.x, at.y + 60 * (1 - p), at.z + 70 * (1 - p)); g.rotation.set(0, Math.PI / 2, 0);
      const q = b(0, .32, .54), off = 1 - b(1, 0, .12); k.dim('st_d', S(112, 168.5, 3), S(112, lerp(168.5, -168.5, q), 3), '', q * off, [1, 0, 0]);
      const row = (key, text, z, x, c) => k.label(key, text, S(238, z, 3), x * off, c), pick = b(0, .8, .9); row('st_t0', 'European ash', -100, b(0, .46, .56), ''); row('st_t1', '8 %: 335.3 mm', -38, b(0, .5, .6) * (1 - .45 * pick), 'soft'); row('st_t2', '9 %: 336.6 mm', 24, b(0, .54, .64) * (1 - pick), 'soft'); row('st_t4', '9 %: 336.6 mm', 24, pick, 'good'); row('st_t3', '10 %: 337.9 mm', 86, b(0, .58, .68) * (1 - .45 * pick), 'soft'); }
    /* 1 rounding: front edge of the seat, then the inner edge of the front rail. The block leans at 45 degrees on the edge */
    { const a = b(1, .06, .16) * (1 - b(1, .94, 1)), u = b(1, .16, .5), v = b(1, .6, .92), m = b(1, .5, .6), A = S(lerp(68, 302, u), 168.2, -.3), B = k.at('P05', [lerp(302, 68, v), 444.7, 170.3]), at = A.clone().lerp(B, m), idle = m > 0 && m < 1; at.y += 40 * Math.sin(Math.PI * m) + 50 * (1 - b(1, .06, .16)) + 50 * b(1, .93, 1);
      const w = 45 + 16 * Math.sin(t * 7), g = k.prop('sander', a, 'st_s1'); g.position.copy(at); g.rotation.set(w * Math.PI / 180, 0, T.tilt * (1 - m));
      dust('st_d1', at, [.25, .1, 1], idle ? 0 : b(1, .16, .2) * (1 - b(1, .89, .93)));
      const l = b(1, .54, .64) * (1 - b(2, 0, .12)); k.label('st_j', 'joint line', [256, 40, 232], l, 'bad'); for (const e of [15, 355]) { k.line('st_ja' + e, k.at('P05', [e, 415, 169.5]), k.at('P05', [e, 445.5, 169.5]), { w: 2.6, color: RED, alpha: l }); k.line('st_jb' + e, k.at('P05', [e, 445.5, 169.5]), k.at('P05', [e, 445.5, 200]), { w: 2.6, color: RED, alpha: l }); } }
    /* 2 sand the edge, dampen, let dry, sand again */
    { const h = k.prop('sander', b(2, .02, .08) * (1 - b(2, .29, .34)), 'st_s0'), u = b(2, .08, .29, E.linear), e = 185 + 112 * Math.sin(u * Math.PI * 2 - Math.PI / 2), p = S(e, 168.8, 0); p.y = Y0 + 34; const o = 34 * (1 - b(2, .02, .08)) + 34 * b(2, .29, .34); p.z += o; p.y += o; h.position.copy(p); h.rotation.set(Math.PI / 2, 0, 0); dust('st_d0', p, [0, .1, 1], u > 0 && u < 1 ? 1 : 0); k.label('st_180', 'P180', p.clone().add(V([0, 52, 30])), b(2, .05, .1) * (1 - b(2, .28, .32)), 'soft');
      const a = b(2, .32, .38) * (1 - b(2, .6, .66)), w = b(2, .35, .61, E.linear) * 2, f = [seg(w, .04, .8), seg(w, 1.2, 1.96)], g = k.make('st_cloth', cloth, a), at = S(lerp(95, 275, f[0] - f[1]), lerp(84, -84, seg(w, .78, 1.22)), .4); g.position.copy(at); g.position.y += 50 * (1 - b(2, .32, .38)) + 60 * b(2, .6, .66); g.rotation.set(0, .2 * Math.sin(t * 3), T.tilt); g.scale.set(1.35, 1.2, 1.4);
      const W = k.make('st_wet', wet, (w > 0 ? 1 : 0) * (1 - b(2, .62, .76))); W.children.forEach((o, j) => { const q = f[j], len = 344 * q, c = j ? 354 - len * .491 : 16 + len * .491; o.visible = q > .02; o.position.copy(S(c, j ? -84.2 : 84.2, .1)); o.scale.set(Math.max(1, len), 1, 168.3); o.rotation.set(0, 0, T.tilt); });
      k.label('st_dry', 'let it dry', S(185, 0, 4), b(2, .62, .67) * (1 - b(2, .72, .77)), 'soft');
      const v = b(2, .79, .97, E.linear), r = k.prop('sander', b(2, .73, .79) * (1 - b(2, .97, 1)), 'st_s2'), q = S(185 - 112 * Math.cos(v * Math.PI * 2), lerp(118, -60, v), .2); r.position.copy(q); r.position.y += 50 * (1 - b(2, .73, .79)) + 40 * b(2, .97, 1); r.rotation.set(0, 0, T.tilt); dust('st_d2', q, [0, .15, 1], v > 0 && v < 1 ? .8 : 0, { reach: 120 }); }
    /* 3 tape on, 6 tape off. The tape on the seat stops about 5 mm before the front and rear edge */
    const q6 = b(6, .06, .74), right = [0, 1, 2].map(i => b(3, .44 + i * .08, .6 + i * .08) * (1 - b(6, .1 + i * .14, .3 + i * .14)));
    { const p = b(3, .08, .58), K = k.tapeSkins; k.skinTo(K.slice(6, 8), p * (1 - q6)); k.skinTo(K.slice(0, 3), b(3, .4, .7) * (1 - q6)); K.slice(8).forEach((s, i) => k.skinTo([s], b(3, .5 + .08 * (i % 2), .72 + .08 * (i % 2)), 1 - b(6, .2 + .1 * i, .4 + .1 * i)));
      const e = lerp(15, 356, p); for (const z of [146, -146]) { const r = k.make('st_roll' + z, roll, b(3, 0, .1) * (1 - b(3, .58, .7))); r.position.copy(S(Math.min(e, 352), z, 30.6)); r.position.y += 60 * (1 - b(3, 0, .1)) + 70 * b(3, .58, .7); r.rotation.z = -e / 30; }
      const l = b(3, .72, .86) * (1 - b(4, 0, .12)); k.label('st_t6', 'glue face: 70 mm', [236, 14, 34], l); k.label('st_t5', 'tenon and shoulder', [286, 24, 226], l);
      const f = lerp(356, 15, q6), n = Math.min(110, 8 + 356 - f), A = Math.PI * .86, c = Math.cos(.25), d = Math.sin(.25);
      for (const z of [146, -146]) { const g = k.make('st_peel' + z, peel, q6 > 0 ? b(6, .03, .1) * (1 - b(6, .74, .86)) : 0); g.position.copy(S(Math.max(f, 17), z, 13.6)); g.position.y += 70 * b(6, .74, .9); g.rotation.set(0, 0, T.tilt); g.tail.scale.x = n; g.tail.position.set(13 * Math.sin(A) - c * n / 2, -13 * Math.cos(A) + d * n / 2, 0); g.tail.rotation.z = -.25; } }
    /* 4 the edges of the seat, round the front corner; the rear and left edge keep pace out of sight. 5 inner faces of the rails */
    { const H = k.hiddenSkins, u = b(4, .08, .5), m = b(4, .5, .62), x = b(4, .62, .93), v = b(5, .2, .48), n = b(5, .48, .66), y = b(5, .66, .93); k.skinTo([H[2], H[3]], u); border(k, u); k.skinTo(H.slice(4, 8), x); k.skinTo([H[0]], v);
      rightEdge(k, T, lerp(170, -168, x), right);
      if (b(4) > 0 && b(4) < 1) { const e = lerp(26, 344, u), A = k.at('P12', [e, (T.low(e) + T.top(e)) / 2 + 2, 171]), B = k.at('P12', [357.5, (T.low(355) + T.top(355)) / 2 + 2, lerp(156, -156, x)]), at = A.lerp(B, m), g = k.prop('paintbrush', b(4, .02, .1) * (1 - b(4, .94, 1))), o = 26 * Math.sin(Math.PI * m) + 40 * (1 - b(4, .02, .1)) + 50 * b(4, .93, 1); at.x += o * m; at.z += o * (1 - m); at.y += .5 * o; g.position.copy(at); aim(g, [0, 1, 0], mix([-.34 + .08 * Math.sin(t * 6), .42, .84], [.84, .42, .34 + .08 * Math.sin(t * 6)], m)); }
      if (b(5) > 0 && b(5) < 1) { const A = k.at('P05', [lerp(26, 344, v), 430, 169.6]), B = k.at('P06', [lerp(344, 26, y), 430, -169.6]), at = A.lerp(B, n), s = lerp(-1, 1, n), g = k.prop('paintbrush', b(5, .08, .18) * (1 - b(5, .94, 1))); at.y += 90 * Math.sin(Math.PI * n) + 40 * (1 - b(5, .08, .18)) + 50 * b(5, .93, 1); g.position.copy(at); aim(g, [0, 0, 1], [.42 * s, .9, 0]); }
      rearRail(k, y, col);
      const a = b(4, 0, .1) * (1 - b(6, 0, .2)), tin = k.prop('tin', a), top = k.make('st_paint', paintTop, a); tin.position.set(-268, 0, -70); top.m.color.copy(col); top.position.set(-268, 112, -70); }
    /* 7 loose tenons */
    { const F = k.data.chair.dominos, a = b(7, .06, .2), pr = b(7, .46, .82), pl = b(7, .4, .76), dr = 58 * (1 - pr), dl = 58 * (1 - pl); k.show(DOM, a); k.off(DR, [dr, 0, 0]); k.off(DL, [-dl, 0, 0]);
      const gl = b(7, .2, .38) * (1 - b(7, .9, 1)); for (const [key, s, d] of [['st_gr', -1, dr], ['st_gl', 1, -dl]]) k.make(key, film(s), gl).matrix.copy(k.matrix(T.pose, [d, 0, 0]));
      const D = (e, z) => k.at('H01_D6', [e, F[5].f + 4.6, z]), i = b(7, .28, .38) * (1 - b(7, .48, .58)), s = b(7, .84, .94) * (1 - b(8, 0, .1)); k.dim('st_25', D(330, 132), D(355, 132), '', i, [0, 0, 1]); k.label('st_25t', '25 mm', D(352, 160), i, 'dim'); k.dim('st_15', D(355, 132), D(370, 132), '', s, [0, 0, 1]); k.label('st_15t', '15 mm stick out', D(404, 150), s, 'dim'); }
    /* 8 a day later: wax on the outer ones */
    { const h = b(8, 0, .28, E.linear); if (b(8) > 0) { k.night(Math.sin(Math.PI * h) * .8); k.readout(h < 1 ? `${Math.round(h * 24)} h` : ''); }
      const W = k.waxSkins, F = k.data.chair.dominos, part = (d, p) => (d.z - 13 + 26 * p + 200) / 400, p1 = b(8, .36, .58), p2 = b(8, .7, .92), m = b(8, .58, .7);
      if (p1 > 0) k.skinTo([W[3], W[1]], part(F[5], p1)); if (p2 > 0) k.skinTo([W[2], W[0]], part(F[3], p2));
      if (b(8, .26, .34) > 0) { const rub = (id, d, p) => k.at(id, [364 + 3 * Math.sin(t * 13), d.f + 4.4, d.z - 9 + 18 * p]), at = rub('H01_D6', F[5], p1).lerp(rub('H01_D4', F[3], p2), m), g = k.make('st_wax', waxStick, b(8, .28, .35) * (1 - b(8, .93, 1))), o = 34 * Math.sin(Math.PI * m) + 40 * (1 - b(8, .28, .36)) + 40 * b(8, .93, 1); at.y += o; g.position.copy(at); aim(g, [0, 0, 1], [.55, .84, 0]); }
      const l = b(8, .48, .56); k.label('st_w1', 'wax', k.at('H01_D6', [396, F[5].f, F[5].z + 6]), l); k.label('st_w2', 'no wax', k.at('H01_D5', [398, F[4].f, F[4].z]), l, 'bad'); k.label('st_w3', 'wax', k.at('H01_D4', [398, F[3].f, F[3].z]), b(8, .84, .92)); }
  },
};
/* paint on the inner face of the rear rail, from the right to the left: the way the brush comes back */
function rearRail(k, p, col) { const g = k.make('st_p06', () => { const m = std(0xffffff, .5, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), o = BM(1, 28.8, .45, m); o.noShadow = true; const G = grp(o); G.m = m; G.matrixAutoUpdate = false; return G; }, p > 0 ? k.parts.P06.st.a : 0), w = Math.max(.5, 338.8 * p); if (!g.visible) return; g.m.color.copy(col); g.matrix.copy(k.matrix(k.parts.P06.st.pose)); g.matrixWorldNeedsUpdate = true; g.children[0].scale.x = w; g.children[0].position.set(354.4 - w / 2, 430, -169.82); }
