/* Step 10: scrape, wipe, sand along the grain, seat top and underside, round the free edges, stop at the joint lines. The bare glued chair stands on the floor. */
import * as THREE from 'three';
import { ALL, lerp, mix, seg, E } from '../film.js';
const V = a => new THREE.Vector3(...a), DUST = 0xb98a52, SIGNAL = 0xd22a1e;
/* put a tool on the chair: point p in frame coordinates, x = its length, y = away from the wood */
export const put = (k, g, p, x, y) => { const v = V(y).normalize(), u = V(x); u.addScaledVector(v, -u.dot(v)).normalize(); g.position.copy(k.w(p)); g.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(u, v, u.clone().cross(v))).premultiply(k.main.q); return g; };
/* damp cloth, folded to a soft pad 124 x 92, bottom at the origin */
export const cloth = () => { const g = new THREE.SphereGeometry(1, 90, 44), P = g.attributes.position, f = v => Math.sign(v) * Math.abs(v) ** .62; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i), w = .5 * Math.sin(x * 5 + z * 7) + .35 * Math.sin(z * 11 - x * 4) + .25 * Math.sin(x * 14 + z * 3); P.setXYZ(i, f(x) * (60 + 5 * Math.sin(z * 7 + 1)) + 3 * Math.sin(z * 15), Math.max(0, f(y) * 10 + 10 + (y > 0 ? 5 * w * Math.min(1, y * 2) : 0)), f(z) * (44 + 5 * Math.sin(x * 8)) + 2.5 * Math.sin(x * 13)); } g.computeVertexNormals(); const o = new THREE.Group(); o.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x8fb0c2, roughness: .96 }))); return o; };
/* damp wood on the front rail, and two glue spots that stay pale; frame coordinates */
const damp = () => { const g = new THREE.Group(), m = () => new THREE.MeshStandardMaterial({ color: 0x5b3c1c, roughness: .3, transparent: true, opacity: .34, depthWrite: false }); for (const [y, z, h, d] of [[430, 200.3, 29, .3], [445.3, 185, .3, 29]]) { const o = new THREE.Mesh(new THREE.BoxGeometry(1, h, d), m()); o.position.set(0, y, z); o.noShadow = true; g.add(o); } g.matrixAutoUpdate = false; return g; };
const spots = () => { const g = new THREE.Group(); for (const [e, f, r, s] of [[24, 434, 4.2, 1.7], [29, 424, 2.2, 1.5], [88, 427, 3.2, 2.4]]) { const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r, .3, 24), new THREE.MeshStandardMaterial({ color: 0xf7ecc9, roughness: .25, transparent: true, opacity: .8, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 })); o.rotation.x = Math.PI / 2; o.scale.x = s; o.position.set(e, f, 200.6); o.noShadow = true; g.add(o); } g.matrixAutoUpdate = false; return g; };
/* painted strip, about 5 mm wide, round the front and rear edge of the seat, above and below (step 6). p = how far it is painted, from the left */
export function border(k, p = 1, a = 1) {
  const C = k.data.chair.params, L = C.seat_left, R = C.seat_right[1], lo = k.seatForm === 'even' ? R - (L[1] - L[0]) : C.seat_right[0], st = k.parts.P12.st, w = Math.max(.5, 338.8 * p), e = 15.6 + w / 2;
  const g = k.make('sa_border', () => { const G = new THREE.Group(), m = new THREE.MeshStandardMaterial({ roughness: .5, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); G.m = m; for (let i = 0; i < 4; i++) { const o = new THREE.Mesh(new THREE.BoxGeometry(1, .3, 5.3), m); o.noShadow = true; G.add(o); } G.matrixAutoUpdate = false; return G; }, p > 0 ? a : 0);
  if (!g.visible) return; g.matrix.copy(k.matrix(st.pose || k.main, st.off, st.spin)); g.matrixWorldNeedsUpdate = true; g.m.color.copy(k.hiddenSkins[0].material.color);
  g.children.forEach((o, i) => { const up = i < 2, y0 = up ? L[1] : L[0], y1 = up ? R : lo, s = (y1 - y0) / 340; o.position.set(e, y0 + (e - 15) * s + (up ? .1 : -.1), i % 2 ? -165.7 : 165.7); o.rotation.z = Math.atan(s); o.scale.x = w * Math.hypot(1, s); });
}
export const tri = x => { const u = ((x % 2) + 2) % 2; return u < 1 ? u : 2 - u; };       // 0..1..0

export default {
  beats: [
    { d: 4.2, li: 0, cap: 'Scrape off the dried glue at every joint', cam: [-30, 30, 460, [-142, 420, 172]] },
    { d: 3.4, li: 0, cap: 'Wipe with a damp cloth. Leftover glue shows as light spots', cam: [-18, 26, 660, [-66, 412, 180]] },
    { d: 4.8, li: 1, cap: 'Level tiny steps with P150 on a block, then P180 along the grain', cam: [-18, 18, 1100, [14, 330, 150]] },
    { d: 3.6, li: 1, cap: 'Sand the bare seat top to P180, but not through the painted strip', cam: [-30, 38, 980, [0, 432, 26]] },
    { d: 3.2, li: 1, cap: 'The underside gets P180 too', cam: [-82, -20, 960, [0, 408, 6]] },
    { d: 4.4, li: 2, cap: 'Round the free edges by about 1 mm, post ends too', cam: [8, 16, 960, [196, 640, -150]] },
    { d: 4.8, li: 2, cap: 'Stop at every joint line', cam: [-30, 32, 470, [-112, 420, 178]] },
  ],
  draw(k, b, t) {
    k.pose('lean'); k.show(ALL); k.skinTo(k.hiddenSkins.slice(0, 4), 1); border(k); /* the painted seat ends are covered by the side rails */
    const C = k.data.chair.params, [l0, l1] = C.seat_left, r1 = C.seat_right[1], r0 = k.seatForm === 'even' ? r1 - (l1 - l0) : C.seat_right[0], at = (a, z) => e => lerp(a, z, (e - 15) / 340), top = at(l1, r1), low = at(l0, r0), slope = [340, r1 - l1, 0], up = [l1 - r1, 340, 0], under = [340, r0 - l0, 0], down = [r0 - l0, -340, 0];
    const dust = (key, p, dir, a, o = {}) => k.cloud(key, 'dust', k.w(p), dir, a, t, { reach: 110, spread: .8, size: 13, color: DUST, ...o });
    /* 0 scraper: along the front over J01, then along the top over J08; its top edge leads */
    { const u = b(0, .14, .46), m = b(0, .46, .62), v = b(0, .62, .9), a = b(0, .02, .12) * (1 - b(0, .92, 1)), A = [lerp(82, -14, u), 430, 200.2 + 30 * (1 - b(0, .02, .14))], B = [-24, 445.2 + 30 * b(0, .9, 1), lerp(104, 196, v)], p = mix(A, B, m); p[2] += 45 * Math.sin(Math.PI * m); p[1] += 45 * Math.sin(Math.PI * m);
      put(k, k.prop('scraper', a), p, mix([0, 1, 0], [1, 0, 0], m), mix([-.3, 0, .95], [0, .95, .3], m)).scale.set(.63, .72, 1);
      const gone = (x, e0) => 1 - seg(x, e0, e0 + .1, E.linear); k.beads('J01', gone(u, .66)); k.beads('J08', gone(v, .68));
      dust('sa_d1', [14, 432, 201], [-.6, .2, 1], (1 - m) * seg(u, .68, .74), { reach: 60, color: 0xd9962a, size: 9 }); dust('sa_d2', [0, 446, 172], [-.6, .6, 1], seg(v, .68, .74) * (1 - b(0, .92, 1)), { reach: 60, color: 0xd9962a, size: 9 });
      k.label('sa_l0', 'dried glue', k.w([-52, 458, 180]), b(0, 0, .08) * (1 - b(0, .34, .44))); }
    /* 1 damp cloth over the front rail; the glue spots are sanded away in the next beat */
    { const u = b(1, .14, .72), e = lerp(-8, 218, u), a = b(1, .02, .14) * (1 - b(1, .8, .92)), lift = 50 * (1 - b(1, .02, .14)) + 60 * b(1, .8, .95), g = put(k, k.make('sa_cloth', cloth, a), [e, 440 + lift * .7, 195 + lift * .7], [1, .05 * Math.sin(t * 7), 0], [0, 1, 1]);
      g.scale.set(.75, .8, .82); const dry = b(1, .1, .2) * (1 - b(2, .02, .3)), D = k.make('sa_damp', damp, dry), w = Math.max(.5, e - 15); D.matrix.copy(k.matrix(k.main)); D.children.forEach(o => { o.scale.x = w; o.position.x = 15.2 + w / 2; });
      const s = b(1, .3, .5) * (1 - b(2, .16, .28)); k.make('sa_spots', spots, s).matrix.copy(k.matrix(k.main)); k.label('sa_l1', 'light spot = glue', k.w([48, 396, 204]), b(1, .55, .7) * (1 - b(2, .04, .16))); }
    /* 2 sanding block: P150 to and fro over the joint J01, then P180 along the front rail and down the right front leg */
    { const u = b(2, .1, .5, E.linear), m = b(2, .5, .62), v = b(2, .62, .92), a = b(2, .02, .09) * (1 - b(2, .94, 1)), n = seg(u, 0, .42, E.linear), A = [44 + 19 * Math.sin(n * Math.PI * 4) + 252 * seg(u, .5, 1), 430, 200.3], B = [370, lerp(452, 215, v), 200.3], p = mix(A, B, m); p[2] += 45 * (1 - b(2, .02, .1)) + 40 * Math.sin(Math.PI * m) + 45 * b(2, .93, 1);
      put(k, k.prop('sander', a, 'sa_s2'), p, mix([1, 0, 0], [0, 1, 0], m), [0, 0, 1]); const on = b(2, .1, .14) * (1 - b(2, .47, .5)) + b(2, .62, .65) * (1 - b(2, .9, .93)); dust('sa_d3', p, [0, -.5, 1], on, { reach: 150 });
      const fine = b(2, .28, .32); k.label('sa_p1', fine < .5 ? 'P150' : 'P180', k.w([p[0], p[1] + lerp(38, 0, m), p[2] + 40]), a * Math.abs(2 * fine - 1), 'soft');
      const l = b(2, .3, .36) * (1 - b(2, .48, .54)); k.arrow('sa_a1', k.w([110, 392, 203]), k.w([270, 392, 203]), l); const l2 = b(2, .6, .66) * (1 - b(2, .9, .96)); k.arrow('sa_a2', k.w([420, 400, 200]), k.w([420, 230, 200]), l2); k.label('sa_l2', 'along the grain', m < .5 ? k.w([190, 366, 203]) : k.w([436, 200, 200]), Math.max(l, l2)); }
    /* 3 seat top, along the grain, off the painted strip */
    { const v = b(3, .14, .92, E.linear), n = v * 4, i = Math.min(3, Math.floor(n)), q = seg(n - i, 0, .8), s = i % 2 ? 1 - q : q, z = lerp(124, -124, (i + (i < 3 ? seg(n - i, .72, 1) : 0)) / 3), e = lerp(74, 296, s), a = b(3, .04, .12) * (1 - b(3, .93, 1)), lift = 60 * (1 - b(3, .04, .13)) + 60 * b(3, .93, 1), p = [e, top(e) + .5 + lift, z];
      put(k, k.prop('sander', a, 'sa_s3'), p, slope, up); dust('sa_d4', p, [0, .2, 1], v > 0 && v < 1 ? 1 : 0, { reach: 120, spread: 1 });
      const l = b(3, .16, .28) * (1 - b(4, 0, .1)); const c = k.hiddenSkins[0].material.color, dark = .2126 * c.r + .7152 * c.g + .0722 * c.b < .07; /* the arrow must stand out from the paint chosen on the page */ k.arrow(dark ? 'sa_a3d' : 'sa_a3', k.w([218, top(218) - 62, 216]), k.w([218, top(218) + 1, 169]), l, dark ? SIGNAL : 0x1b1c1e); k.label('sa_l3', 'painted strip: stay off', k.w([218, top(218) - 74, 222]), l, 'bad'); }
    /* 4 the same from below */
    { const v = b(4, .3, .92, E.linear), n = v * 3, i = Math.min(2, Math.floor(n)), q = seg(n - i, 0, .8), s = i % 2 ? 1 - q : q, z = lerp(100, -100, (i + (i < 2 ? seg(n - i, .72, 1) : 0)) / 2), e = lerp(296, 74, s), a = b(4, .16, .28) * (1 - b(4, .93, 1)), o = 50 * (1 - b(4, .16, .3)) + 50 * b(4, .93, 1), p = [e, low(e) - .5 - o, z];
      put(k, k.prop('sander', a, 'sa_s6'), p, under, down); dust('sa_d7', p, [-.6, -1, 0], v > 0 && v < 1 ? 1 : 0, { reach: 120, spread: 1 }); }
    /* 5 free edges of the right rear post, then its end */
    { const u = b(5, .28, .66), m = b(5, .66, .74), v = b(5, .74, .94), a = b(5, .18, .27) * (1 - b(5, .95, 1)), r = .25 * Math.sin(t * 6), A = [384.6, lerp(575, 805, tri(u * 3)), -170.4], B = [384.6, 864.8, -185 + 5 * Math.sin(v * Math.PI * 5)], p = mix(A, B, m), o = 50 * (1 - b(5, .18, .28)) + 26 * Math.sin(Math.PI * m) + 50 * b(5, .93, 1), y = mix([.7 + r, 0, .7 - r], [.7 - r, .7 + r, 0], m); p[0] += o * y[0]; p[1] += o * y[1]; p[2] += o * y[2];
      put(k, k.prop('sander', a, 'sa_s4'), p, mix([0, 1, 0], [0, 0, 1], m), y); dust('sa_d5', p, [.5, -.4, 1], b(5, .28, .32) * (1 - b(5, .9, .93)), { reach: 120 }); }
    /* 6 stop at the joint line */
    { const u = b(6, .27, .54), n = b(6, .54, .64), a = b(6, .17, .26) * (1 - b(6, .69, .8)), o = 46 * (1 - b(6, .17, .27)) + 50 * b(6, .67, .8), e = lerp(190, 68.5, u) + 9 * n * (1 - b(6, .64, .66)) * Math.sin(n * Math.PI), r = .22 * Math.sin(t * 6) * (1 - n), p = [e, 444.7 + .7 * o, 199.7 + .7 * o];
      put(k, k.prop('sander', a, 'sa_s5'), p, [1, 0, 0], [0, .7 + r, .7 - r]); dust('sa_d6', p, [.2, -.3, 1], b(6, .27, .31) * (1 - n), { reach: 80, size: 9 });
      const l = b(6, .26, .38), g = b(6, .8, .91), w = lerp(3, 1, g), c = g > .5 ? 0x1f6b43 : SIGNAL, L = (key, x, y) => k.line(key, k.w(x), k.w(y), { w, color: c, alpha: l }); L('sa_j1', [15, 415, 200.4], [15, 445.4, 200.4]); L('sa_j2', [15, 445.4, 200.4], [15, 445.4, 170]); L('sa_j3', [-15, 445.4, 170], [15, 445.4, 170]); L('sa_j4', [-15.4, 415, 170], [-15.4, 445.4, 170]);
      k.label('sa_l5', 'joint line', k.w([15, 398, 204]), l * (1 - b(6, .76, .84)), 'bad'); k.label('sa_l6', 'fine closed line', k.w([15, 398, 204]), b(6, .84, .92), 'good'); }
  },
};
