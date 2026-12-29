/* Shared by right.js, rehearse.js and close.js: carrying the chair from the blocks into the closing jig, the four clamps, mallet taps, cloth, brush strokes, and glue on the seat. */
import { LEFT, RIGHT, RAILS, SEAT, ALL, E, seg, lerp } from '../film.js';

/* mallet that swings about the end of its handle. at: world point it strikes from above, yaw: direction of the handle in degrees (0 = to the right), up: 0 touches, 1 raised */
export function mallet(k, key, at, yaw, up, alpha = 1) {
  const g = k.prop('mallet', alpha, key), y = yaw * Math.PI / 180, a = -up * .42, c = Math.cos(a), s = Math.sin(a), px = 270, py = 52;      // px, py: end of the handle
  const x = px - (px * c - py * s), h = py - (px * s + py * c); g.rotation.set(0, y, a, 'YXZ'); g.position.set(at.x + x * Math.cos(y), at.y + h, at.z - x * Math.sin(y)); return g;
}
/* one blow: u 0..1 -> how high the mallet is held; it lands at u = .75 and stays */
export const blow = u => u <= 0 || u >= .75 ? 0 : u < .5 ? seg(u, 0, .5) : 1 - ((u - .5) / .25) ** 2;
/* several blows in a row. p 0..1, n blows -> which one, height of the mallet, and how much of the way is done */
export function blows(p, n) { const q = Math.min(n - 1e-6, Math.max(0, p) * n), i = Math.floor(q), u = q - i; return { i, up: blow(u), done: (i + seg(u, .7, .82)) / n, move: u }; }

/* piece of scrap wood, 90 x 18 x 32, middle of its underside at the point, with the mallet above it. Darker than the ash, and not blue: it is no jig */
export function tap(k, at, hop, up, alpha, yaw) {
  const q = k.make('closing-scrap', T => { const g = new T.Group(), b = new T.BoxGeometry(90, 18, 32), o = new T.Mesh(b, new T.MeshStandardMaterial({ color: 0xa8703c, roughness: .85 })), e = new T.LineSegments(new T.EdgesGeometry(b), new T.LineBasicMaterial({ color: 0x2b2118, transparent: true, opacity: .4 })); o.position.y = e.position.y = 9; g.add(o, e); return g; }, alpha); q.position.copy(at); q.position.y += hop + 60 * (1 - alpha);
  const h = q.position.clone(); h.y += 18.5; mallet(k, 'closing-mallet', h, yaw, up, alpha);
}

/* damp cloth, middle of its underside at the origin */
export function cloth(k, at, alpha = 1, key = 'closing-cloth') {
  const g = k.make(key, T => { const o = new T.SphereGeometry(1, 40, 24), P = o.attributes.position, f = v => Math.sign(v) * Math.abs(v) ** .6; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i); P.setXYZ(i, f(x) * 34, (f(y) + 1) * 9 * (1 + .16 * Math.sin(x * 7 + z * 3) * (y > 0)), f(z) * 25); } o.computeVertexNormals(); const G = new T.Group(); G.add(new T.Mesh(o, new T.MeshStandardMaterial({ color: 0xe3e6e4, roughness: .95 }))); return G; }, alpha);
  g.position.copy(at); g.rotation.set(0, .3, 0); g.scale.setScalar(1); return g;
}

/* own thin things that travel with a part, drawn in frame coordinates */
export function follow(k, key, id, build, alpha = 1) { const g = k.make(key, build, alpha), s = k.parts[id].st; g.matrixAutoUpdate = false; g.matrix.copy(k.matrix(s.pose || k.main, s.off, s.spin)); g.matrixWorldNeedsUpdate = true; g.traverse(o => { o.castShadow = false; }); return g; }
/* painted hidden faces, call it after the seat has its place. The engine's paint on the right side edge fits the wedge seat only: on the even seat it would stand 5 mm below the wood, so it is drawn here instead. */
export function painted(k) {
  k.hidden(); if (k.seatForm !== 'even' || !k.parts.P12.st.a) return; const paint = k.hiddenSkins[0].material.color;
  k.hiddenSkins.forEach(s => { if (s.parent !== k.parts.P12) return; s.geometry.boundingBox || s.geometry.computeBoundingBox(); if (s.geometry.boundingBox.min.x > 300) s.visible = false; });
  const g = follow(k, 'closing-even', 'P12', T => { const G = new T.Group(), [lo, hi] = [k.H + 416.3, k.H + 444.2]; for (const [a, z] of [[-167.5, -128], [-102, -35], [35, 102], [128, 167.5]]) { const m = new T.Mesh(new T.BoxGeometry(.5, hi - lo, z - a), new T.MeshStandardMaterial({ roughness: .5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.position.set(355.05, (lo + hi) / 2, (a + z) / 2); G.add(m); } return G; }, k.parts.P12.st.a); g.children.forEach(m => m.material.color.copy(paint));
}
/* glue on one joint with its own amount on the mortise and on the tenon (k.glue alone hides the other half) */
export function glue(k, id, mortise, tenon) { if (mortise > 0) k.glue(id, mortise, 'mortise'); if (tenon > 0) { k.glue(id, tenon, 'tenon'); k.glueMesh[id].mouth.visible = mortise > 0; } }
/* brush that visits several places in turn. stops: { at: world point, run: [x, y, z] stroke to both sides, tilt: [x, y, z] rotation, n: strokes, sweep: one slow stroke from end to end }. p 0..1 over all stops; out: how it lifts off between them */
export function brushing(k, stops, p, alpha, out = [0, 1, 0]) {
  if (alpha <= 0 || p <= 0) return; const n = stops.length, q = Math.min(n - 1e-6, p * n), i = Math.floor(q), u = q - i, A = stops[Math.max(0, i - 1)], B = stops[i], m = i ? seg(u, 0, .3) : 1, q1 = seg(u, i ? .28 : 0, 1, E.linear), w = B.sweep ? 2 * q1 - 1 : Math.sin(q1 * Math.PI * 2 * (B.n || 1.5)), v = A.at.clone().lerp(B.at, m), h = (i ? 55 * Math.sin(Math.PI * m) : 0) + 50 * (1 - alpha);
  const g = k.prop('brush', alpha), run = B.run || [6, 0, 0]; g.position.set(v.x + w * run[0] + out[0] * h, v.y + w * run[1] + out[1] * h, v.z + w * run[2] + out[2] * h); g.rotation.set(...[0, 1, 2].map(c => lerp(A.tilt[c], B.tilt[c], m)));
}
/* how far stop i of n is done, for the glue that appears under the brush */
export const done = (p, i, n) => seg(p * n - i, .25, .95);
const glueMat = T => { const m = new T.MeshStandardMaterial({ color: 0xe89a10, roughness: .14, emissive: 0x8a4a00, emissiveIntensity: .3, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); m.baseOpacity = .9; return m; };
/* glue on the seat side: the 70 mm strip on its side edge and the middle slot in the side rail. side 'L' or 'R', p = how far the strip is brushed */
export function seatGlue(k, side, slot = 1, strip = 1) {
  const R = side === 'R', e = R ? 355 : 15, f = R ? k.H + 430 : 430, s = R ? 1 : -1;
  if (slot > 0) follow(k, 'closing-slot' + side, R ? 'P09' : 'P08', T => { const c = new T.Shape(), r = 5.3, w = 11 + 1.3, l = w - r; c.absarc(l, 0, r, -Math.PI / 2, Math.PI / 2); c.absarc(-l, 0, r, Math.PI / 2, Math.PI * 1.5); const g = new T.ExtrudeGeometry(c, { depth: .5, bevelEnabled: false, curveSegments: 14 }); g.rotateY(Math.PI / 2); g.translate(e - .25, f, 0); const G = new T.Group(); G.add(new T.Mesh(g, glueMat(T))); return G; }, slot);
  if (strip > 0) { const g = follow(k, 'closing-strip' + side, 'P12', T => { const o = new T.BoxGeometry(.5, 27.4, 70); const G = new T.Group(), m = new T.Mesh(o, glueMat(T)); m.position.set(e + s * .1, f, 0); G.add(m); return G; }, 1), m = g.children[0]; m.scale.z = Math.max(.001, strip); m.position.z = -35 * (1 - strip); }
}

/* the chair is lifted off the blocks, tipped onto its feet, turned round and lowered into the closing jig. Straight down at the end: the legs slide past the plates. */
const C = [185, 440, 0];
export function carried(k, p) {
  const T = k.poses.jig.q.constructor, X = k.poses.jig.p.constructor, A = k.poses.blocks, B = k.poses.jig; if (p <= 0) return A; if (p >= 1) return B;
  const tip = seg(p, .12, .5), yaw = seg(p, .3, .72), up = seg(p, 0, .34), down = seg(p, .72, 1), go = seg(p, .15, .7), r = Math.PI / 180;
  const q = new T().setFromAxisAngle(new X(0, 1, 0), 180 * yaw * r).multiply(new T().setFromAxisAngle(new X(0, 0, 1), 90 * tip * r)).multiply(A.q), c = new X(...C);
  const a = c.clone().applyQuaternion(A.q).add(A.p), b = c.clone().applyQuaternion(B.q).add(B.p), m = a.clone().lerp(b, go); m.y = lerp(lerp(a.y, b.y + 235, up), b.y, down);
  return { p: m.sub(c.applyQuaternion(q)), q };
}
/* the closing jig turned round, so that the back of the chair faces the viewer: a chair that lies on the blocks only has to be tipped onto its feet to stand like this */
export const behind = k => k.turned('jig', [0, 1, 0], 180);
/* from the blocks onto the feet and down into the jig 'behind', until the feet are 'rest' mm above the steps */
export function stood(k, p, rest = 0) {
  const T = k.poses.jig.q.constructor, X = k.poses.jig.p.constructor, A = k.poses.blocks, B = k.moved(behind(k), [0, rest, 0]); if (p <= 0) return A; if (p >= 1) return B;
  const tip = seg(p, .08, .62), up = seg(p, 0, .42), down = seg(p, .64, 1), go = seg(p, .1, .62), q = new T().setFromAxisAngle(new X(0, 0, 1), Math.PI / 2 * tip).multiply(A.q), c = new X(...C);
  const a = c.clone().applyQuaternion(A.q).add(A.p), b = c.clone().applyQuaternion(B.q).add(B.p), m = a.clone().lerp(b, go); m.y = lerp(lerp(a.y, b.y + 250, up), b.y, down);
  return { p: m.sub(c.applyQuaternion(q)), q };
}
/* the right frame while it is glued: flat on the table behind the blocks, inner face up. turnover: it is lifted, rolled over and brought above the rails, then lowered until 'gap' mm are open */
export const REST = -690;
export function turnover(k, p, gap) {
  const T = k.poses.jig.q.constructor, X = k.poses.jig.p.constructor, q0 = k.poses.boardR.q, q = new T().setFromAxisAngle(new X(1, 0, 0), Math.PI * seg(p, .05, .5)).multiply(q0), top = 485 + gap, y = lerp(lerp(15, 610, seg(p, 0, .42)), top, seg(p, .74, 1)), z = lerp(REST, 0, seg(p, .32, .82));
  return { p: new X(-400, y, z).sub(new X(370, 0, 0).applyQuaternion(q)), q };
}
/* positions of the four clamps, in the order in which they go on */
export const CLAMPS = [
  ['front', { a: [-33, 442, 176], b: [403, 442, 176], side: [0, 0, 1], reach: 60, small: false }],
  ['rear', { a: [-33, 442, -176], b: [403, 442, -176], side: [0, 0, -1], reach: 60, small: false }],
  ['middle', { a: [-33, 442, 0], b: [403, 442, 0], side: [0, -1, 0], reach: 60, small: false }],
  ['top', { a: [-15, 785, -185], b: [385, 785, -185], side: [0, 0, -1], reach: 60 }],
];
export function clamps(k, p) { CLAMPS.forEach(([key, o], i) => key === 'middle' ? middle(k, o, p(i)) : k.clamp('closing-' + key, o, p(i))); }
/* The middle clamp cannot come from below, the stretchers are in the way. It slides in from the right between stretcher and seat rail with its jaws lying flat, then turns them up. */
function middle(k, o, p) {
  if (p <= 0) return; const F = k.main, Q = F.q.constructor, X = F.p.constructor, slide = 1 - seg(p, 0, .5, E.out), flat = 1 - seg(p, .44, .7), m = new Q().setFromAxisAngle(new X(1, 0, 0), Math.PI / 2 * flat), c = new X(0, 382, 0), t = c.clone().sub(c.clone().applyQuaternion(m)).add(new X(520 * slide, -8 * Math.min(1, flat * 1.6), 0));
  const g = k.clamp('closing-middle', { ...o, P: { p: t.applyQuaternion(F.q).add(F.p), q: F.q.clone().multiply(m) } }, .5 + .5 * seg(p, .7, 1, E.linear)); k.made['closing-middle-fade'] ||= g; k.make('closing-middle-fade', null, seg(p, 0, .14, E.linear));
}
export function cauls(k, p) { if (p <= 0) return; const d = 70 * (1 - p); k.framed('caulL', Math.min(1, p * 3), [-d, 0, 0]); k.framed('caulR', Math.min(1, p * 3), [d, 0, 0]); }
export { LEFT, RIGHT, RAILS, SEAT, ALL, E, seg, lerp };
