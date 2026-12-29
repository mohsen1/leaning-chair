import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const dec = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
export const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* grain texture: long thin pores running along texture u */
function grainTexture(dark, seed, paint = false) {   // paint: white base with faint open pores, tinted by the material colour
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  let s = seed; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  g.fillStyle = paint ? '#ffffff' : dark ? '#1b1c1e' : '#d9bf98'; g.fillRect(0, 0, 512, 256);
  if (paint) {
    for (let i = 0; i < 520; i++) { const y = r() * 256, x = r() * 512, l = 10 + r() * 52; g.fillStyle = `rgba(0,0,0,${.08 + r() * .2})`; g.fillRect(x, y, l, .8); }
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
  }
  for (let i = 0; i < 46; i++) { const y = r() * 256, h = 1 + r() * 9; g.fillStyle = dark ? `rgba(0,0,0,${.12 + r() * .2})` : `rgba(150,108,62,${.05 + r() * .12})`; g.fillRect(0, y, 512, h); }
  for (let i = 0; i < 900; i++) { const y = r() * 256, x = r() * 512, l = 8 + r() * 46; g.fillStyle = dark ? `rgba(${r() < .75 ? '0,0,0' : '92,94,98'},${.18 + r() * .3})` : `rgba(110,74,38,${.1 + r() * .28})`; g.fillRect(x, y, l, .8); if (x + l > 512) g.fillRect(0, y, x + l - 512, .8); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
/* arched seat grain from the Blender render: one picture for bare ash, one white one with pores for painted seats */
function seatTexture(src, done) {
  const t = new THREE.Texture(); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const im = new Image();
  im.onload = () => { t.image = im; t.needsUpdate = true; done(); }; im.src = src; return t;
}
/* geometries and textures are made once and shared by every 3D view on the page */
const GEO = new Map(), EDG = new Map(); let TEX = null, SEATTEX = null; const waiting = [];
export function geometryOf(p) { const k = p.key || p.id; if (!GEO.has(k)) GEO.set(k, partGeometry(p)); return GEO.get(k); }
export function edgesOf(p) { const k = p.key || p.id; if (!EDG.has(k)) EDG.set(k, new THREE.EdgesGeometry(geometryOf(p), 32)); return EDG.get(k); }
export function textures() { return TEX ||= { black: [0, 1, 2].map(i => grainTexture(true, 91 + i * 17)), natural: [0, 1, 2].map(i => grainTexture(false, 31 + i * 13)), paint: [0, 1, 2].map(i => grainTexture(false, 57 + i * 19, true)) }; }
export function seatTextures(src, done) { if (!src) return null; waiting.push(done); return SEATTEX ||= Object.fromEntries(Object.entries(src).map(([k, v]) => [k, seatTexture(v, () => waiting.forEach(f => f()))])); }
export function partGeometry(p) {
  const q = new Int16Array(dec(p.v)), idx = new Uint16Array(dec(p.t)), pos = new Float32Array(q.length);
  for (let i = 0; i < q.length; i++) pos[i] = q[i] / 32;
  let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1));
  g = toCreasedNormals(g, .6); const P = g.attributes.position, N = g.attributes.normal, uv = new Float32Array(P.count * 2);
  if (p.id === 'P12') { for (let i = 0; i < P.count; i++) { const top = Math.abs(N.getY(i)) > .7; uv[2 * i] = (P.getX(i) - 15) / 340; uv[2 * i + 1] = top ? .5 - P.getZ(i) / 340 : (P.getY(i) - 400) / 340; } g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g; }
  for (let i = 0; i < P.count; i++) {      // u along the grain, v across, chosen per face
    const v = [P.getX(i), P.getY(i), P.getZ(i)], n = [Math.abs(N.getX(i)), Math.abs(N.getY(i)), Math.abs(N.getZ(i))], a = { e: 0, f: 1, z: 2 }[p.axis], o = [0, 1, 2].filter(k => k !== a);
    const end = n[a] > .7, b = n[o[0]] > n[o[1]] ? o[1] : o[0]; uv[2 * i] = (end ? v[o[0]] * .12 : v[a]) / 260 + p.seed * .37; uv[2 * i + 1] = v[b] / 90 + p.seed * .61;
  }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return g;
}
export class Stage {
  constructor(el, { fov = 26, target = [0, .4, 0], from = [1.05, .75, 2.15], bg = null, fit = .82 } = {}) {
    this.el = el; this.fit = fit; this.scene = new THREE.Scene(); if (bg) this.scene.background = new THREE.Color(bg);
    this.cam = new THREE.PerspectiveCamera(fov, 1, .05, 30); this.cam.position.set(...from);
    this.r = new THREE.WebGLRenderer({ antialias: true, alpha: !bg }); const small = matchMedia('(pointer: coarse)').matches; this.r.setPixelRatio(Math.min(devicePixelRatio, small ? 1.75 : 2)); this.r.shadowMap.enabled = true; this.r.shadowMap.type = THREE.PCFShadowMap; this.r.toneMapping = THREE.ACESFilmicToneMapping; this.r.toneMappingExposure = 1.12;
    el.appendChild(this.r.domElement); this.c = new OrbitControls(this.cam, this.r.domElement); this.c.target.set(...target); this.c.enableDamping = true; this.c.enablePan = false; this.c.minDistance = .5; this.c.maxDistance = 5; this.c.maxPolarAngle = 1.75; this.c.zoomSpeed = .7;
    this.r.domElement.style.touchAction = 'pan-y'; this.c.touches = { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_ROTATE };
    // the wheel always scrolls the page; with ctrl, or with two fingers on a touch screen, it zooms
    this.c.enableZoom = false; el.addEventListener('wheel', e => { this.c.enableZoom = e.ctrlKey; }, { capture: true, passive: true }); el.addEventListener('pointerdown', e => { this.c.enableZoom = e.pointerType === 'touch'; }, { capture: true });
    const cv = this.r.domElement; cv.tabIndex = 0; cv.setAttribute('role', 'application'); cv.setAttribute('aria-label', 'Picture in 3D. Turn it with the arrow keys or by dragging.');
    cv.addEventListener('keydown', e => { const k = { ArrowLeft: [-.12, 0], ArrowRight: [.12, 0], ArrowUp: [0, -.08], ArrowDown: [0, .08] }[e.key]; if (!k) return; e.preventDefault(); this.c.dispatchEvent({ type: 'start' }); const o = this.cam.position.clone().sub(this.c.target), s = new THREE.Spherical().setFromVector3(o); s.theta += k[0]; s.phi = Math.max(.15, Math.min(this.c.maxPolarAngle, s.phi + k[1])); this.cam.position.copy(this.c.target).add(o.setFromSpherical(s)); this.cam.lookAt(this.c.target); this.dirty = true; });
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0xb9b4aa, 1.5)); const k = new THREE.DirectionalLight(0xfff6ea, 2.6); k.position.set(-1.4, 2.6, 1.8); k.castShadow = true; k.shadow.mapSize.setScalar(small ? 1024 : 2048); k.shadow.bias = -.0004; k.shadow.normalBias = .004; k.shadow.radius = 7; Object.assign(k.shadow.camera, { left: -1, right: 1, top: 1.2, bottom: -1, near: .5, far: 6 }); this.scene.add(k);
    const f = new THREE.DirectionalLight(0xdfe8ff, 1.1); f.position.set(2, 1, -1.5); this.scene.add(f);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), new THREE.ShadowMaterial({ opacity: .2 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; this.scene.add(fl); this.floor = fl;
    this.vis = false; this.dirty = true; this.hooks = []; new IntersectionObserver(e => { this.vis = e[e.length - 1].isIntersecting; if (this.vis) this.loop(); }, { rootMargin: '80px' }).observe(el);
    this.r.domElement.addEventListener('webglcontextlost', e => { e.preventDefault(); el.classList.remove('live'); el.classList.add('lost'); this.gone = setTimeout(() => this.onlost?.(true), 3000); }); this.r.domElement.addEventListener('webglcontextrestored', () => { clearTimeout(this.gone); this.onlost?.(false); el.classList.remove('lost'); el.classList.add('live'); this.dirty = true; });
    this.fitObs = new ResizeObserver(() => this.size()); this.fitObs.observe(el); this.size(); this.c.addEventListener('change', () => { this.dirty = true; });
  }
  size() { const w = this.el.clientWidth, h = this.el.clientHeight; if (!w || !h) return; this.r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.zoom = Math.min(1, w / h / this.fit); this.cam.updateProjectionMatrix(); this.dirty = true; this.onsize?.(); }
  loop() { if (this.on) return; this.on = true; const f = () => { if (!this.vis) { this.on = false; return; } requestAnimationFrame(f); for (const h of this.hooks) h(); this.c.update(); if (this.dirty) { this.r.render(this.scene, this.cam); this.dirty = false; } }; f(); }
}
export class Chair {
  constructor(stage, data) {
    this.s = stage; this.d = data; this.pivot = new THREE.Group(); this.frame = new THREE.Group(); this.pivot.add(this.frame); stage.scene.add(this.pivot); this.parts = {}; this.explode = 0; this.lean = data.params.theta;
    this.tex = textures(); this.seatTex = seatTextures(data.seatTex, () => { stage.dirty = true; });
    data.parts.forEach((p, i) => {
      p.seed = i; const m = new THREE.MeshStandardMaterial({ roughness: .62, metalness: 0 }), o = new THREE.Mesh(geometryOf(p), m); o.castShadow = o.receiveShadow = true; o.name = p.id; o.userData = p;
      const e = new THREE.LineSegments(edgesOf(p), new THREE.LineBasicMaterial({ color: 0x55585c, transparent: true, opacity: 0 })); o.add(e); o.edges = e; this.frame.add(o); this.parts[p.id] = o;
    });
    this.finish('black'); this.update();
  }
  finish(f) {   // 'black' | 'natural' | '#rrggbb' (opaque open-pore paint)
    this.fin = f; const paint = f[0] === '#'; let i = 0;
    for (const o of Object.values(this.parts)) {
      const dom = o.name.startsWith('H01'), lt = /^H0[2-7]_/.test(o.name);
      o.material.map = this.tex[(dom || lt) ? 'natural' : paint ? 'paint' : f][i++ % 3];
      o.material.color.set(dom ? 0xd8a878 : lt ? 0xe3c396 : paint ? f : 0xffffff);
      o.material.roughness = f === 'black' ? .58 : (paint && !dom && !lt) ? .5 : .75;
      if (o.name === 'P12' && this.seatTex) { o.material.map = f === 'natural' ? this.seatTex.natural : this.seatTex.paint; if (f === 'black') o.material.color.set(0x222326); }
      o.material.needsUpdate = true;
    } this.s.dirty = true; }
  seat(form) {   // 'wedge' as in the 3D file, 'even' as in the photograph
    const o = this.parts.P12, base = this.d.parts.find(p => p.id === 'P12'), src = form === 'even' ? { ...this.d.altSeat, seed: base.seed, key: 'P12E' } : base;
    o.geometry = geometryOf(src); o.edges.geometry = edgesOf(src); this.form = form; this.s.dirty = true; }
  offset(id, t) {   // reverse of the real assembly: 0..0.5 the frames open along e, 0.5..1 the side frames come apart along z
    const a = THREE.MathUtils.smoothstep(t, 0, .55), b = THREE.MathUtils.smoothstep(t, .4, 1), E = 190, Z = 130; let e = 0, f = 0, z = 0; const n = id.replace('H01_', '');
    if ('P01 P03 P08 P10'.includes(n)) e = -E * a; if ('P02 P04 P09 P11'.includes(n)) e = E * a;
    if (n === 'P01' || n === 'P02') z = -Z * b; if (n === 'P03' || n === 'P04') z = Z * b;
    if (/^D[123]$/.test(n)) e = -E * .55 * a; if (/^D[456]$/.test(n)) e = E * .55 * a;
    const u = this.parts[id]?.userData;
    if (u && u.loose) {
      if (u.dir === 'e') { e = u.side * E * .55 * a; }
      else { e = ('P01 P03'.includes(u.post) ? -E : E) * a; z = u.side * Z * .55 * b; }
    }
    return [e, f, z];
  }
  update() {
    const p = this.d.params, t = this.lean * Math.PI / 180, mm = .001; this.frame.scale.setScalar(mm);
    for (const o of Object.values(this.parts)) o.position.set(...this.offset(o.name, this.explode));
    // frame (e,f,z) -> world: rotate by -lean about z; flat-cut feet sit flush at Y = 0 using A[1] = -s*sin(t)
    this.frame.rotation.z = -t; const s = p.S / 2, x0 = p.A[0] + p.pitch / Math.cos(p.theta * Math.PI / 180) / 2, cx = p.pitch / 2, low = p.flat_feet ? -s * Math.sin(t) : s * Math.sin(t);
    this.frame.position.set((x0 - cx * Math.cos(t)) * mm, low * mm, 0); const step = p.pitch * Math.tan(p.theta * Math.PI / 180), rightFoot = -p.pitch * Math.sin(t) + step * Math.cos(t);
    this.rightLift = rightFoot; const lift = Math.max(0, -rightFoot); this.frame.position.y += lift * mm; this.s.dirty = true;
  }
  ghost(ids, on) { for (const o of Object.values(this.parts)) { const g = on && !ids.includes(o.name); o.material.transparent = g; o.material.needsUpdate = true; o.material.opacity = g ? .13 : 1; o.material.depthWrite = !g; o.castShadow = !g; o.edges.material.opacity = g ? .35 : (this.lines ? .8 : 0); } this.s.dirty = true; }
  select(id) {
    const hit = name => id === 'H01' ? name.startsWith('H01') : id === 'H02_H07' ? /^H0[2-7]_/.test(name) : name === id;
    for (const o of Object.values(this.parts)) { const on = hit(o.name); o.material.emissive.set(on ? 0xb5532c : 0); o.material.emissiveIntensity = on ? .55 : 0; }
    this.sel = id; this.s.dirty = true;
  }
  pick(ev) { const r = this.s.r.domElement.getBoundingClientRect(), v = new THREE.Vector2((ev.clientX - r.left) / r.width * 2 - 1, -(ev.clientY - r.top) / r.height * 2 + 1), c = new THREE.Raycaster(); c.setFromCamera(v, this.s.cam); const h = c.intersectObjects(Object.values(this.parts), false).filter(x => x.object.material.opacity > .5); return h[0]?.object.name; }
}
/* finite element result viewer: shared mesh, per-case displacement and scalar */
export class FEView {
  constructor(stage, mesh, ramp) {
    this.s = stage; this.ramp = ramp; this.X = new Float32Array(mesh.x); const g = this.g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.X.length), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.X.length), 3)); g.setIndex(new THREE.BufferAttribute(mesh.t, 1));
    this.m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, toneMapped: false })); this.m.castShadow = true; this.m.scale.setScalar(.001); stage.scene.add(this.m); const t = new THREE.BufferGeometry(); t.setAttribute('position', new THREE.BufferAttribute(this.X, 3)); t.setIndex(g.index); t.computeVertexNormals(); const n = t.attributes.normal; this.sh = new Float32Array(n.count); for (let i = 0; i < n.count; i++) this.sh[i] = .62 + .26 * Math.max(0, n.getY(i)) + .12 * Math.max(0, -n.getX(i)) + .14 * Math.max(0, n.getZ(i));
    this.arrows = new THREE.Group(); stage.scene.add(this.arrows); this.phase = 1; this.mag = 20;
  }
  setCase(c) { this.c = c; const C = this.g.attributes.color; for (let i = 0; i < c.s.length; i++) { const r = this.ramp(c.s[i]); const q = Math.min(1, this.sh[i]) ** 1.6; C.setXYZ(i, r[0] * q, r[1] * q, r[2] * q); } C.needsUpdate = true;
    this.arrows.clear(); for (const a of c.arrows || []) { const d = new THREE.Vector3(...a.dir).normalize(), L = .16 + .1 * Math.min(1, a.N / 1300), tip = new THREE.Vector3(...a.at).multiplyScalar(.001), o = tip.clone().addScaledVector(d, -L), h = new THREE.ArrowHelper(d, o, L, 0x111214, .045, .024); this.arrows.add(h); } this.apply(); }
  apply() { const P = this.g.attributes.position, u = this.c.u, k = this.mag * this.phase; for (let i = 0; i < u.length; i++) P.array[i] = this.X[i] + u[i] * k; P.needsUpdate = true; this.g.computeVertexNormals(); this.g.computeBoundingSphere(); this.s.dirty = true; }
}
