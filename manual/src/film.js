/* Step films. Every scene is a pure function of time: draw(k, b, t) sets the whole picture from scratch, so films can be scrubbed.
   Units: millimetres. Two spaces: 'frame' (e across, f along the legs, z to the front; the chair is axis-aligned in it) and 'world' (X right, Y up, Z to the viewer).
   See scenes/README.md for how to write a scene. */
import * as THREE from 'three';
import { Stage, geometryOf, edgesOf, textures, seatTextures, reduced } from './viewer.js';
import { PROPS } from './props.js';
export const clamp01 = x => Math.max(0, Math.min(1, x)), lerp = (a, b, p) => a + (b - a) * p, mix = (a, b, p) => a.map((v, i) => lerp(v, b[i], p));
export const E = { linear: x => x, inOut: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2, out: x => 1 - (1 - x) ** 3, in: x => x ** 3, back: x => { const c = 1.35; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2; } };
export const seg = (x, a, z, e = E.inOut) => e(clamp01((x - a) / (z - a)));                     // progress of x between a and z
const D2R = Math.PI / 180, v3 = a => a.isVector3 ? a.clone() : new THREE.Vector3(...a), INK = 0x1b1c1e, SIGNAL = 0xd22a1e;
const basis = (e, f, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(v3(e), v3(f), v3(z)));
export const LEFT = ['P01', 'P03', 'P08', 'P10'], RIGHT = ['P02', 'P04', 'P09', 'P11'], RAILS = ['P05', 'P06', 'P07'], DOM = ['H01_D1', 'H01_D2', 'H01_D3', 'H01_D4', 'H01_D5', 'H01_D6'], SEAT = ['P12', ...DOM], WOOD = [...LEFT, ...RIGHT, ...RAILS, 'P12'], ALL = [...WOOD, ...DOM];
const list = x => Array.isArray(x) ? x : [x];
const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, meshCache = new Map();
function jigGeometry(key, m) { if (!meshCache.has(key)) { const q = new Int16Array(b64(m.v)), pos = new Float32Array(q.length); for (let i = 0; i < q.length; i++) pos[i] = q[i] / 32; let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b64(m.t)), 1)); g = g.toNonIndexed(); g.computeVertexNormals(); meshCache.set(key, g); } return meshCache.get(key); }

/* wood that turns into painted wood along a moving plane */
function woodMaterial(u, raw, paint, dark, seat) {
  const m = new THREE.MeshStandardMaterial({ map: raw, roughness: .74 }), own = { mapP: { value: paint }, uDark: { value: dark }, uTint: { value: new THREE.Vector3(...(seat ? [1.04, .87, .66] : [1, .885, .735])) } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u, own);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <project_vertex>', '#include <project_vertex>\nvWp = (modelMatrix * vec4(transformed, 1.)).xyz * 1000.;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp; uniform sampler2D mapP; uniform vec3 uPaint, uDir; uniform vec3 uTint; uniform float uEdge, uSoft, uDark, uRaw; float kP;')
      .replace('#include <map_fragment>', 'vec4 rw = texture2D(map, vMapUv); rw.rgb *= uDark * uTint; vec4 pn = texture2D(mapP, vMapUv); kP = (1. - uRaw) * (1. - smoothstep(uEdge - uSoft, uEdge + uSoft, dot(vWp, uDir))); diffuseColor.rgb *= mix(rw.rgb, pn.rgb * uPaint, kP);')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .46, kP);'); };
  m.customProgramCacheKey = () => 'wood'; m.own = own; return m; }
/* thin coloured skin on a part (paint on hidden faces, tape, glue): drawn only up to a cut position along one axis */
function skinMaterial(color, rough = .5) {
  const m = new THREE.MeshStandardMaterial({ color, roughness: rough, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), u = { uAx: { value: new THREE.Vector3(1, 0, 0) }, uCut: { value: 1e6 } };
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vLp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLp = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vLp; uniform vec3 uAx; uniform float uCut;').replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (dot(vLp, uAx) > uCut) discard;'); };
  m.customProgramCacheKey = () => 'skin'; m.u = u; return m; }
const box = (a, b) => { const g = new THREE.BoxGeometry(b[0] - a[0], b[1] - a[1], b[2] - a[2]); g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); return g; };
function setAlpha(o, a) { o.visible = a > .004; if (!o.visible) return; o.traverse(m => { if (!m.material) return; if (m.isEdge) { m.material.opacity = .34 * a; return; } for (const q of list(m.material)) { const base = q.baseOpacity ??= q.opacity, tr = a * base < .999; if (q.transparent !== tr) { q.transparent = tr; q.needsUpdate = true; } q.opacity = a * base; if (m.isMesh && !m.noShadow) m.renderOrder = tr ? 2 : 0; } if (m.isMesh) m.castShadow = a > .55 && !m.noShadow; }); }

const EDGE = new THREE.LineBasicMaterial({ color: 0x2b2118, transparent: true, opacity: .34 });
function edged(o, g) { const e = new THREE.LineSegments(g, EDGE.clone()); e.isEdge = true; o.add(e); o.edge = e; return o; }
function partAlpha(o, a) { if (o.edge) o.edge.material.opacity = .34 * a; o.visible = a > .004; if (!o.visible) return; const set = (m, v) => { const tr = v < .999; if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; } m.opacity = v; }; set(o.material, a); o.renderOrder = a < .999 ? 2 : 0; o.castShadow = a > .55; if (a < .999) o.traverse(q => { if (q !== o && q.isMesh && q.visible) set(q.material, Math.min(q.material.opacity, a)); }); }

export class Kit {
  constructor(film, data) {
    this.film = film; this.data = data; const st = film.stage, w = this.world = new THREE.Group(); w.scale.setScalar(.001); st.scene.add(w);
    this.H = data.chair.params.h; const t = data.chair.params.theta * D2R; this.theta = t;
    this.u = { uPaint: { value: new THREE.Color('#ab1519') }, uDir: { value: new THREE.Vector3(1, 0, 0) }, uEdge: { value: -1e6 }, uSoft: { value: 30 }, uRaw: { value: 0 } };
    const T = textures(), ST = seatTextures(data.chair.seatTex, () => { film.redraw(); }); this.parts = {}; this.seatForm = 'wedge';
    data.chair.parts.forEach((p, i) => {
      p.seed = i; const dom = p.id.startsWith('H01'), lt = !!p.loose, seat = p.id === 'P12' && ST;
      const o = new THREE.Mesh(geometryOf(p), (dom || lt) ? new THREE.MeshStandardMaterial({ map: T.natural[i % 3], color: dom ? 0xc98a56 : 0xe3c396, roughness: .7 }) : woodMaterial(this.u, seat ? ST.natural : T.natural[i % 3], seat ? ST.paint : T.paint[i % 3], seat ? .9 : [1, .955, 1.03, .98][i % 4], seat));
      o.receiveShadow = true; edged(o, edgesOf(p)); o.id_ = p.id; o.skins = [];
      if (lt) { o.noShadow = true; (this.looseByRail ||= {})[p.rail] = [...((this.looseByRail || {})[p.rail] || []), o]; }
      else { o.matrixAutoUpdate = false; w.add(o); this.parts[p.id] = o; }
    });
    // attach bench-glued loose twin tenons (H02..H07) directly to their rails so they move seamlessly in every step film
    for (const [rail, list_] of Object.entries(this.looseByRail || {})) for (const o of list_) if (this.parts[rail]) this.parts[rail].add(o);
    /* poses of the chair frame in the world */
    const q0 = new THREE.Quaternion(), X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], n = a => a.map(v => -v);
    const ay = data.chair.params.A ? data.chair.params.A[1] : 15 * Math.sin(t);
    this.poses = { lean: { p: v3([-251.6, ay, 0]), q: new THREE.Quaternion().setFromAxisAngle(v3(Z), -t) }, jig: { p: v3([-185, data.film.info.base, 0]), q: q0.clone() }, stand: { p: v3([-185, 0, 0]), q: q0.clone() },
      boardL: { p: v3([-400, 33, 0]), q: basis(Y, X, n(Z)) }, boardR: { p: v3([-400 - this.H, 403, 0]), q: basis(n(Y), X, Z) }, blocks: { p: v3([-400, 115, 0]), q: basis(Y, X, n(Z)) } };
    this.mat = { ply: new THREE.MeshStandardMaterial({ color: 0x64798a, roughness: .78 }), steel: new THREE.MeshStandardMaterial({ color: 0x3f4347, roughness: .42, metalness: .55 }), wax: new THREE.MeshStandardMaterial({ color: 0xc2452a, roughness: .35 }) };
    this.solid = {}; for (const [k, m] of Object.entries(data.film.meshes)) { const s = k[0] === 'S' && k[1] === '_'; const o = new THREE.Mesh(jigGeometry(k, m), s ? new THREE.MeshStandardMaterial({ color: 0xcfa878, roughness: .72 }) : (k.startsWith('G11') ? this.mat.wax : this.mat.ply).clone()); o.receiveShadow = true; if (!s || true) edged(o, new THREE.EdgesGeometry(o.geometry, 32)); this.solid[k] = o; }
    this.groups = {}; const grp = (k, ids) => { const g = new THREE.Group(); ids.forEach(i => { if (this.solid[i]) g.add(this.solid[i]); }); w.add(g); this.groups[k] = g; return g; };
    const bd = grp('board', ['G01', 'G02', 'G03', 'G04', 'G12']); bd.matrixAutoUpdate = false; bd.fixed = new THREE.Matrix4().makeBasis(v3(X), v3(n(Z)), v3(Y)).setPosition(-440, 0, 240);
    grp('closing', ['G05_A', 'G05_B', 'G06_A', 'G06_B']); grp('caulL', ['G07_L']); grp('caulR', ['G07_R']); grp('dummy_J01', ['G11_J01']); grp('dummy_J03', ['G11_J03']);
    const gg = grp('gauge', ['G09', 'G10']); gg.children.forEach(o => { o.rotation.x = -Math.PI / 2; });
    this.solid.S_leg && ['leg', 'rail', 'stub'].forEach(k => grp('s_' + k, ['S_' + k]));
    this.joints = Object.fromEntries(data.chair.joints.map(j => [j.id, j])); this.glueMesh = {}; this.beadMesh = {}; this.clamps = {}; this.props = {}; this.lines = {}; this.arrows = {}; this.tags = {}; this.made = {}; this.clouds = {};
    this.skins();
  }
  /* ---- fixed skins on the parts ---- */
  addSkin(part, name, geo, color, ax, from, to, rough) { const m = new THREE.Mesh(geo, skinMaterial(color, rough)); if (name === 'hidden') m.material.polygonOffset = false; m.noShadow = true; m.receiveShadow = true; m.material.u.uAx.value.set(...ax); m.from = from; m.to = to; m.visible = false; m.kind = name; this.parts[part].add(m); this.parts[part].skins.push(m); return m; }
  skins() {
    const T = this.data.chair.params, sl = T.seat_left, sr = T.seat_right, red = '#ab1519', zs = 170 - (T.gap || 3.5); this.hiddenSkins = [];
    const add = (...a) => this.hiddenSkins.push(this.addSkin(...a));
    add('P05', 'hidden', box([15.6, 415.6, 169.6], [354.4, 444.4, 170.05]), red, [1, 0, 0], 15, 356); add('P06', 'hidden', box([15.6, 415.6, -170.05], [354.4, 444.4, -169.6]), red, [1, 0, 0], 15, 356);
    this.seatSkin = z => { const s = new THREE.Shape(), lo = this.seatForm === 'even' ? sr[1] - (sl[1] - sl[0]) : sr[0]; s.moveTo(15.6, sl[0] + .8); s.lineTo(354.4, lo + .8); s.lineTo(354.4, sr[1] - .8); s.lineTo(15.6, sl[1] - .8); const g = new THREE.ExtrudeGeometry(s, { depth: .5, bevelEnabled: false }); g.translate(0, 0, z > 0 ? z - .4 : z - .1); return g; };
    this.endTapeGeo = (e, a, z) => { const right = e > 300, f0 = !right ? sl[0] : this.seatForm === 'even' ? sr[1] - (sl[1] - sl[0]) : sr[0], f1 = right ? sr[1] : sl[1]; return box([e, f0 + .4, a], [e + 1, f1 - .4, z]); };
    // Version 3: pre-paint ONLY front/rear gap edges of P12 and inner faces of P05/P06 (leave BOTH seat ends 100% BARE before assembly)
    this.seatSkins = [zs, -zs].map(z => { const m = this.addSkin('P12', 'hidden', this.seatSkin(z), red, [1, 0, 0], 15, 356); m.zs = z; this.hiddenSkins.push(m); return m; });
    const tape = '#3d79a8'; this.tapeSkins = []; const tp = (...a) => this.tapeSkins.push(this.addSkin(...a));
    // mask both ENTIRE seat ends during gap pre-painting, updating height dynamically when seatForm switches to 'even'
    for (const e of [14.2, 354.8]) { const m = this.addSkin('P12', 'tape', this.endTapeGeo(e, -zs + 1, zs - 1), tape, [0, 0, 1], -zs, zs, .85); m.endTape = [e, -zs + 1, zs - 1]; this.tapeSkins.push(m); }
    const slope = (sr[1] - sl[1]) / 340; for (const s of [1, -1]) { const g = box([15, 0, 0], [355, .7, 34]); const P = g.attributes.position; for (let i = 0; i < P.count; i++) { P.setY(i, P.getY(i) + sl[1] + (P.getX(i) - 15) * slope - .1); P.setZ(i, s > 0 ? (zs - 5) - P.getZ(i) : -(zs - 5) + P.getZ(i)); } if (s > 0) { const ix = g.index.array; for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 1]] = [ix[i + 1], ix[i]]; } g.computeVertexNormals(); tp('P12', 'tape', g, tape, [1, 0, 0], 15, 356, .85); }
    for (const p of ['P05', 'P06']) { const z0 = p === 'P05' ? 171 : -199; tp(p, 'tape', box([-9, 416, z0 + 2], [15.3, 444, z0 + 26]), tape, [1, 0, 0], -10, 400, .85); tp(p, 'tape', box([354.7, 416, z0 + 2], [379, 444, z0 + 26]), tape, [1, 0, 0], -10, 400, .85); }
    this.waxSkins = []; for (const d of this.data.chair.dominos) { if (d.glued) continue; const s = d.into_seat, a = d.e_face, m = this.addSkin('H01_' + d.id, 'wax', box(s > 0 ? [a - 15.3, d.f - 4.3, d.z - 11.3] : [a - .2, d.f - 4.3, d.z - 11.3], s > 0 ? [a + .2, d.f + 4.3, d.z + 11.3] : [a + 15.3, d.f + 4.3, d.z + 11.3]), '#f4efe0', [0, 0, 1], -200, 200, .18); m.material.baseOpacity = .72; this.waxSkins.push(m); }
  }
  /* ---- frame loop ---- */
  begin() {
    for (const o of Object.values(this.parts)) { o.st = { pose: null, off: null, spin: null, a: 0, hi: 0 }; o.skins.forEach(s => { s.visible = false; }); }
    for (const g of [...Object.values(this.groups), ...Object.values(this.clamps), ...Object.values(this.props), ...Object.values(this.made), ...Object.values(this.lines), ...Object.values(this.arrows), ...Object.values(this.clouds)]) g.visible = false;
    for (const g of Object.values(this.glueMesh)) g.visible = false; for (const g of Object.values(this.beadMesh)) g.visible = false;
    for (const e of Object.values(this.tags)) e.on = false; this.main = this.poses.lean; this.u.uEdge.value = -1e6; this.read = ''; this.dark = 0; this.shake = 0;
  }
  end() {
    for (const o of Object.values(this.parts)) { const s = o.st; partAlpha(o, s.a); if (!o.visible) continue; o.matrix.copy(this.matrix(s.pose || this.main, s.off, s.spin)); o.matrixWorldNeedsUpdate = true; const m = o.material; m.emissive.setHex(SIGNAL); m.emissiveIntensity = s.hi * .42; }
    const cam = this.film.stage.cam.position.clone().multiplyScalar(1000);
    for (const l of Object.values(this.lines)) if (l.visible) this.drawLine(l, cam); for (const a of Object.values(this.arrows)) if (a.visible) this.drawArrow(a, cam);
    this.film.night(this.dark); this.film.readout(this.read);
  }
  matrix(P, off, spin) { const m = new THREE.Matrix4().compose(P.p, P.q, new THREE.Vector3(1, 1, 1)); if (off) m.multiply(new THREE.Matrix4().makeTranslation(...off)); if (spin) { const c = v3(spin.at); m.multiply(new THREE.Matrix4().makeTranslation(c)).multiply(new THREE.Matrix4().makeRotationFromQuaternion(spin.q)).multiply(new THREE.Matrix4().makeTranslation(c.negate())); } return m; }
  /* ---- poses ---- */
  P(x) { return typeof x === 'string' ? this.poses[x] : x; }
  mixP(a, b, p, lift = 0) { a = this.P(a); b = this.P(b); const r = { p: a.p.clone().lerp(b.p, p), q: a.q.clone().slerp(b.q, p) }; r.p.y += Math.sin(Math.PI * p) * lift; return r; }
  moved(a, [x, y, z]) { a = this.P(a); return { p: a.p.clone().add(v3([x, y, z])), q: a.q.clone() }; }
  turned(a, axis, deg, at = [0, 0, 0]) { a = this.P(a); const q = new THREE.Quaternion().setFromAxisAngle(v3(axis).normalize(), deg * D2R), c = v3(at); return { p: a.p.clone().sub(c).applyQuaternion(q).add(c), q: q.multiply(a.q) }; }      // turn a pose about a world axis through a world point
  pose(P) { this.main = this.P(P); }
  /* ---- parts ---- */
  show(ids, a = 1) { for (const i of list(ids)) this.parts[i].st.a = a; }
  set(ids, P) { for (const i of list(ids)) this.parts[i].st.pose = this.P(P); }
  off(ids, v) { for (const i of list(ids)) { const s = this.parts[i].st; s.off = s.off ? s.off.map((q, k) => q + v[k]) : [...v]; } }
  spin(ids, axis, deg, at) { for (const i of list(ids)) { const o = this.parts[i]; o.st.spin = { q: new THREE.Quaternion().setFromAxisAngle(v3(axis).normalize(), deg * D2R), at: at || this.mid(i) }; } }
  hi(ids, a = 1) { for (const i of list(ids)) this.parts[i].st.hi = a; }
  mid(id) { const g = this.parts[id].geometry; g.boundingBox || g.computeBoundingBox(); return g.boundingBox.getCenter(new THREE.Vector3()).toArray(); }
  at(id, pt) { const s = this.parts[id].st; return v3(pt || this.mid(id)).applyMatrix4(this.matrix(s.pose || this.main, s.off, s.spin)); }     // world point of a frame point carried by a part
  w(pt, P) { return v3(pt).applyMatrix4(this.matrix(this.P(P) || this.main)); }                                                             // world point of a frame point in a pose
  /* ---- finish ---- */
  paint(edge = 1e6, dir = [1, 0, 0], soft = 30) { this.u.uEdge.value = edge; this.u.uDir.value.set(...dir); this.u.uSoft.value = soft; }
  skinTo(list_, p, a = 1) { for (const s of list_) { s.visible = p > 0; if (!s.visible) continue; s.material.u.uCut.value = lerp(s.from, s.to, p); setAlpha(s, a); s.castShadow = false; } }
  hidden(p = 1) { this.skinTo(this.hiddenSkins, p); }
  tape(p = 1) { this.skinTo(this.tapeSkins, p); }
  wax(p = 1) { this.skinTo(this.waxSkins, p); }
  /* ---- glue: wet film on the tenons, shoulders and round the mortise mouths; beads that come out when the clamp pulls ---- */
  glue(ids, a = 1, where = 'both') { for (const id of list(ids)) { const g = this.glueMesh[id] || this.makeGlue(id); g.tenon.visible = g.mouth.visible = false; g.visible = true; if (where !== 'mortise') setAlpha(g.tenon, a); if (where !== 'tenon') setAlpha(g.mouth, a); g.tenon.traverse(o => { o.castShadow = false; }); } }
  makeGlue(id) { const j = this.joints[id], mat = () => { const m = new THREE.MeshStandardMaterial({ color: 0xe89a10, roughness: .14, emissive: 0x8a4a00, emissiveIntensity: .3, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3 }); m.baseOpacity = .9; return m; }, tenon = new THREE.Group(), mouth = new THREE.Group(), g = { tenon, mouth, set visible(v) { if (!v) { tenon.visible = mouth.visible = false; } } };
    const m1 = mat(), m2 = mat(), k = j.dir === 'e' ? 0 : 2, o = 2 - k, x = j.side < 0 ? j.tenons[0][k][1] : j.tenons[0][k][0];
    for (const t of j.tenons) { const a = t.map(r => r[0] - .25), b = t.map(r => r[1] + .25); if (j.side < 0) b[k] = x; else a[k] = x; tenon.add(new THREE.Mesh(box(a, b), m1)); }
    const M = j.tenons, sh = [[0, 0, 0], [0, 0, 0]], lo = j.tenons[0][1][0] - j.LO; sh[0][1] = lo + 1; sh[1][1] = lo + 29; const c = Math.round((M[0][o][0] + M[1][o][1]) / 2 / 185) ; const mid = (k === 0 ? (M[0][2][0] > 0 ? 185 : -185) : (M[0][0][0] > 180 ? 370 : 0)); sh[0][o] = mid - 14; sh[1][o] = mid + 14; sh[0][k] = x - .25; sh[1][k] = x + .25; const s = new THREE.Mesh(box(...sh), m1); tenon.add(s);
    for (const t of j.mortises) { const w = 1.3, d = .35, a0 = t.map(r => r[0]), b0 = t.map(r => r[1]); a0[k] = x - d; b0[k] = x + d; for (const [ax, sd] of [[o, 0], [o, 1], [1, 0], [1, 1]]) { const a = [...a0], b = [...b0]; if (ax === o) { a[1] -= w; b[1] += w; } if (sd) { a[ax] = b0[ax]; b[ax] = b0[ax] + w; } else { b[ax] = a0[ax]; a[ax] = a0[ax] - w; } mouth.add(new THREE.Mesh(box(a, b), m2)); } const f = [...a0], h = [...b0]; f[k] = x - .1; h[k] = x + .1; mouth.add(new THREE.Mesh(box(f, h), m2)); }
    this.parts[j.rail].add(tenon); this.parts[j.post].add(mouth); return (this.glueMesh[id] = g); }
  beads(ids, a = 1) { for (const id of list(ids)) { const j = this.joints[id]; let m = this.beadMesh[id]; if (!m) { const k = j.dir === 'e' ? 0 : 2, o = 2 - k, x = j.side < 0 ? j.tenons[0][k][1] : j.tenons[0][k][0], lo = j.tenons[0][1][0] - j.LO, mid = k === 0 ? (j.tenons[0][2][0] > 0 ? 185 : -185) : (j.tenons[0][0][0] > 180 ? 370 : 0), pts = []; let s = 7 + parseInt(id.slice(1), 10) * 31; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 44; i++) { const e = i % 4, q = -13 + 26 * r(), p = [0, 0, 0]; p[k] = x + (j.side < 0 ? 1 : -1) * .5; p[o] = mid + (e === 0 ? 15 : e === 1 ? -15 : q); p[1] = lo + 15 + (e === 2 ? 15 : e === 3 ? -15 : q); pts.push([p, .7 + r() * 1.5]); }
        m = new THREE.InstancedMesh(new THREE.SphereGeometry(1, 10, 8), new THREE.MeshStandardMaterial({ color: 0xe89a10, roughness: .13, emissive: 0x8a4a00, emissiveIntensity: .3 }), pts.length); m.pts = pts; m.noShadow = true; m.frustumCulled = false; this.parts[j.rail].add(m); this.beadMesh[id] = m; }
      m.visible = a > .01; const q = new THREE.Matrix4(); m.pts.forEach(([p, r], i) => { const z = Math.max(.001, r * a); q.makeScale(z, z, z).setPosition(...p); m.setMatrixAt(i, q); }); m.instanceMatrix.needsUpdate = true; } }
  /* ---- jigs ---- */
  board(a = 1, dy = 0) { const g = this.groups.board; setAlpha(g, a); g.matrix.copy(g.fixed); g.matrix.elements[13] += dy; g.matrixWorldNeedsUpdate = true; return g; }
  framed(name, a = 1, off = [0, 0, 0], P) { const g = this.groups[name]; setAlpha(g, a); g.matrixAutoUpdate = false; g.matrix.copy(this.matrix(this.P(P) || this.main, off)); g.matrixWorldNeedsUpdate = true; return g; }      // jig that belongs to the frame: closing, caulL, caulR, dummy_J01, dummy_J03, s_leg, s_rail, s_stub
  gauge(a = 1, dx = 0) { const g = this.groups.gauge, t = this.theta, P = this.poses.lean; setAlpha(g, a); g.position.set(P.p.x + 385 * Math.cos(t) + this.H * Math.sin(t) + dx, 0, 170); return g; }
  /* bar clamp in frame coordinates. a, b: outer faces of the work; side: direction in which the bar sits; p 0 = away, .5 = in place and open, 1 = tight */
  clamp(key, { a, b, side, reach = 60, small = true, P }, p) {
    key += [v3(b).sub(v3(a)).length().toFixed(0), reach, small].join(); let g = this.clamps[key]; if (!g) { g = new THREE.Group(); g.matrixAutoUpdate = false; const steel = this.mat.steel.clone(), dark = new THREE.MeshStandardMaterial({ color: 0x26282b, roughness: .5 }), grip = new THREE.MeshStandardMaterial({ color: 0xc23a22, roughness: .55 }), ply = this.mat.ply.clone(), M = (w, h, d, m, x = 0, y = 0, z = 0) => { const q = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); q.position.set(x, y, z); q.receiveShadow = true; return q; };
      const L = v3(b).sub(v3(a)).length(), k = small ? 18 : 0, R = reach; g.L = L; g.bar = M(L + 2 * k + 150, 10, 18, steel, 40, R, 0); g.fix = new THREE.Group(); g.mov = new THREE.Group();        // local: x along the pull, y towards the bar, z across
      for (const [h, s] of [[g.fix, -1], [g.mov, 1]]) { if (k) h.add(M(18, 30, 80, ply, s * 9)); h.add(M(8, 26, 26, dark, s * (k + 4)), M(16, R + 24, 20, steel, s * (k + 16), (R - 8) / 2)); g.add(h); } const sc = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 60, 12), dark); sc.rotation.z = Math.PI / 2; sc.position.set(k + 48, 0, 0); const hd = new THREE.Mesh(new THREE.CylinderGeometry(13, 13, 70, 8), grip); hd.rotation.z = Math.PI / 2; hd.position.set(k + 108, 0, 0); g.mov.add(sc, hd); g.hd = hd; g.add(g.bar); this.world.add(g); this.clamps[key] = g; }
    const go = seg(p, 0, .5, E.out), ti = seg(p, .5, 1), d = v3(b).sub(v3(a)).normalize(), y = v3(side).normalize(), z = new THREE.Vector3().crossVectors(d, y); setAlpha(g, seg(p, 0, .25, E.linear)); if (!g.visible) return g;
    const gap = lerp(34, 0, ti); g.fix.position.x = -g.L / 2 - gap * .6; g.mov.position.x = g.L / 2 + gap; g.bar.position.x = 40 - gap * .6; g.hd.rotation.x = ti * 9; const m = v3(a).add(v3(b)).multiplyScalar(.5).addScaledVector(y, lerp(170, 0, go)), F = this.matrix(this.P(P) || this.main); g.matrix.copy(F).multiply(new THREE.Matrix4().makeBasis(d, y, z).setPosition(m)); g.matrixWorldNeedsUpdate = true; return g; }
  /* ---- props, in world millimetres ---- */
  prop(name, a = 1, key = name) { let g = this.props[key]; if (!g) { g = PROPS[name](this.mat); g.traverse(o => { if (o.isMesh) { o.receiveShadow = !o.noReceive; o.material = Array.isArray(o.material) ? o.material.map(m => m.clone()) : o.material.clone(); } }); this.world.add(g); this.props[key] = g; } g.position.set(0, 0, 0); g.rotation.set(0, 0, 0); g.scale.setScalar(1); setAlpha(g, a); return g; }
  make(key, build, a = 1) { let g = this.made[key]; if (!g) { g = build(THREE, this); this.world.add(g); this.made[key] = g; g.traverse(o => { if (o.isMesh) o.receiveShadow = true; }); } setAlpha(g, a); return g; }      // your own object, built once
  /* ---- notes in the picture ---- */
  label(key, text, pos, a = 1, cls = '') { const e = this.tags[key] ||= this.film.tag(); e.on = a > .02; e.a = a; e.pos = v3(pos); if (e.text !== text) { e.el.textContent = e.text = text; } if (e.cls !== cls) { e.el.className = 'tag ' + cls; e.cls = cls; } }
  line(key, a, b, { w = 1, color = INK, alpha = 1 } = {}) { let l = this.lines[key]; if (!l) { l = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 8), new THREE.MeshBasicMaterial({ color, toneMapped: false })); l.noShadow = true; l.renderOrder = 5; this.world.add(l); this.lines[key] = l; } l.material.color.setHex(color); setAlpha(l, alpha); l.castShadow = false; l.A = v3(a); l.B = v3(b); l.w = w; }
  drawLine(l, cam) { const c = l.A.clone().add(l.B).multiplyScalar(.5), d = l.B.clone().sub(l.A), n = d.length() || 1e-3, r = Math.max(.25, cam.distanceTo(c) * .00085 * l.w); l.position.copy(c); l.scale.set(r, n, r); l.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.divideScalar(n)); }
  dim(key, a, b, text, alpha = 1, tick = [0, 1, 0], color = INK) { a = v3(a); b = v3(b); const t = v3(tick).normalize().multiplyScalar(9); this.line(key + '-', a, b, { alpha, color, w: 1.15 }); this.line(key + '<', a.clone().sub(t), a.clone().add(t), { alpha, color, w: 1.15 }); this.line(key + '>', b.clone().sub(t), b.clone().add(t), { alpha, color, w: 1.15 }); if (text) this.label(key, text, a.clone().add(b).multiplyScalar(.5), alpha, 'dim'); }
  arrow(key, from, to, a = 1, color = SIGNAL) { let g = this.arrows[key]; if (!g) { g = new THREE.Group(); const m = new THREE.MeshBasicMaterial({ color, toneMapped: false }); g.s = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 12), m); g.c = new THREE.Mesh(new THREE.ConeGeometry(1, 1, 18), m); g.s.noShadow = g.c.noShadow = true; g.add(g.s, g.c); this.world.add(g); this.arrows[key] = g; } setAlpha(g, a); g.A = v3(from); g.B = v3(to); }
  drawArrow(g, cam) { const d = g.B.clone().sub(g.A), n = d.length() || 1, r = cam.distanceTo(g.B) * .0022, h = Math.min(n * .6, r * 7); d.divideScalar(n); g.position.set(0, 0, 0); g.s.position.copy(g.A).addScaledVector(d, (n - h) / 2); g.s.scale.set(r, n - h, r); g.c.position.copy(g.B).addScaledVector(d, -h / 2); g.c.scale.set(r * 2.7, h, r * 2.7); const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d); g.s.quaternion.copy(q); g.c.quaternion.copy(q); }
  readout(text) { this.read = text; }                          // one large figure in the corner of the stage
  night(p) { this.dark = p; }                                  // 0 day, 1 night
  /* particles flying from a point: kind 'dust' falls, 'spray' flies along dir and spreads */
  cloud(key, kind, from, dir, amount, t, { n = 150, reach = 120, spread = .35, color = 0xd9bf98, size = 5 } = {}) { let c = this.clouds[key]; if (!c) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const cv = document.createElement('canvas'); cv.width = cv.height = 32; const x = cv.getContext('2d'), gr = x.createRadialGradient(16, 16, 0, 16, 16, 16); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 32, 32); c = new THREE.Points(g, new THREE.PointsMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false })); c.frustumCulled = false; let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; c.r = Array.from({ length: n }, () => [r(), r() * 2 - 1, r() * 2 - 1, .5 + r() * .5]); this.world.add(c); this.clouds[key] = c; }
    c.visible = amount > .02; if (!c.visible) return; c.material.color.set(color); c.material.size = size * .001; c.material.opacity = amount * (kind === 'spray' ? .5 : .75); const d = v3(dir).normalize(), u = Math.abs(d.y) > .9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0).cross(d).normalize(), v = new THREE.Vector3().crossVectors(d, u), P = c.geometry.attributes.position, o = v3(from);
    c.r.forEach(([a, b, e, f], i) => { const q = (a + t * (kind === 'spray' ? 2.6 : .9) * f) % 1, l = q * reach; const x = o.clone().addScaledVector(d, l).addScaledVector(u, b * l * spread).addScaledVector(v, e * l * spread); if (kind !== 'spray') x.y -= q * q * 60; P.setXYZ(i, x.x, x.y, x.z); }); P.needsUpdate = true; }
  /* ---- options chosen on the page ---- */
  colour(fin) { this.fin = fin; const c = fin[0] === '#' ? fin : fin === 'black' ? '#222326' : '#d9bf98'; this.u.uPaint.value.set(fin === 'natural' ? '#ffffff' : c); this.u.uRaw.value = fin === 'natural' ? 1 : 0; this.hiddenSkins.forEach(s => s.material.color.set(c)); this.film.redraw(); }
  seat(form) { if (form === this.seatForm) return; this.seatForm = form; const C = this.data.chair, base = C.parts.find(p => p.id === 'P12'); const src = form === 'even' ? { ...C.altSeat, seed: base.seed, key: 'P12E' } : base; this.parts.P12.geometry = geometryOf(src); this.parts.P12.edge.geometry = edgesOf(src); this.seatSkins.forEach(s => { s.geometry.dispose(); s.geometry = this.seatSkin(s.zs); }); this.tapeSkins.forEach(s => { if (s.endTape) { s.geometry.dispose(); s.geometry = this.endTapeGeo(...s.endTape); } }); this.film.redraw(); }
}

/* player: one stage, one scene at a time */
export class Film {
  constructor(el, data, { scenes, onbeat, onend, ontick, loop = false } = {}) {
    this.el = el; this.scenes = scenes; this.cb = { onbeat, onend, ontick }; this.loopAll = loop; this.t = 0; this.playing = false; this.auto = true; this.beat = -1;
    this.stage = new Stage(el, { fov: 26, fit: 1.15 }); this.nightEl = document.createElement('i'); this.nightEl.className = 'night'; el.prepend(this.nightEl); this.tagBox = document.createElement('div'); this.tagBox.className = 'tags'; this.tagBox.setAttribute('aria-hidden', 'true'); el.append(this.tagBox); this.readEl = document.createElement('div'); this.readEl.className = 'readout'; el.append(this.readEl);
    this.kit = new Kit(this, data); this.lights = this.stage.scene.children.filter(o => o.isLight).map(o => [o, o.intensity]); this.stage.c.minDistance = .12; this.stage.r.toneMappingExposure = 1.0; this.stage.c.addEventListener('start', () => { this.auto = false; el.classList.add('free'); }); this.stage.c.addEventListener('change', () => this.placeTags());
    this.last = 0; this.stage.hooks.push(() => { const now = performance.now(), dt = Math.min(.05, (now - this.last) / 1000); this.last = now; if (this.playing) this.seek(this.t + dt, true); }); this.stage.onsize = () => this.redraw(); this.stage.onlost = on => { if (on) this.pause(); document.documentElement.classList.toggle('nofilm', on); };
  }
  tag() { const el = document.createElement('span'); el.className = 'tag'; this.tagBox.append(el); return { el }; }
  load(id, { play = true, at = 0 } = {}) { const s = this.scenes[id]; if (!s) return; this.scene = s; this.id = id; let t = 0; this.d = s.beats.map(b => s.pace ? b.d * s.pace : Math.max(b.d * 1.2, 1.6 + b.cap.length * .042)); this.starts = this.d.map(d => { const q = t; t += d; return q; }); this.total = t; this.beat = -1; this.recentre(); this.seek(at); play && !reduced ? this.play() : this.pause(); }
  recentre() { const c = this.stage.c; c.enableDamping = false; c.update(); c.enableDamping = true; this.auto = true; this.el.classList.remove('free'); this.redraw(); }
  play() { if (!this.scene) return; if (this.t >= this.total - .01) this.seek(0); this.last = performance.now(); this.playing = true; this.cb.ontick?.(this); }
  pause() { this.playing = false; this.cb.ontick?.(this); }
  toBeat(i) { this.recentre(); this.seek(reduced ? this.starts[i] + this.d[i] - .01 : this.starts[i] + .001); if (!reduced) this.play(); }
  seek(t, run = false) { if (!this.scene) return; if (t >= this.total) { if (run && this.loopAll) t = 0; else { t = this.total; if (this.playing) { this.playing = false; this.t = t; this.draw(); this.cb.onend?.(this); this.cb.ontick?.(this); return; } } } this.t = Math.max(0, t); this.draw(); }
  redraw() { if (this.scene) this.draw(); }
  draw() {
    const S = this.scene, t = this.t; let i = this.starts.length - 1; while (i > 0 && t < this.starts[i] - 1e-6) i--;
    const b = (n, a = 0, z = 1, e = E.inOut) => { if (n < 0) n += this.starts.length; return seg((t - this.starts[n]) / this.d[n], a, z, e); };          // progress of beat n, optionally between two fractions of it
    if (this.auto) this.camera(i, t); this.kit.begin(); S.draw(this.kit, b, t); this.kit.end(); this.placeTags(); this.stage.dirty = true; if (i !== this.beat) { this.beat = i; this.cb.onbeat?.(this, i); } this.cb.ontick?.(this);
  }
  camera(i, t) { const B = this.scene.beats, C = n => { let q = n; while (q > 0 && !B[q].cam) q--; return B[q].cam; }, c1 = C(i), c0 = i ? C(i - 1) : c1, p = seg(t - this.starts[i], 0, Math.min(1.7, this.d[i] * .6)), m = [0, 1, 2].map(k => lerp(c0[k], c1[k], p)), a = mix(c0[3], c1[3], p), az = m[0] * D2R, el = m[1] * D2R, d = m[2], s = this.stage; s.c.target.set(...a.map(v => v / 1000)); s.cam.position.set((a[0] + d * Math.sin(az) * Math.cos(el)) / 1000, (a[1] + d * Math.sin(el)) / 1000, (a[2] + d * Math.cos(az) * Math.cos(el)) / 1000); s.cam.lookAt(s.c.target); s.cam.updateMatrixWorld(); }
  placeTags() { if (!this.kit) return; const w = this.el.clientWidth, h = this.el.clientHeight, c = this.stage.cam; c.updateMatrixWorld(); for (const g of Object.values(this.kit.tags)) { if (!g.on) { if (g.shown) { g.el.style.opacity = 0; g.shown = false; } continue; } const p = g.pos.clone().multiplyScalar(.001).project(c), hw = g.el.offsetWidth / 2 + 4; const x = Math.max(hw, Math.min(w - hw, (p.x + 1) / 2 * w)), y = Math.max(16, Math.min(h - 16, (1 - p.y) / 2 * h)); g.el.style.transform = `translate(-50%,-50%) translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; g.el.style.opacity = p.z < 1 ? g.a : 0; g.shown = true; } }
  night(p) { if (this.nv === p) return; this.nv = p; this.el.classList.toggle('dusk', p > .5); this.nightEl.style.opacity = p * .78; this.lights?.forEach(([l, v]) => { l.intensity = v * (1 - p * .72); }); }
  readout(s) { if (this.rv === s) return; this.rv = s; this.readEl.hidden = !s; this.readEl.replaceChildren(...String(s).split(/([.:])/).map(p => { if (p !== '.' && p !== ':') return document.createTextNode(p); const e = document.createElement('span'); e.className = 'pt'; e.textContent = p; return e; })); }
}
