/* Step 3: everything together without glue. Close-ups at J12 (stretcher P10 into front leg P03, two tenons 5.90 in 6.00), then the left frame on the jig board, then the whole chair. */
import * as THREE from 'three';
import { LEFT, RIGHT, RAILS, SEAT, E, seg, lerp } from '../film.js';
const V = a => new THREE.Vector3(...a), basis = (a, b, c) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(a), V(b), V(c)));
const M = (color, roughness = .5, metalness = 0) => new THREE.MeshStandardMaterial({ color, roughness, metalness }), box = (w, h, d, m, x, y, z) => { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.set(x, y, z); return o; }, G = (...o) => { const g = new THREE.Group(); g.add(...o); return g; };
const plate = (pts, d, m) => { const s = new THREE.Shape(pts.map(p => new THREE.Vector2(...p))), g = new THREE.ExtrudeGeometry(s, { depth: d, bevelEnabled: false }); g.translate(0, 0, -d / 2); return new THREE.Mesh(g, m); };
/* a calliper with fine jaws: outside jaws to -Y (tips at y = -16), inside blades to +Y (tips at y = 66), beam along +X. Gap centred on the origin */
const fine = () => { const s = M(0xb4babd, .38, .18), dk = M(0x2a2c2f), jaw = q => plate([[0, -16], [q * 2.6, -16], [q * 2.8, 2], [q * 13, 22], [q * 13, 40], [0, 40]], 4, s), blade = q => plate([[0, 38], [q * -2.3, 38], [q * -2.3, 62], [0, 66]], 3, s);
  const f = G(jaw(-1), box(150, 13, 3.4, s, 62, 32, 0)), v = G(jaw(1), box(44, 22, 9, dk, 26, 32, 0), box(26, 12, 1, M(0xdfe6d8, .3), 28, 32, 4.8)), i0 = blade(-1), i1 = blade(1), g = G(f, v, i0, i1); g.gap = w => { f.position.x = i0.position.x = -w / 2; v.position.x = i1.position.x = w / 2; }; return g; };
const UPRIGHT = basis([0, 1, 0], [0, 0, -1], [-1, 0, 0]), OUT = 125;                                                              // calliper with its beam upright; how far the tenons stand off the mortise

/* pose of the left frame on its way from the board into the chair: up onto its feet, then half a turn about the vertical. Its lowest point stays clear of the floor */
const raise = (k, b, A, B, p) => { const X = V([1, 0, 0]), q = (ax, d) => new THREE.Quaternion().setFromAxisAngle(V(ax), d * Math.PI / 180), rise = b(6, .1, .36), turn = b(6, .22, .52), mid = V([0, 400, 0]), R = Q => [[X, 15], [V([0, 1, 0]), 400], [V([0, 0, 1]), 200]].reduce((s, [v, h]) => s + Math.abs(v.clone().applyQuaternion(Q).y) * h, 0), at = P => mid.clone().applyQuaternion(P.q).add(P.p);
  const Q = q([0, 0, 1], -k.theta * 180 / Math.PI * turn).multiply(q([0, 1, 0], 180 * turn)).multiply(q([0, 0, 1], 90 * rise)).multiply(A.q), a = at(A), c = at(B), m = a.clone().lerp(c, p); m.y = R(Q) + lerp(a.y - R(A.q), c.y - R(B.q), p) + 30 * Math.sin(Math.PI * p); return { p: m.sub(mid.applyQuaternion(Q)), q: Q }; };

export default {
  beats: [
    { d: 3.6, li: 0, cap: 'Check epoxy fit: loose tenon is 5.80 mm thick (H02/H03)', cam: [-60, 24, 400, [-121, 34, -92]] },
    { d: 3.4, li: 0, cap: 'Mortise is 6.00 mm wide: 0.20 mm nominal play (0.14 to 0.30 mm)', cam: [-54, 27, 430, [-121, 32, -124]] },
    { d: 3.6, li: 1, cap: 'Push each loose tenon pair in by hand with zero force (0.10 feeler slips, 0.35 blocked)', cam: [-44, 34, 560, [-112, 18, -92]] },
    { d: 3.6, li: 2, cap: 'Too tight: sand the flat cheeks evenly, never the rail shoulder', cam: [-58, 25, 350, [-121, 18, -56]] },
    { d: 3.6, li: 3, cap: 'Over 0.35 mm play: toughened epoxy fills up to 0.50 mm, or shim with ash veneer', cam: [-52, 33, 350, [-121, 20, -56]] },
    { d: 5.0, li: 4, cap: 'Lay each side frame on the jig board, clamp it lightly and measure', cam: [-26, 38, 1880, [-22, 20, 0]] },
    { d: 5.0, li: 4, cap: 'Then try the whole chair', cam: [-26, 17, 2400, [0, 410, 0]] },
    { d: 3.6, cap: 'A 0.10 mm feeler gauge must not go in at any shoulder', cam: [38, 19, 480, [-158, 436, 226]] },
  ],
  draw(k, b, t) {
    const low = k.moved('boardL', [0, -18, 0]), up = b(6, .1, .52), sheet = b(5) > 0;
    /* ---- the joint, close ---- */
    const pushed = b(2, .16, .5) * (1 - b(2, .66, .98)), open = OUT * (1 - pushed), T = z => -193 + z;                              // T: world z of the tenon tips
    if (b(6) <= 0) {
      k.pose(k.mixP(low, 'boardL', b(5, .06, .36), 34)); k.show(['P03', 'P10']); if (!sheet) k.off('P10', [0, 0, -open]);
      const y0 = 21, x0 = -127, c = k.make('fine', fine, b(0, .04, .16) * (1 - b(2, .1, .18))); c.quaternion.copy(UPRIGHT);
      const on = b(0, .2, .42), tight = b(0, .46, .66), off = b(1, .04, .26), into = b(1, .3, .5), wide = b(1, .54, .7), back = b(2, 0, .12);
      const w = back > 0 ? 6 - back * .8 : off > 0 ? lerp(lerp(5.8, 9, b(1, .02, .1)), lerp(5.1, 6, wide), b(1, .16, .28)) : lerp(9, 5.8, tight);
      const z = T(OUT) - 24 * (1 - on) - 24 * off - 21 * into + 21 * back; c.gap(w); c.position.set(x0, y0 + 46 * (1 - b(0, .06, .22)) + 60 * b(2, .06, .18), z);
      if (tight > 0 && b(1) <= .04) k.readout(`${w.toFixed(2)} mm`); else if (b(1) > 0 && wide > 0 && b(2) <= 0) k.readout(`${w.toFixed(2)} mm`);
      k.label('t', 'loose tenon 5.80', [-121, 40, T(OUT) + 48], b(1, .1, .22) * (1 - b(2, .08, .18))); k.label('m', 'mortise 6.00', [-186, 46, -186], b(1, .7, .82) * (1 - b(2, .08, .18))); k.label('thin', 'J01 and J07: 4.80 in 5.00', [-222, 0, -134], b(1, .78, .9) * (1 - b(2, .04, .14)), 'soft');
      /* in and out by hand */
      k.arrow('in', [-98, 38, open - 110], [-98, 38, open - 168], b(2, .06, .16) * (1 - b(2, .46, .54))); k.arrow('out', [-98, 38, -150 + open], [-98, 38, -70 + open], b(2, .6, .68) * (1 - b(2, .9, 1)));
      k.label('easy', 'light resistance is good', [-121, 62, -150], b(2, .46, .54) * (1 - b(2, .7, .78)), 'good');
      /* sand the flat side, away from the shoulder */
      const st = k.make('stick', () => G(box(96, 1, 15, M(0x8c4a32, .95), 0, .5, 0), box(96, 4, 15, M(0xc98f5a, .6), 0, 3, 0)), b(3, .03, .11) * (1 - b(3, .92, .99))), soft = x => (1 - Math.cos(Math.PI * x)) / 2, under = b(3, .43, .59, soft), aside = 76 * b(3, .36, .52, soft) * (1 - b(3, .57, .71, soft)), rub = Math.sin(b(3, .15, .36, E.linear) * 4 * Math.PI) + Math.sin(b(3, .7, .91, E.linear) * 4 * Math.PI);
      st.position.set(-121 - aside - 15 * rub, lerp(24.1, 5.85, under) + 34 * (1 - b(3, .05, .16)) + 14 * Math.sin(Math.PI * under), T(OUT) + 8.6); st.rotation.x = Math.PI * under;
      k.cloud('dust', 'dust', [-140, 22, T(OUT) + 8], [-1, .1, -.1], (b(3, .17, .23) * (1 - b(3, .34, .4)) + b(3, .72, .78) * (1 - b(3, .88, .94))) * .8, t, { n: 90, reach: 34, spread: .5, size: 2.2 });
      const sh = b(3, .2, .32) * (1 - b(3, .9, 1)), zS = T(OUT) + 22.6, q = [[-136, -.5], [-136, 31], [-104, 31], [-104, -.5]]; q.forEach(([x, y], i) => { const [u, v] = q[(i + 1) % 4]; k.line('sh' + i, [x, y, zS], [u, v, zS], { alpha: sh, w: 2.2, color: 0xd22a1e }); }); k.label('never', 'never the shoulder', [-136, -13, zS + 14], sh, 'bad');
      /* a strip of veneer on one flat side, trimmed to size */
      const gl = b(4, .06, .24), g = k.make('film', () => { const o = new THREE.Mesh(new THREE.BoxGeometry(1, .16, 22), new THREE.MeshStandardMaterial({ color: 0xe89a10, roughness: .14, emissive: 0x8a4a00, emissiveIntensity: .3 })); o.noShadow = true; return G(o); }, gl > 0 ? 1 - b(5, 0, .08) : 0); g.children[0].scale.x = Math.max(.02, 25 * gl); g.position.set(-133.5 + 12.5 * gl, 24.12, T(OUT) + 11.2);
      const lay = b(4, .24, .46), a4 = b(4, .2, .3) * (1 - b(5, 0, .08)), ash = () => M(0xf0dcb8, .75), y = 24.6 + 40 * (1 - lay), zv = T(OUT) + 11.4; k.make('veneer', () => G(box(26, .8, 22.6, ash(), 0, 0, 0)), a4).position.set(-120, y, zv);
      [[-1, .54], [1, .74]].forEach(([d, at], i) => { const cut = b(4, at + .1, at + .22), e = k.make('end' + i, () => G(box(8, .8, 22.6, ash(), 0, 0, 0)), a4 * (1 - b(4, at + .16, at + .24))); e.position.set(-120 + d * (17 + 7 * cut), y - 22 * cut * cut, zv); e.rotation.z = -d * .5 * cut; const kn = k.prop('scraper', b(4, at, at + .06) * (1 - b(4, at + .14, at + .22)), 'knife' + i); kn.scale.set(.18, .36, .7); kn.rotation.y = Math.PI / 2; kn.position.set(-120 + d * 13.4, 22 + 34 * (1 - b(4, at, at + .1) + b(4, at + .12, at + .22)), zv); });
      k.label('strip', 'ash veneer', [-121, 42, zv + 30], b(4, .4, .5) * (1 - b(4, .92, 1)));
    }
    /* ---- the left side frame on the jig board ---- */
    if (sheet) {
      const go = b(5, .06, .38, x => (1 - Math.cos(Math.PI * x)) / 2), rails = 90 * (1 - b(5, .4, .58)), leg = 110 * (1 - b(5, .54, .72)), gone = 1 - b(6, .05, .16);
      if (b(6) <= 0) { k.off('P10', [0, 0, lerp(-OUT, 90, go) - 90 + rails]); k.off('P03', [0, 0, lerp(0, 200, go) - 200 + rails + leg]); k.show(['P01', 'P08'], b(5, .27, .4)); k.off('P08', [0, 0, rails]); }
      k.board(b(5, .12, .26) * gone).traverse(o => { o.renderOrder = 2; }); const clamp = (f, reach) => ({ a: [0, f, -200], b: [0, f, 200], side: [1, 0, 0], reach, P: 'boardL' }); k.clamp('c1', clamp(280, 60), b(5, .68, .86) * (1 - b(6, 0, .12))); k.clamp('c2', clamp(430, 60), b(5, .73, .9) * (1 - b(6, 0, .12)));
      k.label('which', 'here the left frame', k.w([15, 640, -185], 'boardL'), b(5, .3, .38) * (1 - b(5, .6, .68)));
      const m = b(5, .86, .95) * (1 - b(6, 0, .08)), w = p => k.w(p, 'boardL'); k.dim('w', w([17, 120, -200]), w([17, 120, 200]), '400 mm', m, [1, 0, 0]);
      k.line('d1', w([16, 296, -169]), w([16, 414, 169]), { alpha: m, w: 1.3, color: 0xd22a1e }); k.line('d2', w([16, 414, -169]), w([16, 296, 169]), { alpha: m, w: 1.3, color: 0xd22a1e }); k.label('dg', 'diagonals equal', w([16, 610, 10]), m, 'good');
    }
    /* ---- the whole chair: left frame stands up, everything closes from left to right, then it settles on the floor ---- */
    if (b(6) > 0) {
      const shut = b(6, .56, .86), gap = 135 * (1 - shut), high = k.moved('lean', [0, 60 * (1 - b(6, .86, .99)), 0]); k.pose(high); k.show(LEFT); if (up < 1) k.set(LEFT, raise(k, b, k.poses.boardL, high, up));
      const a = b(6, .4, .54); k.show([...RIGHT, ...RAILS, ...SEAT], a); k.off(LEFT, [-gap * up, 0, 0]); k.off(RIGHT, [gap, 0, 0]);
      const dir = [[-1, 'l', 60], [1, 'r', 60]]; dir.forEach(([d, key, f]) => { const P = k.w([d < 0 ? 0 : 370, d < 0 ? 610 : 675, -185]), Q = k.w([d < 0 ? 100 : 270, d < 0 ? 610 : 675, -185]); k.arrow(key, P, Q, b(6, .52, .6) * (1 - b(6, .76, .86))); });
      /* the feeler gauge at the front left shoulder J01 */
      const f = k.prop('feeler', b(7, .22, .36)), R = k.poses.lean.q, X = V([0, 0, 1]), Y = V([1, 0, 0]).applyQuaternion(R), F = V([0, 1, 0]).applyQuaternion(R), try1 = b(7, .26, .5), hop = b(7, .6, .72) * (1 - b(7, .76, .88)), press = Math.sin(Math.PI * b(7, .5, .6)) + Math.sin(Math.PI * b(7, .88, 1));
      f.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, F)); f.position.copy(k.w([15, lerp(437, 423, b(7, .66, .84)), 200.4 + 55 * (1 - try1) + 14 * hop + .6 * press], 'lean')); k.label('no', '0.10 mm does not go in', k.w([92, 474, 200], 'lean'), b(7, .5, .62), 'good');
    }
  },
};
