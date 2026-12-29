/* Step 1: check the parts. They rest as an airy stack, come out into rows with their numbers, the look-alikes are compared, then one bar is checked for bend, marked and measured. World Y = 0 is the table.
   Part numbers and heights are printed flat on the table, like on a drawing, so that all of them can stay in the picture. */
import * as THREE from 'three';
import { DOM, WOOD, E, seg, lerp } from '../film.js';
const V = a => new THREE.Vector3(...a), X = [1, 0, 0], Y = [0, 1, 0], Z = [0, 0, 1], n = a => a.map(v => -v);
const turn = (e, f, z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V(e), V(f), V(z)));
const put = (q, c, at) => ({ p: V(at).sub(V(c).applyQuaternion(q)), q });                                                       // pose that brings the frame point c to the world point at
const soft = x => (1 - Math.cos(Math.PI * x)) / 2;                                                                              // the calmest way to ease, for long moves
const H = 65.24, FOOT = -400, BODY = -377, quarter = new THREE.Quaternion().setFromAxisAngle(V(Y), Math.PI / 2);
/* the rows: how each part lies, its anchor (foot end or left shoulder) and where that anchor is. Posts and legs show both faces with mortises */
const ROW = {
  P01: [turn(Z, X, Y), [0, 0, -185], [FOOT, 15, -318]], P02: [turn(n(Y), X, Z), [370, H, -185], [FOOT, 15, -262]],
  P03: [turn(Y, X, n(Z)), [0, 0, 185], [FOOT, 15, -184]], P04: [turn(n(Z), X, n(Y)), [370, H, 185], [FOOT, 15, -128]],
  P05: [turn(X, Y, Z), [15, 430, 185], [BODY, 15, -50]], P06: [turn(X, Y, Z), [15, 430, -185], [BODY, 15, 6]], P07: [turn(X, Y, Z), [15, 785, -185], [BODY, 15, 62]],
  P08: [turn(Y, Z, X), [0, 430, -170], [BODY, 15, 140]], P09: [turn(n(Y), n(Z), X), [370, 495.24, -170], [BODY, 15, 196]],
  P10: [turn(Y, Z, X), [0, 280, -170], [BODY, 15, 274]], P11: [turn(Y, Z, X), [370, 345.24, -170], [BODY, 15, 330]],
};
/* the look-alikes one below the other, the inner face with the mortises for the rails on top in each of them */
const PAIR = { P01: [turn(Y, X, n(Z)), -232], P02: [turn(n(Y), X, Z), -188], P03: [turn(Y, X, n(Z)), -64], P04: [turn(n(Y), X, Z), -20], P08: [ROW.P08[0], 104], P09: [ROW.P09[0], 148] }, SIX = Object.keys(PAIR);
const RAIL = ['P05', 'P06', 'P07', 'P08', 'P09', 'P10', 'P11'], PLATE = [238, 0, 4], NUM = -424;                          // NUM: where the printed numbers end, left of the parts
const ORDER = [...DOM.slice().reverse(), 'P12', 'P11', 'P10', 'P09', 'P08', 'P07', 'P06', 'P05'];
/* text printed flat on the table; h = height of its capitals in mm, side: 1 = the point is its right end, -1 = its left end */
function print(k, key, text, [x, y, z], a, { h = 27, side = 1 } = {}) {
  const o = k.make('print' + key, () => { const c = document.createElement('canvas'), q = c.getContext('2d'), f = '600 104px "Schibsted Grotesk Variable", Helvetica, Arial, sans-serif'; q.font = f; const w = c.width = Math.ceil(q.measureText(text).width) + 12; c.height = 112; q.font = f; q.fillStyle = '#17181a'; q.fillText(text, 6, 94);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, 112), new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: .92, depthWrite: false, toneMapped: false })), G = new THREE.Group(); m.rotation.x = -Math.PI / 2; m.noShadow = true; m.renderOrder = 3; G.add(m); G.w = w; return G; }, a);
  const s = h / 75; o.scale.setScalar(s); o.position.set(x - side * o.w * s / 2, y, z); }
const GO = [.25, .285, .385, .42, .52, .555, .655];                                                                       // start of the rails P11 to P05: in twos, one flies above the other
/* number in pencil: strokes of P 0 8 in a 4 x 6 grid */
const ring = (x, y, a, b, m = 24, s = 1) => Array.from({ length: m + 1 }, (_, i) => [x + a * Math.sin(s * i / m * 2 * Math.PI), y + b * Math.cos(i / m * 2 * Math.PI)]);
const INK = [[[0, 0], [0, 3], [0, 6]], [[0, 6], [2, 6], [3.2, 5.3], [3.4, 4.5], [3.2, 3.7], [2, 3], [0, 3]], ring(6.4, 3, 1.7, 3), ring(11.6, 4.5, 1.4, 1.5, 20, -1), ring(11.6, 1.5, 1.7, 1.5, 20)];
const path = INK.flatMap((s, i) => s.map(([x, y], j) => [x, y, j === 0 && i ? 1 : 0]));

export default {
  beats: [
    { d: 2.9, li: 0, cap: 'Let the parts rest for a week in the room where you will glue', cam: [-24, 34, 1500, [-60, 0, -190]] },
    { d: 5.0, li: 1, cap: 'Lay them out and compare them with the parts list', cam: [0, 62, 1930, [-38, 0, 8]] },
    { d: 4.8, li: 1, cap: 'P01 is not P02, P03 is not P04, P08 is not P09', cam: [0, 60, 1850, [-44, 0, -40]] },
    { d: 2.7, li: 1, cap: 'Only P10 and P11 are the same', cam: [0, 56, 1000, [-38, 0, 34]] },
    { d: 4.3, li: 2, cap: 'Look down each bar. Send it back if it is bent by more than 0.3 mm', cam: [62, 15, 1110, [44, 24, 0]] },
    { d: 3.8, li: 3, cap: 'Pencil the number on a tenon. Mark the outside with tape', cam: [-20, 24, 380, [-112, 16, 0]] },
    { d: 2.6, cap: 'Every bar measures 30.0 mm, within 0.1', cam: [38, 26, 520, [-52, 34, 0]] },
    { d: 2.7, cap: 'Mortise heights from the foot end: P01 at 280, 430 and 783 mm', cam: [0, 66, 1810, [-38, 0, 26]] },
    { d: 3.2, cap: 'P02 at 280, 364.8, 430 and 719.8 mm, always to the middle' },
  ],
  draw(k, b, t) {
    const T = k.data.chair.params, sl = T.seat_left, thick = sl[1] - sl[0], rise = (k.seatForm === 'even' ? T.seat_right[1] - thick : T.seat_right[0]) - sl[0], tilt = new THREE.Quaternion().setFromAxisAngle(V(Z), -Math.atan(rise / 340));
    const seatAt = at => put(tilt, [185, sl[0] + rise / 2, 0], at), row = Object.fromEntries(Object.entries(ROW).map(([id, [q, c, at]]) => [id, put(q, c, at)])); row.P12 = seatAt(PLATE);
    const flat = turn(n(Z), Y, X); DOM.forEach((d, i) => { row[d] = put(flat, k.mid(d), [PLATE[0] - 140 + i * 56, 4.1, 262]); });
    /* the stack: posts below, rails across, seat and loose tenons on top, so that air reaches every part */
    const pile = { ...row, P12: seatAt([-182, 60, -223]) }; RAIL.forEach((id, i) => { const [q, c] = ROW[id], m = [...c]; m[i < 3 ? 0 : 2] += 170; pile[id] = put(quarter.clone().multiply(q), m, [-376 + i * 64, 45, -223]); });
    DOM.forEach((d, i) => { const x = -280 + i * 39; pile[d] = put(flat, k.mid(d), [x, 60 + thick + (T.seat_right[1] - T.seat_right[0] - thick) * (k.seatForm === 'even' ? 0 : (x + 352) / 340) + 5, -223]); });
    const all = [...WOOD, ...DOM], where = {};
    if (b(4) <= .5) for (const id of all) {
      const i = ORDER.indexOf(id), a = i < 6 ? i * .006 : i < 7 ? .1 : GO[i - 7], p = i < 0 ? 1 : b(1, a, a + (i < 6 ? .23 : i < 7 ? .25 : .27), x => x), mid = V(k.mid(id)), go = P => mid.clone().applyQuaternion(P.q).add(P.p);
      const c = go(pile[id]).lerp(go(row[id]), seg(p, .12, .88, soft)), q = pile[id].q.clone().slerp(row[id].q, seg(p, .24, .76, soft)); c.y += seg(p, 0, .3) * (1 - seg(p, .74, 1)) * (i < 6 ? 110 : i % 2 ? 150 : 84); where[id] = { p: c.sub(mid.applyQuaternion(q)), q };
    }
    /* 1 the week in the room */
    const day = b(0, .1, .98, x => x), dusk = Math.sin(Math.PI * ((day * 2) % 1)) ** 2, room = b(0, .08, .2) * (1 - b(1, 0, .06)); k.label('deg', '18 to 22 °C', [-345, 0, 52], room); k.label('hum', '40 to 55 % humidity', [-108, 0, 158], room); if (b(1) < .03) { k.night(dusk * .42 * (day < 1 ? 1 : 0)); if (b(0, .06, .1) > 0) k.readout(`Day ${Math.min(7, 1 + Math.floor(day * 6.6))}`); }
    /* 2 rows; each number appears when its part has landed */
    const rest = 1 - b(2, .06, .2), six = 1 - b(3, 0, .16), slide = b(2, .16, .38), num = (id, z, a) => print(k, id, id, [NUM, .8, z - 8], a);
    if (b(4) <= 0) {
      for (const id of WOOD) { const i = ORDER.indexOf(id), at = i < 0 ? .2 + .03 * WOOD.indexOf(id) : i === 6 ? .33 : GO[i - 7] + .24, v = b(1, at, at + .05), c = PAIR[id]; if (id === 'P12') print(k, id, id, [70, .8, 206], v * rest, { side: -1 }); else num(id, c ? lerp(ROW[id][2][2], c[1], slide) : ROW[id][2][2], v * (c ? six : b(3) > 0 ? 0 : rest)); }
      print(k, 'H01', '6 x H01', [70, .8, 314], b(1, .25, .32) * rest, { side: -1 });
      k.show(all, b(3) > 0 ? 0 : rest);
      /* 3 the look-alikes slide together, the same face up; red frames where they differ */
      if (b(2) > 0) for (const id of SIX) { const [q, c, at] = ROW[id]; k.show(id, six); where[id] = put(q.clone().slerp(PAIR[id][0], slide), c, [at[0], at[1] + 9 * Math.sin(Math.PI * slide), lerp(at[2], PAIR[id][1], slide)]); }
    }
    Object.entries(where).forEach(([id, P]) => k.set(id, P));
    const frame = (key, id, a, pts) => { const q = b(2, a, a + .08) * six; if (q > 0) pts.forEach((p, j) => k.line(key + j, k.at(id, p), k.at(id, pts[(j + 1) % 4]), { alpha: q, w: 2, color: 0xd22a1e })); }, top = (e, f, h, z) => [[e, f - h, z - 14], [e, f + h, z - 14], [e, f + h, z + 14], [e, f - h, z + 14]], tip = (e, f) => [[e, f - 17, 173], [e, f + 17, 173], [e, f + 17, 199], [e, f - 17, 199]];
    if (b(2) > 0 && b(3) < .2) {
      frame('a1', 'P01', .4, top(15.6, 430, 17, -185)); frame('a2', 'P01', .4, top(15.6, 783, 14, -185)); frame('a3', 'P02', .46, top(354.4, 430, 17, -185)); frame('a4', 'P02', .46, top(354.4, 785, 17, -185));
      frame('b1', 'P03', .57, top(15.6, 428, 14, 185)); frame('b2', 'P04', .63, top(354.4, 430, 17, 185)); frame('c1', 'P08', .74, tip(0, 430)); frame('c2', 'P09', .8, tip(370, 495.24));
      k.label('check-d1', 'nearer the foot on P02', [250, 0, PAIR.P02[1] + 46], b(2, .46, .54) * six); k.label('check-d2', 'nearer the foot on P04', [246, 0, PAIR.P04[1] - 20], b(2, .63, .71) * six); k.label('check-d3', 'shorter tenons on P08', [214, 0, PAIR.P08[1] + 22], b(2, .8, .88) * six);
    }
    /* the only two that are the same: P11 slides up to P10 */
    const two = b(3, .02, .18) * (1 - b(4, .03, .15)); if (b(3) > 0 && two > 0) { const z = lerp(72, 43, b(3, .34, .6)); k.show(['P10', 'P11'], two); k.set('P10', put(ROW.P10[0], ROW.P10[1], [-170, 15, 12])); k.set('P11', put(ROW.P11[0], ROW.P11[1], [-170, 15, z])); print(k, 'P10', 'P10', [-214, .8, 4], two, { h: 20 }); print(k, 'P11', 'P11', [-214, .8, z - 8], two, { h: 20 }); k.label('same', 'the same', [0, 0, 98], b(3, .6, .74) * (1 - b(4, 0, .08)), 'good'); }
    /* 4 a straight edge on two bars: the good one, then a bent one (drawn much more bent than 0.3 mm so that it can be seen) */
    if (b(4) > 0 && b(5) < .3) {
      const swap = b(4, .5, .72), zb = lerp(230, 0, swap), come = b(4, 0, .24); k.show('P01', b(4, 0, .13) * (1 - swap)); k.set('P01', put(ROW.P01[0], ROW.P01[1], [FOOT, 15, -90 * (1 - come) - 170 * swap]));
      const bad = k.make('bent', () => { const g = k.parts.P02.geometry.clone(), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const f = P.getY(i) - H, z = P.getZ(i), e = P.getX(i) - 370; P.setXYZ(i, f - 400, 15 - e + 12 * ((f - 400) / 400) ** 2, z + 185); } g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: k.parts.P02.material.map, color: 0xffe9cf, roughness: .74 })), kn = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 16), new THREE.MeshStandardMaterial({ color: 0x5d3820, roughness: .8 })); kn.scale.set(9, 5.5, .7); kn.position.set(270, 19, 15); kn.noShadow = true; const G = new THREE.Group(); G.add(m, kn); return G; }, swap * (1 - b(5, .04, .2))); bad.position.set(0, 0, zb + 260 * b(5, 0, .22));
      const on = b(4, .2, .38) * (1 - b(4, .46, .56)) + b(4, .68, .82), r = k.prop('rule', b(4, .16, .28) * (1 - b(5, 0, .1))); r.rotation.x = Math.PI / 2; r.position.set(-545, 45.4 + 85 * (1 - on) + 12 * swap, 0);
      const light = k.make('light', () => { const S = new THREE.Shape(); S.moveTo(-400, 12); for (let i = 0; i <= 40; i++) { const x = -400 + i * 20; S.lineTo(x, 12 * (x / 400) ** 2); } const o = new THREE.Mesh(new THREE.ShapeGeometry(S), new THREE.MeshBasicMaterial({ color: 0xffe27a, toneMapped: false })), G = new THREE.Group(); o.noShadow = true; G.add(o); return G; }, b(4, .76, .84) * (1 - b(5, 0, .1))); light.position.set(0, 30.2, 0);
      k.label('ok', 'straight', [40, 100, 0], b(4, .37, .43) * (1 - b(4, .47, .53)), 'good'); k.label('gap', 'light under the edge', [40, 114, 0], b(4, .81, .87) * (1 - b(5, 0, .08)), 'bad'); k.label('knot', 'knot near a joint', [262, -14, 60], b(4, .87, .93) * (1 - b(5, 0, .08)), 'bad'); k.label('big', 'bend drawn larger', [-130, -16, 60], b(4, .72, .8) * (1 - b(5, 0, .08)), 'soft');
    }
    /* 5 number and tape on P08, outer face to the viewer; 6 the calliper on the same bar */
    const s5 = b(5, 0, .1) * (1 - b(7, .04, .2)); if (s5 > 0) {
      k.show(all, 0); k.show('P08', s5); k.set('P08', put(turn(n(Z), Y, X), [0, 430, -170], [-150, 15, lerp(-170, 0, b(5, 0, .2, E.out))]));
      const at = ([x, y]) => [-170.2 + x * 1.32, 11 + y * 1.45, 9], w = b(5, .34, .66, x => x), N = path.length - 1, m = w * N;
      const ink = k.make('ink', () => { const G = new THREE.Group(), mat = new THREE.MeshStandardMaterial({ color: 0x33302c, roughness: .9 }); path.forEach((p, i) => { if (!i || p[2]) return; const a = V(at(path[i - 1])), c = V(at(p)), d = c.clone().sub(a), l = d.length(), o = new THREE.Mesh(new THREE.CylinderGeometry(.42, .42, l + .5, 6), mat); o.position.copy(a.add(c).multiplyScalar(.5)); o.quaternion.setFromUnitVectors(V(Y), d.normalize()); o.i = i; o.noShadow = true; G.add(o); }); return G; }, s5); ink.children.forEach(o => { o.visible = o.i <= m; });
      const pen = k.make('pencil', () => { const G = new THREE.Group(), M = (g, c, y) => { const o = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: c, roughness: .6 })); o.position.y = y; G.add(o); }; M(new THREE.CylinderGeometry(1, .25, 4, 12), 0x26272a, 2); M(new THREE.CylinderGeometry(3.6, 1, 11, 12), 0xe2bd88, 9.5); M(new THREE.CylinderGeometry(3.6, 3.6, 130, 6), 0xb5402a, 80); return G; }, b(5, .22, .32) * (1 - b(5, .68, .78)));
      const i0 = Math.min(N - 1, Math.floor(m)), pa = at(path[i0]), pb = at(path[i0 + 1]), f = m - i0, away = 26 * (1 - b(5, .22, .34)) + 34 * b(5, .67, .78), lift = path[i0 + 1][2] ? 3 * Math.sin(Math.PI * f) : 0; pen.position.set(lerp(pa[0], pb[0], f), lerp(pa[1], pb[1], f), 9.3 + away + lift); pen.rotation.set(.92, 0, -.5);
      const g = b(5, .74, .93), strip = k.make('tape', () => { const o = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshStandardMaterial({ color: 0x3d79a8, roughness: .85 })), G = new THREE.Group(); o.noShadow = true; G.add(o); return G; }, g > 0 ? s5 : 0); strip.children[0].scale.set(Math.max(.5, 78 * g), 19, .5); strip.children[0].position.set(-118 + 39 * g, 15, 15.2);
      k.label('out', 'outside', [-79, 38, 16], b(5, .87, .96) * (1 - b(6, .1, .25)));
      const c = k.prop('calliper', b(6, .1, .25) * (1 - b(7, 0, .12))), shut = b(6, .42, .66); c.rotation.y = Math.PI / 2; c.position.set(-10, 20 + 70 * (1 - b(6, .12, .42)), 0); c.gap(lerp(42, 30.05, shut)); if (b(6, .42, .66) > 0 && b(7) <= 0) k.readout(`${lerp(42, 30, shut).toFixed(1)} mm`); k.label('tol', 'within 0.1', [-78, 60, 0], b(6, .7, .84) * (1 - b(7, 0, .1)), 'good');
    }
    /* 7 and 8 the two rear posts, feet level, and how high each mortise sits */
    const s7 = b(7, .06, .24); if (s7 > 0) {
      const z1 = -46, z2 = 46, slide = 1 - b(7, .06, .4), foot = b(7, .34, .46); k.show(['P01', 'P02'], s7); k.set('P01', put(ROW.P01[0], ROW.P01[1], [FOOT, 15, z1])); k.set('P02', put(ROW.P02[0], ROW.P02[1], [FOOT + 90 * slide, 15, z2]));
      k.line('foot', [FOOT, 1, z1 - 210], [FOOT, 1, lerp(z1 - 210, z2 + 246, foot)], { alpha: foot, w: 1.1, color: 0xd22a1e });
      /* the number stands on its line, at the end where the mortise is */
      const run = (key, at, z, from, i, a) => { const g = b(i, a, a + .2), x = FOOT + at * g; if (g <= 0) return; k.line(key + 'e', [FOOT + at, 1, from], [FOOT + at, 1, z], { alpha: g * .4, w: .8 }); k.dim(key, [FOOT, 1.5, z], [x, 1.5, z], '', g, [0, 0, 1]); print(k, key, String(at), [FOOT + at - 9, 1.2, z - 20], seg(g, .5, 1), { h: 26 }); };
      [[280, -104], [430, -152], [783, -200]].forEach(([v, z], i) => run('a' + i, v, z, z1 - 16, 7, .44 + i * .15)); [[280, 112], [364.8, 160], [430, 208], [719.8, 256]].forEach(([v, z], i) => run('b' + i, v, z, z2 + 16, 8, .08 + i * .16));
      num('P01', z1, b(7, .32, .44)); num('P02', z2, b(7, .36, .48));
    }
  },
};
