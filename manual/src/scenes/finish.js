/* Step 11: try it on an offcut, raise the grain, paper in the gaps, two thin coats and a clear coat, paper out, wait. The colour is the one chosen on the page. */
import * as THREE from 'three';
import { ALL, WOOD, lerp, seg, E } from '../film.js';
import { border, cloth, put, tri } from './sand.js';
const X0 = -760, WAY = `\nvarying vec3 vWp;`;       // the offcut stands far to the left of the chair, so its paint never touches the chair
const std = (color, roughness = .8, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness, ...extra });
const at = (g, x, y, z) => { g.position.set(x, y, z); return g; };

/* offcut on a low stand, with the wood of the chair: it takes the paint from k.paint in the same way */
const offcut = (_, k) => { const src = k.parts.P11.material, m = new THREE.MeshStandardMaterial({ map: src.map, roughness: .74 }); m.onBeforeCompile = src.onBeforeCompile; m.customProgramCacheKey = src.customProgramCacheKey; const g = new THREE.BoxGeometry(260, 150, 18), U = g.attributes.uv; g.translate(0, 75, -9); for (let i = 0; i < U.count; i++) U.setY(i, U.getY(i) * 1.6); const o = new THREE.Mesh(g, m), G = new THREE.Group(); at(o, X0, 113.5, 60).rotation.x = -.21; G.add(o, ...[[90, 100, 60, 162, -11], [330, 112, 150, 56, 15]].map(([w, h, d, y, z]) => at(new THREE.Mesh(new THREE.BoxGeometry(w, h, d), std(0x64798a)), X0, y, z))); return G; };
/* paper strip in a seat gap, frame coordinates; the gap is 1.5 wide, the strip stands in the middle of it */
const strip = z => () => { const B = new THREE.BoxGeometry(168, 50, .5), o = new THREE.Mesh(B, std(0xf8f6ef, .9, { emissive: 0xffffff, emissiveIntensity: .1 })), l = new THREE.LineSegments(new THREE.EdgesGeometry(B), new THREE.LineBasicMaterial({ color: 0x2b2118, transparent: true })), g = new THREE.Group(); l.isEdge = true; o.add(l); at(o, 101.5, 432, z); g.add(o); g.matrixAutoUpdate = false; return g; };
const wet = () => { const g = new THREE.Group(); for (let i = 0; i < 2; i++) { const o = new THREE.Mesh(new THREE.BoxGeometry(1, .4, 168.3), std(0x5b3c1c, .35, { transparent: true, opacity: .3, depthWrite: false })); o.noShadow = true; g.add(o); } return g; };
/* a second skin on the whole chair. 'thin': wood that still shows through the first coat. 'clear': the sheen of the clear coat. Both change along a moving plane */
const skin = (kind, uni) => (_, k) => { const G = new THREE.Group(); G.matrixAutoUpdate = false; G.ids = WOOD; for (const id of WOOD) { let m;
    if (kind === 'thin') { m = new THREE.MeshStandardMaterial({ map: k.parts[id].material.map, roughness: .74, transparent: true, opacity: .42, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
      m.onBeforeCompile = s => { Object.assign(s.uniforms, uni); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + WAY).replace('#include <project_vertex>', '#include <project_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz * 1000.;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>' + WAY + ' uniform vec3 fDir; uniform float fEdge;').replace('#include <map_fragment>', 'vec4 rw = texture2D(map, vMapUv); diffuseColor.rgb *= rw.rgb * vec3(1., .885, .735); diffuseColor.a *= smoothstep(fEdge - 45., fEdge + 45., dot(vWp, fDir));'); }; m.customProgramCacheKey = () => 'thin'; }
    else m = new THREE.ShaderMaterial({ uniforms: uni, transparent: true, opacity: .99, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
      vertexShader: 'varying vec3 vWp, vN; void main() { vec4 w = modelMatrix * vec4(position, 1.); vWp = w.xyz; vN = mat3(modelMatrix) * normal; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: 'varying vec3 vWp, vN; uniform vec3 fDir; uniform float fEdge, fDim; void main() { vec3 n = normalize(vN), v = normalize(cameraPosition - vWp), r = reflect(-v, n); float f = pow(1. - max(dot(n, v), 0.), 3.), s = .055 * smoothstep(-.2, 1., r.y) + .2 * f * smoothstep(-.4, .6, r.y) + .35 * pow(max(dot(r, normalize(vec3(-1.4, 2.6, 1.8))), 0.), 14.); gl_FragColor = vec4(vec3(1., .99, .96) * s * fDim * (1. - smoothstep(fEdge - 45., fEdge + 45., dot(vWp * 1000., fDir))), 1.); }' });
    const o = new THREE.Mesh(k.parts[id].geometry, m); o.noShadow = true; o.renderOrder = kind === 'thin' ? 1 : 2; G.add(o); } return G; };
const uThin = { fDir: { value: new THREE.Vector3(0, 0, -1) }, fEdge: { value: 0 } }, uClear = { fDir: { value: new THREE.Vector3(-1, 0, 0) }, fEdge: { value: 0 }, fDim: { value: 1 } };
const wear = (k, key, kind, uni, a = 1) => { const g = k.make(key, skin(kind, uni), a); g.matrix.copy(k.matrix(k.main)); g.matrixWorldNeedsUpdate = true; g.children.forEach((o, i) => { o.geometry = k.parts[g.ids[i]].geometry; o.castShadow = false; }); };

/* air hose from the handle down to the floor and away; it follows the gun, so its shape is worked out anew for every picture */
const hoseMesh = () => { const o = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(new THREE.Vector3(), new THREE.Vector3(0, 1, 0)), 48, 5.5, 8), std(0x2a2c2f, .55)), G = new THREE.Group(); o.frustumCulled = false; G.add(o); return G; };
function hose(k, key, p, yaw, a) {
  const G = k.make(key, hoseMesh, a); if (!G.visible) return; const s = Math.sin(yaw), c = Math.cos(yaw), q = (out, y, side = 0) => new THREE.Vector3(p[0] + s * out + c * side, Math.max(6, y), p[2] + c * out - s * side), h = p[1] - 112;
  const g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([q(104, h), q(114, h - 40 - h * .06), q(150, h * .5), q(205, h * .1), q(290, 6, 14), q(420, 6, 40), q(900, 6, 90)], false, 'centripetal'), 48, 5.5, 8), o = G.children[0].geometry; for (const n of ['position', 'normal']) { o.attributes[n].array.set(g.attributes[n].array); o.attributes[n].needsUpdate = true; } }

export default {
  beats: [
    { d: 3.4, li: 0, cap: 'Try the whole sequence on an offcut of the same wood first', cam: [27, 18, 1080, [X0 - 34, 160, 130]] },
    { d: 3.8, li: 1, cap: 'Do not fill the grain. Dampen, let dry, take off the raised fibres', cam: [-26, 36, 980, [4, 424, 20]] },
    { d: 3.2, li: 2, cap: 'Slide a strip of paper into the gap in front of the seat and behind it', cam: [-24, 38, 760, [-36, 440, 50]] },
    { d: 3.8, li: 3, cap: 'Spray the whole chair in thin coats', cam: [34, 14, 2360, [-20, 392, 90]] },
    { d: 2.6, li: 3, cap: 'Sand lightly with P320 between coats', cam: [24, 32, 1080, [20, 440, 20]] },
    { d: 4.2, li: 3, cap: 'Next thin coat from the other sides. Repeat until it covers evenly', cam: [16, 17, 2420, [90, 395, 0]] },
    { d: 3.2, li: 3, cap: 'Finish with one thin clear satin coat', cam: [-34, 16, 2300, [10, 395, 90]] },
    { d: 2.8, li: 4, cap: 'Pull the paper out before the last coat is hard', cam: [-24, 38, 760, [-36, 444, 50]] },
    { d: 5.0, li: 5, cap: 'Let it harden as long as the paint maker says, about five days', cam: [-26, 13, 2250, [10, 402, 0]] },
  ],
  draw(k, b, t) {
    k.pose('lean'); k.show(ALL); k.skinTo(k.hiddenSkins.slice(0, 4), 1); border(k, 1, 1 - b(5, .3, .85)); const C = k.data.chair.params, top = e => lerp(C.seat_left[1], C.seat_right[1], (e - 15) / 340), slope = [340, C.seat_right[1] - C.seat_left[1], 0], up = [-slope[1], 340, 0], col = k.hiddenSkins[0].material.color, w = k.w([0, 0, 0]);
    /* spray gun: nozzle at p, turned by yaw about the vertical (0: sprays to the rear), mist from the same nozzle */
    const gun = (key, p, yaw, a, on, o = {}) => { const g = k.prop('spraygun', a, key); at(g, ...p); g.rotation.y = yaw; g.children[6].visible = false; hose(k, key + 'h', p, yaw, a); k.cloud(key + 'c', 'spray', p, [-Math.sin(yaw), 0, -Math.cos(yaw)], on, t, { n: 320, reach: 400, spread: .17, size: 34, color: col, ...o }); };
    /* 0 offcut */
    { const a = 1 - b(1, .02, .22), u = b(0, .2, .74, E.linear), x = lerp(X0 - 150, X0 - 12, u); if (b(3, 0, .05) === 0) k.paint(lerp(X0 - 190, X0, u), [1, 0, 0], 16); k.make('fi_off', offcut, a);
      const s = b(0, .02, .14) * (1 - b(0, .78, .9)); gun('fi_g0', [x, 190 + 46 * Math.cos(u * Math.PI * 7), 262 + 60 * (1 - b(0, .02, .16)) + 50 * b(0, .78, .92)], 0, s, b(0, .15, .2) * (1 - b(0, .74, .78)), { reach: 200, spread: .2, size: 16, n: 260 });
      const l = b(0, .8, .92) * (1 - b(1, 0, .1)); k.label('fi_l1', 'sprayed', [X0 - 66, 280, 26], l); k.label('fi_l2', 'bare wood', [X0 + 66, 280, 26], l, 'soft'); }
    /* 1 raise the grain on the seat top */
    { const a = b(1, .18, .26) * (1 - b(1, .55, .62)), n = b(1, .23, .56, E.linear) * 2, f = [seg(n, .04, .8), seg(n, 1.2, 1.96)], e = lerp(95, 275, f[0] - f[1]), z = lerp(84, -84, seg(n, .78, 1.22)), g = put(k, k.make('fi_cloth', cloth, a), [e, top(e) + .6 + 60 * (1 - b(1, .18, .26)) + 60 * b(1, .55, .62), z], slope, up); g.scale.set(1.35, 1.2, 1.4);
      const W = k.make('fi_wet', wet, 1 - b(1, .55, .7)); W.children.forEach((o, j) => { const p = f[j], L = 345 * p, c = j ? 354 - L * .491 : 16 + L * .491; o.visible = p > .01 && n > 0; put(k, o, [c, top(c) + .2, j ? -84.2 : 84.2], slope, up); o.scale.x = Math.max(1, L); });
      const s = b(1, .66, .72) * (1 - b(1, .95, 1)), v = b(1, .72, .96, E.linear), se = 185 - 105 * Math.cos(v * Math.PI * 3), p = [se, top(se) + .3 + 60 * (1 - b(1, .66, .72)) + 60 * b(1, .95, 1), lerp(105, -95, v)]; put(k, k.prop('sander', s, 'fi_s1'), p, slope, up); k.cloud('fi_d1', 'dust', k.w(p), [0, .2, 1], v > 0 && v < 1 ? 1 : 0, t, { reach: 120, spread: 1, size: 13, color: 0xb98a52 }); }
    /* 2 paper in, 7 paper out */
    { const c = b(3, .2, .85) * .55; [[169.25, .16, .52, .22, .52, 'fi_p1'], [-169.25, .4, .78, .46, .78, 'fi_p2']].forEach(([z, i0, i1, o0, o1, key]) => { const off = 74 * (1 - b(2, i0, i1)) + 84 * b(7, o0, o1), g = k.make(key, strip(z), b(2, .06, .2) * (1 - b(7, o1 + .06, o1 + .18))); g.matrix.copy(k.matrix(k.main, [0, off, 0])); g.children[0].material.color.set(0xf8f6ef).lerp(col, c); });
      k.arrow('fi_a1', k.w([206, 502, 176]), k.w([206, 460, 176]), b(2, .1, .2) * (1 - b(2, .5, .6))); k.arrow('fi_a2', k.w([206, 540, -176]), k.w([206, 498, -176]), b(2, .4, .5) * (1 - b(2, .78, .88)));
      k.label('fi_l3', 'paper strip', k.w([112, top(112) + 2, 128]), b(2, .5, .62) * (1 - b(3, 0, .08))); }
    /* 3 first coat from the front, left to right */
    const dip = (y, x) => w.x + x * Math.cos(k.theta) + y * Math.tan(k.theta);      // follows the lean of the posts
    { const u = b(3, .2, .88, E.linear), n = tri(u * 6), y = lerp(790, 130, n), x = lerp(-300, 330, u); if (b(3, 0, .05) > 0) k.paint(u > 0 ? lerp(-330, 380, u) : -1e6, [1, 0, 0], 50);
      gun('fi_g1', [x, y, 470 + 70 * (1 - b(3, .06, .22))], 0, b(3, .06, .18) * (1 - b(3, .9, .99)), b(3, .17, .22) * (1 - b(3, .86, .92))); }
    /* the first coat is thin: the wood still shows through until the second one */
    { const u = b(5, .2, .88, E.linear), z = lerp(290, -290, u); if (b(3) > 0 && u < 1) { uThin.fEdge.value = u > 0 ? lerp(-330, 330, u) : -1e6; wear(k, 'fi_thin', 'thin', uThin); }
      const f = lerp(38, 152, u) * Math.PI / 180, R = 510 + 70 * (1 - b(5, .06, .22)); gun('fi_g2', [20 + R * Math.sin(f), lerp(790, 130, tri(u * 6)), R * Math.cos(f)], f, b(5, .06, .18) * (1 - b(5, .9, .99)), b(5, .17, .22) * (1 - b(5, .86, .92)), { reach: 420 }); }      // round the right side to the rear
    /* 4 light sanding between the coats */
    { const a = b(4, .1, .2) * (1 - b(4, .92, 1)), v = b(4, .22, .92, E.linear), e = 185 - 105 * Math.cos(v * Math.PI * 4), p = [e, top(e) + .3 + 60 * (1 - b(4, .1, .22)) + 60 * b(4, .91, 1), lerp(110, -100, v)]; put(k, k.prop('sander', a, 'fi_s2'), p, slope, up); k.cloud('fi_d2', 'dust', k.w(p), [0, .2, 1], v > 0 && v < 1 ? 1 : 0, t, { reach: 120, spread: 1, size: 13, color: col });
      k.label('fi_l4', 'P320', k.w([p[0], p[1] + 62, p[2]]), a * (b(4) < 1 ? 1 : 0), 'soft'); }
    /* 6 clear coat from the front, right to left */
    { const u = b(6, .18, .86, E.linear); if (u > 0) { uClear.fEdge.value = u < 1 ? lerp(-380, 330, u) : 1e6; uClear.fDim.value = 1 - .85 * k.dark; wear(k, 'fi_clear', 'clear', uClear); }
      gun('fi_g3', [lerp(330, -300, u), lerp(790, 130, tri(u * 5)), 470 + 70 * (1 - b(6, .06, .2))], 0, b(6, .06, .17) * (1 - b(6, .88, .98)), b(6, .15, .2) * (1 - b(6, .84, .9)), { color: 0xffffff }); }
    /* 8 five days */
    { const x = b(8, .12, .93, E.linear) * 5, n = Math.floor(x + 1e-6); if (b(8) > 0) { k.night(n >= 5 ? 0 : .3 - .3 * Math.cos(x * Math.PI * 2)); uClear.fDim.value = 1 - .85 * k.dark; k.readout(n < 1 ? '' : n === 1 ? '1 day' : `${n} days`); } }
  },
};
