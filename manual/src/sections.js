/* true-to-scale joint sections from the parametric joint table (Version 3: milled ash loose twin tenons H02..H07 + structural epoxy).
   Left: plan cut through the post mortises, rail mortises and loose twin tenons. Right: elevation of the mortised post face. */
const NS = 'http://www.w3.org/2000/svg';
const E = (n, a = {}, t) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (t != null) e.textContent = t; return e; };
const f1 = v => (Math.round(v * 10) / 10).toString();
const INK = '#17181a', COP = '#a34a26', SOFT = 'fill:#5b5d60';

export function jointSection(box, C, id, txt) {
  const j = C.joints.find(q => q.id === id), P = C.params, s = P.S / 2, k = 6.2, L = 42;
  const near = C.joints.filter(q => q.post === j.post && Math.abs(q.mortises[0][1][0] - j.mortises[0][1][0]) < 25);
  const right = ['P02', 'P04'].includes(j.post), front = ['P03', 'P04'].includes(j.post), e0 = right ? P.pitch : 0, z0 = front ? 185 : -185;
  const sx = v => (v - e0) * k, sz = v => (v - z0) * k;
  const narrow = box.clientWidth > 0 && box.clientWidth < 620, svg = E('svg', { viewBox: narrow ? '0 0 580 1130' : '0 0 1040 580', ...(narrow ? { class: 'big' } : {}), role: 'img', 'aria-label': `Section through joint ${id}` }); svg.style.width = '100%';
  const defs = E('defs');
  for (const [n, a, c] of [['ha', 45, '#8d8e8c'], ['hb', -45, '#b98a6c']]) { const p = E('pattern', { id: n, width: 7, height: 7, patternUnits: 'userSpaceOnUse', patternTransform: `rotate(${a})` }); p.append(E('line', { x1: 0, y1: 0, x2: 0, y2: 7, stroke: c, 'stroke-width': 1.3 })); defs.append(p); }
  svg.append(defs);
  const g = E('g', { transform: `translate(${right ? 385 : 215},${front ? 400 : 195})` }); svg.append(g);
  const R = (x0, y0, x1, y1, a) => E('rect', { x: Math.min(x0, x1), y: Math.min(y0, y1), width: Math.abs(x1 - x0), height: Math.abs(y1 - y0), ...a });
  g.append(R(-s * k, -s * k, s * k, s * k, { fill: 'url(#ha)', stroke: INK, 'stroke-width': 2 }));
  for (const q of near) for (const M of q.mortises) g.append(R(sx(M[0][0]), sz(M[2][0]), sx(M[0][1]), sz(M[2][1]), { fill: '#fff', stroke: INK, 'stroke-width': 1 }));
  for (const q of near) {
    const hot = q.id === id, d = q.side < 0 ? 1 : -1, a = d * s * k, b = d * (s + L) * k, r = q.dir === 'e' ? [a, -s * k, b, s * k] : [-s * k, a, s * k, b];
    g.append(R(...r, { fill: '#f7f7f4' }), R(...r, { fill: hot ? 'url(#hb)' : 'none', stroke: INK, 'stroke-width': 2 }));
    // rail blind mortises (white pockets inside the rail end)
    for (const RM of (q.rail_mortises || [])) g.append(R(sx(RM[0][0]), sz(RM[2][0]), sx(RM[0][1]), sz(RM[2][1]), { fill: '#fff', stroke: INK, 'stroke-width': 1 }));
    // separate milled ash loose twin tenons spanning post + rail mortises
    for (const T of q.tenons) g.append(R(sx(T[0][0]), sz(T[2][0]), sx(T[0][1]), sz(T[2][1]), { fill: hot ? '#e2a27f' : '#d9d8d2', stroke: INK, 'stroke-width': 1.5 }));
    const c = d * (s + L * .78) * k, cx = q.dir === 'e' ? c : 0, cy = q.dir === 'z' ? c : 0;
    g.append(R(cx - 22, cy - 13, cx + 22, cy + 13, { fill: '#f7f7f4' }), E('text', { x: cx, y: cy + 5, 'text-anchor': 'middle', style: 'font-weight:600' }, q.rail));
  }
  g.append(E('text', { x: (right ? 1 : -1) * (s * k + 14), y: 5, 'text-anchor': right ? 'start' : 'end', style: 'font-weight:600' }, j.post));
  g.append(E('text', { x: 0, y: front ? s * k + 24 : -s * k - 14, 'text-anchor': 'middle' }, front ? 'front face' : 'rear face'));

  // elevation of the post face with the two mortises
  const h = E('g', { transform: narrow ? 'translate(250,660)' : 'translate(850,80)' }); svg.append(h);
  const M0 = j.mortises[0], base = M0[1][0] - j.LO, top = { P01: P.Hpost, P02: P.Hpost + P.h, P03: P.Hleg, P04: P.Hleg + P.h }[j.post], cover = top - M0[1][1], open = cover < 30;
  const y = v => (base + 45 - v) * k, yt = open ? y(top) : -10, yb = y(base - 12), W = s * k, mir = j.dir === 'e' ? (j.side < 0 ? -1 : 1) : (j.side < 0 ? 1 : -1);
  h.append(R(-W, yt, W, yb, { fill: '#efeee9' }), E('path', { d: `M${-W},${yb}V${yt}${open ? `H${W}` : `M${W},${yt}`}V${yb}`, fill: 'none', stroke: INK, 'stroke-width': 2 }), R(-W, y(base + 30), W, y(base), { fill: 'none', stroke: INK, 'stroke-dasharray': '6 5' }));
  const mid = j.dir === 'e' ? z0 : e0, ax = j.dir === 'e' ? 2 : 0;
  for (const M of j.mortises) { const c = ((M[ax][0] + M[ax][1]) / 2 - mid) * mir; h.append(E('rect', { x: (c - j.T / 2) * k, y: y(M[1][1]), width: j.T * k, height: j.TH * k, rx: j.T / 2 * k, fill: '#fff', stroke: INK, 'stroke-width': 2 })); }
  const dim = (x, a, b, t) => h.append(E('path', { d: `M${x - 5},${a}h10M${x - 5},${b}h10M${x},${a}V${b}`, stroke: COP, fill: 'none', 'stroke-width': 1.4 }), E('text', { x: x + 9, y: (a + b) / 2 + 5, style: `fill:${COP}` }, t));
  dim(W + 16, y(M0[1][1]), y(M0[1][0]), f1(j.TH)); if (open) dim(W + 16, yt, y(M0[1][1]), f1(cover));
  h.append(E('text', { x: 0, y: yb + 24, 'text-anchor': 'middle' }, `${j.post}, face with the mortises`), E('text', { x: 0, y: yb + 43, 'text-anchor': 'middle', style: SOFT }, 'dashed: rail outline'));
  const pair = j.dir === 'e' ? ['rear', 'front'] : ['left', 'right'], sides = mir < 0 ? pair.reverse() : pair;
  h.append(E('text', { x: -W, y: yt - 10, style: SOFT }, sides[0]), E('text', { x: W, y: yt - 10, 'text-anchor': 'end', style: SOFT }, sides[1]));
  box.replaceChildren(svg);
  const rl = j.rail_length || 25, rmd = j.rail_mdepth || 27, lt = j.loose_part || 'H02';
  const rows = [
    ['Joint', `${j.id}: ${j.rail} into ${j.post} (loose tenon ${lt})`],
    ['Loose tenons', `two milled ash pieces (${lt}), each ${f1(j.T - 0.2)} thick, ${f1(j.TH - 0.6)} high, ${f1(j.length + rl)} long (${f1(j.length)} in post + ${f1(rl)} in rail), full-radius long edges`],
    ['Spacing', `${f1(j.pitch)} mm centre to centre (±0.08 mm)`],
    ['Mortises', `post: ${f1(j.mdepth)} deep (${f1(30 - j.mdepth)} mm blind wall); rail end: ${f1(rmd)} deep (2 mm bottom epoxy pockets)`],
    ['Epoxy fit', '0.20 mm nominal thickness clearance (0.14 to 0.30 mm accepted), bonded with slow-set structural toughened epoxy'],
    ['Wood above', open ? `${f1(cover)} mm to the open leg end` : 'post continues past the joint'],
    ['Position', j.off ? `pair sits ${f1(j.off)} mm off centre, towards the ${j.dir === 'e' ? (front ? 'front' : 'rear') : (right ? 'right' : 'left')} face` : 'pair centred in the 30 mm face'],
    ['Glued in', j.dir === 'z' ? 'bench prep (rail end), then stage 1 (flat side frame)' : 'bench prep (rail end), then stage 2 (closing the chair)'],
  ];
  txt.replaceChildren(...rows.flatMap(([a, b]) => { const x = document.createElement('dt'), z = document.createElement('dd'); x.textContent = a; z.textContent = b; return [x, z]; }));
}
