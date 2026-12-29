/* Workshop things for the step films. World millimetres, Y up. Each builder returns a group; the comment says where its origin sits. */
import * as THREE from 'three';
const M = (color, roughness = .6, metalness = 0, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, metalness, ...extra });
const mesh = (g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); return o; };
const box = (w, h, d, m, x, y, z) => mesh(new THREE.BoxGeometry(w, h, d), m, x, y, z);
const cyl = (r0, r1, h, m, x, y, z, n = 28) => mesh(new THREE.CylinderGeometry(r0, r1, h, n), m, x, y, z);
const G = (...o) => { const g = new THREE.Group(); if (o.length) g.add(...o); return g; };
const rounded = (w, h, r, d, m) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); const g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: Math.min(2, d / 4), bevelThickness: Math.min(2, d / 4), bevelSegments: 2, curveSegments: 8 }); g.translate(0, 0, -d / 2); return new THREE.Mesh(g, m); };
const beech = () => M(0xc98f5a, .6), steel = () => M(0xb4babd, .38, .18), dark = () => M(0x2a2c2f, .55), red = () => M(0xc23a22, .5), grey = () => M(0x9b968c, .8);
const tube = (pts, r, m, n = 40) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), n, r, 8), m);

export const PROPS = {
  /* wooden mallet: the middle of its striking face is the origin, it strikes towards -Y, handle runs along +X */
  mallet() { const h = box(66, 100, 66, beech(), 0, 50, 0), s = cyl(11, 13, 250, beech(), 150, 52, 0); s.rotation.z = Math.PI / 2; return G(h, s); },
  /* flat glue brush: tip of the bristles at the origin, handle up along +Y */
  brush() { return G(box(9, 22, 4, M(0xe9d9b0, .8), 0, 11, 0), box(12, 16, 7, steel(), 0, 30, 0), cyl(4.5, 6, 120, M(0xb5402a, .5), 0, 98, 0, 16)); },
  /* wide paint brush: tip at the origin, handle up */
  paintbrush() { return G(box(34, 34, 10, M(0x33302b, .9), 0, 17, 0), box(38, 20, 14, steel(), 0, 44, 0), cyl(6, 11, 130, beech(), 0, 118, 0, 16)); },
  /* calliper: gap between the jaws is centred on the origin, jaws point to -Y, beam along X. children: fix, mov. set gap with g.gap(mm) */
  calliper() { const m = steel(), f = G(box(8, 58, 6, m, -4, 12, 0), box(230, 16, 5, m, 100, 48, 0), box(26, 20, 6, m, -4, 48, 0)), v = G(box(8, 58, 6, m, 4, 12, 0), box(56, 30, 9, dark(), 30, 48, 0), box(34, 14, 1, M(0xdfe6d8, .3), 32, 50, 5.2)), g = G(f, v); g.gap = w => { f.position.x = -w / 2; v.position.x = w / 2; }; g.gap(30); return g; },
  /* steel rule lying flat: starts at the origin and runs along +X, 1 m long */
  rule() { const g = G(box(1000, 1.5, 30, steel(), 500, .75, 0)); for (let i = 0; i <= 100; i++) g.add(box(.7, .3, i % 10 ? 7 : 14, dark(), i * 10, 1.7, 15 - (i % 10 ? 3.5 : 7))); g.children.forEach((c, i) => { if (i) c.noShadow = true; }); return g; },
  /* try square: inner corner at the origin, stock along -Y, blade along +X */
  square() { return G(box(18, 120, 16, beech(), -9, -60, 0), box(150, 28, 2, steel(), 66, 14, 0)); },
  /* feeler gauge: tip of the blade at the origin, holder along +X */
  feeler() { return G(box(70, .5, 13, steel(), 35, 0, 0), box(80, 12, 18, dark(), 108, 0, 0)); },
  /* thin card or paper strip lying flat, centred */
  card() { return G(box(60, .8, 90, M(0xf5f3ea, .9))); },
  /* cork sanding block with paper: middle of the sanding face at the origin, block above it */
  sander() { return G(box(104, 1.5, 62, M(0x8c4a32, .95), 0, .75, 0), box(100, 34, 60, M(0xc79a62, .9), 0, 18.5, 0)); },
  /* scraper blade: middle of the cutting edge at the origin, blade up */
  scraper() { return G(box(120, 62, 1.6, steel(), 0, 31, 0)); },
  /* spray gun: nozzle at the origin, sprays towards -Z... body and handle behind it (+Z), hose down */
  spraygun() { const m = steel(), n = cyl(5, 9, 22, m, 0, 0, 11, 20); n.rotation.x = Math.PI / 2; const b = cyl(15, 15, 90, m, 0, 0, 62, 24); b.rotation.x = Math.PI / 2; const h = box(22, 110, 30, dark(), 0, -58, 92); h.rotation.x = -.22; return G(n, b, h, cyl(34, 26, 80, M(0xe8e6df, .4), 0, 64, 52), cyl(36, 36, 6, dark(), 0, 106, 52), box(6, 46, 8, m, 0, -34, 66), tube([[0, -112, 104], [0, -170, 130], [30, -260, 200], [90, -340, 330]], 6, dark())); },
  /* workbench with a leg vice, as in the test protocol: bench top edge at x = -15, top at y = 555, vice jaw closes on a 30 mm leg at x = 0 */
  bench() { const m = grey(), zt = 555, q = zt - 158, s = dark(), r = (a, w, x, y, z, ax) => { const c = cyl(a, a, w, s, x, y, z, 16); c.rotation[ax] = Math.PI / 2; return c; }; return G(box(605, 80, 460, m, -317.5, zt - 40, 0), box(80, zt - 80, 340, m, -85, (zt - 80) / 2, 0), box(80, zt - 80, 340, m, -560, (zt - 80) / 2, 0), box(395, 90, 80, m, -322, 125, 0), box(35, 209, 84, m, 32.5, zt - 110.5, 0), r(12, 140, 25, q, 0, 'z'), box(7, 60, 60, s, 53.5, q, 0), r(18, 47, 80, q, 0, 'z'), r(6, 200, 90, q, 0, 'x'), r(10, 16, 90, q, 100, 'x'), r(10, 16, 90, q, -100, 'x')); },
  /* zinc bucket: middle of its bottom at the origin, 290 high; hangs on a bail whose top is at y = 418. g.level(0..1) water */
  bucket() { const z = M(0xbcc1c3, .42, .2, { side: THREE.DoubleSide }), p = [[.1, 6], [104, 6], [108, 0], [126, 143], [129, 147], [128, 152], [146, 287], [150, 290], [147, 294], [143, 290], [106, 10], [.1, 10]].map(a => new THREE.Vector2(...a)), b = mesh(new THREE.LatheGeometry(p, 56), z), w = mesh(new THREE.CylinderGeometry(1, 1, 1, 48), M(0x4f8096, .06, .05)), B = []; for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI; B.push([0, 268 + 150 * Math.sin(a), -148 * Math.cos(a)]); } const g = G(b, w, tube(B, 3.2, dark(), 60)); g.level = l => { const h = Math.max(.5, l * 262); w.scale.set(103 + h * .13, 1.5, 103 + h * .13); w.position.y = 11 + h; w.visible = l > .005; }; g.level(.6); return g; },
  /* rope loop from a rail (30 x 30, its top at the origin's height) down to a knot at y = -len */
  rope(m, len = 130) { const r = M(0x8c7b5e, .9), z = 17; return G(tube([[0, -len, -2], [0, -len * .6, -z], [0, -30, -z], [0, 1, -z + 2], [0, 3.4, 0], [0, 1, z - 2], [0, -30, z], [0, -len * .6, z], [0, -len, 2]], 3, r, 60), mesh(new THREE.SphereGeometry(8, 14, 10), r, 0, -len, 0)); },
  /* sandbag lying flat, bottom at the origin, about 280 x 60 x 200 */
  sandbag() { const g = new THREE.SphereGeometry(1, 36, 20), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), f = v => Math.sign(v) * Math.abs(v) ** .55; P.setXYZ(i, f(x) * 140, f(y) * 30 * (1 + .05 * Math.sin(x * 9 + z * 7)) + 30, f(z) * 98); } g.computeVertexNormals(); return G(new THREE.Mesh(g, M(0xb9a98a, .95)), box(16, 5, 150, M(0x7d6d50, .9), 139, 30, 0)); },
  /* iron weight plate lying flat, bottom at the origin, diameter 260, 34 high */
  plate() { return G(cyl(130, 130, 30, dark(), 0, 17, 0, 48), cyl(134, 134, 12, M(0x35383b, .5), 0, 17, 0, 48), cyl(38, 38, 34, steel(), 0, 17, 0, 32)); },
  /* plywood pad 200 x 200 x 18 on 20 mm foam, bottom at the origin */
  pad(m) { return G(box(196, 20, 196, M(0x6b7074, .95), 0, 10, 0), box(200, 18, 200, m.ply, 0, 29, 0)); },
  /* stack of wood blocks, bottom at the origin, 389 high */
  stack(m) { const g = G(); for (let i = 0; i < 9; i++) g.add(box(i % 2 ? 90 : 100, 42.2, i % 2 ? 100 : 90, m.ply, (i * 37 % 7) - 3, 21.6 + i * 43.2, (i * 53 % 9) - 4)); return g; },
  /* heavy wooden box: middle of its left face at floor level is the origin, body to +X, 330 x 500 x 420 */
  crate() { const g = G(), m = M(0xb58a55, .85), d = M(0x94703f, .85); for (let i = 0; i < 5; i++) g.add(box(320, 92, 410, m, 165, 50 + i * 100, 0)); for (const z of [-196, 196]) for (const x of [22, 308]) g.add(box(44, 500, 18, d, x, 250, z * 1.05)); return g; },
  /* flat stone top, its upper face at the origin's height, 900 x 700 */
  slab() { return G(box(900, 30, 700, M(0x6f7376, .35), 0, -15, 0)); },
  /* two blocks 100 mm high that carry the left frame in pose 'blocks' */
  blocks(m) { return G(box(680, 100, 60, m.ply, 60, 50, 185), box(385, 100, 60, m.ply, -147.5, 50, -185)); },
  /* felt disc 27 across, 1 thick, bottom at the origin */
  felt() { return G(cyl(13.5, 13.5, 1.4, M(0x1d1e20, 1), 0, .7, 0, 28)); },
  /* luggage scale: hook at the origin, body along +X */
  scale() { return G(tube([[0, 0, 0], [6, -9, 0], [18, -7, 0], [24, 0, 0]], 2.2, steel()), rounded(70, 34, 8, 20, dark()).translateX(62), rounded(30, 16, 2, 21, M(0xcfd8c6, .4)).translateX(56)); },
  /* tin of paint, bottom at the origin, 110 high */
  tin() { return G(cyl(52, 52, 110, steel(), 0, 55, 0, 40), cyl(54, 54, 5, steel(), 0, 109, 0, 40)); },
  /* safety glasses, middle at the origin, facing +Z */
  glasses() { const l = M(0xbfd3da, .1, 0), a = rounded(56, 40, 14, 3, l), b = rounded(56, 40, 14, 3, l); l.transparent = true; l.opacity = l.baseOpacity = .55; a.position.x = -32; b.position.x = 32; return G(a, b, box(14, 6, 5, dark()), box(4, 8, 120, dark(), -62, 6, -60), box(4, 8, 120, dark(), 62, 6, -60)); },
};
