import { Stage, Chair, FEView, reduced } from './viewer.js';
import { stability } from './stability.js';
import { jointSection } from './sections.js';
import { Film } from './film.js';
import { SCENES } from './scenes/index.js';
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], DATA = JSON.parse($('#data').textContent);
const store = { get: k => { try { return localStorage.getItem('leaning-chair.' + k); } catch { return null; } }, set: (k, v) => { try { localStorage.setItem('leaning-chair.' + k, v); } catch { /* private mode: ticks last until the page closes */ } } };
const anim = (from, to, ms, fn, done) => { if (reduced) { fn(to); done?.(); return; } const t0 = performance.now(), f = t => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; fn(from + (to - from) * e); k < 1 ? requestAnimationFrame(f) : done?.(); }; requestAnimationFrame(f); };
const hasGL = (() => { try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; } })();
/* 3D views are made when they come near the screen. If one fails, its picture stays and everything else keeps working. */
const root = document.documentElement; if (!hasGL) root.classList.add('nogl');
const when3D = (el, make) => { if (!hasGL || !el) return; const go = () => { try { make(); el.classList.add('live'); } catch (e) { console.warn('3D view not available', e); $$('canvas', el).forEach(c => c.remove()); el.classList.add('no3d'); if (el.classList.contains('film')) root.classList.add('nofilm'); } };
  if (!('IntersectionObserver' in window)) { go(); return; } const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); go(); } }, { rootMargin: '250px' }); io.observe(el); };
const guard = (name, fn) => { try { fn(); } catch (e) { console.error(name, e); } };

/* one colour for all 3D chairs; the colour section owns the choice */
const chairs = []; let colour = store.get('colour') || DATA.colours[0].fin, seat = store.get('seat') || 'wedge';
if (!DATA.colours.some(c => c.fin === colour)) colour = DATA.colours[0].fin; if (!DATA.seats[seat]) seat = 'wedge';
function join(ch) { chairs.push(ch); ch.finish(colour); if (seat !== 'wedge') ch.seat(seat); else ch.form = 'wedge'; return ch; }   // a new 3D chair takes over colour and seat
const setColour = fin => {
  colour = fin; store.set('colour', fin); chairs.forEach(c => c.finish(fin));
  $$('#finish button').forEach(b => b.setAttribute('aria-pressed', String(fin === 'natural' ? b.dataset.f === 'natural' : b.dataset.f === 'paint')));
  films.forEach(f => f.kit.colour(fin)); pageColour(fin); const c = DATA.colours.find(x => x.fin === fin) || DATA.colours[0];
  $$('[data-colour]').forEach(b => b.setAttribute('aria-pressed', b.dataset.colour === fin)); $$('[data-colour-name]').forEach(e => { e.textContent = c.label; });
  const t = $('#colour-text'); if (t) t.textContent = c.text; const m = $('#mail-colour'); if (m) m.textContent = c.order; const n = $('#colour-note'); if (n) n.hidden = fin === DATA.colours[0].fin;
  const pn = $('#paint-colour-banner'); if (pn) { pn.hidden = fin === DATA.colours[0].fin; pn.textContent = `You selected ${c.label}: ask for ${c.code} (or ${c.order}) instead of RAL 3020 when ordering finish below.`; }
  const pic = $('#colour-stage>img'), g = $(`[data-col="${c.code}"] img`);
  if (pic) { if (g) { pic.src = g.src; pic.alt = g.alt; } else { pic.alt = `The chair in ${c.label}`; } }
};
/* the chosen colour also colours the opening and the small marks; ink on it is black or white, whichever reads better */
function pageColour(fin) {
  const h = fin[0] === '#' ? fin : fin === 'black' ? '#222326' : '#d9bf98', [r, g, b] = [1, 3, 5].map(i => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }), L = .2126 * r + .7152 * g + .0722 * b;
  root.style.setProperty('--c', h); root.style.setProperty('--ci', 1.05 / (L + .05) >= (L + .05) / .05 ? '#ffffff' : '#000000');
}
/* films: one in the opening, one beside the steps */
const films = [], FD = { chair: DATA.chair, film: DATA.film };
const newFilm = (el, o) => { const f = new Film(el, FD, { scenes: SCENES, ...o }); films.push(f); f.kit.colour(colour); f.kit.seat(seat); return f; };
guard('opening', () => when3D($('#hero-film'), () => { const f = newFilm($('#hero-film'), { loop: true }); f.load('overview', { at: reduced ? SCENES.overview.still || 0 : 0 }); window.__hero = f; }));
guard('steps', () => {
  const S = $$('.step'), box = $('#step-film'), play = $('#film-play'), scrub = $('#film-scrub'), ticks = $('#film-ticks'), cap = $('#film-cap'), stepName = $('#film-step'), centre = $('#film-centre'), prev = $('#film-prev'), next = $('#film-next');
  const ids = S.map(s => s.dataset.step), title = i => $('h3', S[i]).textContent; let film = null, cur = -1, read = -1, held = false, fresh = false;      // cur: step whose film is loaded, read: step that is being read
  const go = i => { if (S[i]) S[i].scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' }); };
  const mark = (i, n) => { $$('.do li.now').forEach(l => l.classList.remove('now')); if (n >= 0) $$('.do ol > li', S[i])[n]?.classList.add('now'); };
  const setStep = (i, run = true) => {
    const sc = SCENES[ids[i]]; if (i === cur || !film || !sc) return; cur = i; held = fresh = false; stepName.textContent = `Step ${i + 1}: ${title(i)}`;
    film.load(ids[i], { play: false }); ticks.replaceChildren(...film.d.map(d => { const t = document.createElement('i'); t.style.flex = d; return t; })); if (reduced) film.seek(film.d[0] - .01); else if (run) film.play(); prev.disabled = i === 0; next.disabled = i === S.length - 1;
  };
  /* the numbers of the instructions become buttons that show that moment */
  S.forEach((s, i) => { const sc = SCENES[ids[i]]; if (!sc || !hasGL) return; $$('.do ol > li', s).forEach((li, n) => {
    const at = sc.beats.findIndex(b => b.li === n); if (at < 0) return; const b = document.createElement('button'), q = document.createElement('span'); b.type = 'button'; b.className = 'no'; q.textContent = n + 1; b.append(q); b.setAttribute('aria-label', `Show instruction ${n + 1} in the film`);
    b.addEventListener('click', () => { if (!film) return; if (cur !== i) setStep(i, false); film.toBeat(at); }); li.classList.add('film-li'); li.prepend(b); }); });
  const tick = f => {
    if (!f.scene) return; const end = f.t >= f.total - .02; if (!held) scrub.value = f.t / f.total * 1000; const say = `${Math.round(f.t)} of ${Math.round(f.total)} seconds, ${cap.textContent}`; if (scrub.dataset.say !== say) { scrub.dataset.say = say; scrub.setAttribute('aria-valuetext', say); } const st = f.playing ? 'on' : end ? 'end' : 'off'; if (play.dataset.s !== st) { play.dataset.s = st; play.setAttribute('aria-label', f.playing ? 'Pause' : end ? 'Play again' : 'Play'); }
    [...ticks.children].forEach((t, i) => t.style.setProperty('--p', Math.max(0, Math.min(1, (f.t - f.starts[i]) / f.d[i])).toFixed(3))); centre.hidden = f.auto; };
  /* the film belongs to the step that is being read */
  let wait = 0; const follow = () => {
    wait = 0; if (!film) return; const pl = $('#player').getBoundingClientRect(), line = innerWidth <= 900 ? pl.bottom + (innerHeight - pl.bottom) * .3 : innerHeight * .42; let i = 0;
    S.forEach((s, k) => { if (s.getBoundingClientRect().top < line) i = k; }); if (pl.bottom <= 60 || pl.top >= innerHeight) return;
    if (i !== read) { read = i; if (i !== cur) { setStep(i); return; } } if (fresh && i === cur && pl.top < innerHeight * .6) { fresh = false; if (!reduced) film.play(); } };
  when3D(box, () => { film = newFilm(box, { onbeat: (f, i) => { const b = f.scene.beats[i]; cap.textContent = b.cap; mark(cur, b.li ?? -1); }, ontick: tick }); window.__film = film; film.stage.c.addEventListener('start', () => { centre.hidden = false; }); follow(); if (cur < 0) { setStep(0, false); fresh = true; } });
  play.addEventListener('click', () => { if (film) film.playing ? film.pause() : film.play(); }); centre.addEventListener('click', () => { film.recentre(); centre.hidden = true; play.focus({ preventScroll: true }); }); prev.addEventListener('click', () => go(cur - 1)); next.addEventListener('click', () => go(cur + 1));
  scrub.addEventListener('pointerdown', () => { held = true; }); for (const ev of ['pointerup', 'pointercancel']) addEventListener(ev, () => { held = false; });
  scrub.addEventListener('keydown', e => { const d = { ArrowLeft: -1, ArrowDown: -1, ArrowRight: 1, ArrowUp: 1 }[e.key]; if (!d || !film?.scene) return; e.preventDefault(); film.pause(); film.recentre(); film.seek(film.t + d); }); scrub.addEventListener('input', () => { if (!film?.scene) return; const v = +scrub.value; film.pause(); film.recentre(); film.seek(v / 1000 * film.total); });
  const later = () => { wait ||= requestAnimationFrame(follow); }; addEventListener('scroll', later, { passive: true }); addEventListener('resize', later);
  const seen = () => { const box_ = s => $('.tick input', s), d = S.filter(s => box_(s).checked).length; $$('[data-done]').forEach(e => { e.textContent = d ? `${d} of ${S.length} steps done` : ''; }); S.forEach(s => s.classList.toggle('did', box_(s).checked)); const n = S.findIndex(s => !box_(s).checked), b = $('#start'); if (b) { b.textContent = !d ? 'Start with step 1' : n < 0 ? 'All steps done' : `Go on with step ${n + 1}`; b.href = '#' + S[n < 0 ? S.length - 1 : n].id; } };
  document.addEventListener('ticks', seen);
});
/* the reference sections are open for readers without scripts; with scripts they fold up, and a link opens the one it points to */
guard('folds', () => {
  const at = h => { try { return h && h.length > 1 ? $(h) : null; } catch { return null; } }, open = h => { const t = at(h), f = t && t.closest('details'); if (f) f.open = true; return t; };
  $$('details.fold').forEach(f => { f.open = false; }); if (innerWidth <= 900) $$('details.list').forEach(f => { f.open = false; });
  let shut = []; addEventListener('beforeprint', () => { shut = $$('details:not([open])'); shut.forEach(d => { d.open = true; }); }); addEventListener('afterprint', () => { shut.forEach(d => { d.open = false; }); shut = []; }); if (location.hash) { const t = open(location.hash); if (t) requestAnimationFrame(() => t.scrollIntoView()); }
  document.addEventListener('click', e => { const a = e.target.closest('a[href^="#"]'); if (a) open(a.hash); }); addEventListener('hashchange', () => open(location.hash));
});

guard('colour', () => {
  const el = $('#colour-stage'); if (!el) return;
  when3D(el, () => { const st = new Stage(el, { from: [-1.35, .95, 2.35], target: [0, .4, 0], fov: 25 }); join(new Chair(st, DATA.chair)); });
  $$('[data-colour]').forEach(b => b.addEventListener('click', () => setColour(b.dataset.colour)));
});

guard('explorer', () => { const list = $('#part-list'), spec = $('#part-spec'); const P = DATA.parts; let ch = null, cur = null, iso = false;
  when3D($('#ex-stage'), () => { const el = $('#ex-stage'), st = new Stage(el, { from: [1.5, 1.1, 2.6], target: [0, .4, 0], fov: 26 }); ch = join(new Chair(st, DATA.chair)); ch.explode = $('#explode').value / 100; ch.update(); if ($('#finish [aria-pressed=true]')?.dataset.f === 'natural') ch.finish('natural'); ch.select(cur); if (iso) ch.ghost(idsOf(cur), true); let down = null; const cv = st.r.domElement; cv.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]); cv.addEventListener('pointerup', e => { if (down && Math.hypot(e.clientX - down[0], e.clientY - down[1]) < 6) { const id = ch.pick(e); if (id) show(id.startsWith('H01') ? 'H01' : /^H0[2-7]_/.test(id) ? 'H02_H07' : id); } }); window.__ch = ch; });
  const show = id => { cur = id; $$('button', list).forEach(b => b.setAttribute('aria-pressed', b.dataset.id === id)); const p = P.find(x => x.id === id); if (!p) return; $('#part-title').textContent = `${p.id.replace('_', ' to ')} ${p.name}`; const even = $('[data-seat=even]')?.getAttribute('aria-pressed') === 'true'; spec.replaceChildren(...((even && p.specE) || p.spec).flatMap(([k, v]) => { const a = document.createElement('dt'), b = document.createElement('dd'); a.textContent = k; b.textContent = v; return [a, b]; })); ch?.select(id); if (iso) ch?.ghost(idsOf(id), true); };
  document.addEventListener('seatform', () => { if (cur === 'P12') show(cur); }); const idsOf = id => id === 'H01' ? DATA.chair.parts.map(p => p.id).filter(i => i.startsWith('H01')) : id === 'H02_H07' ? DATA.chair.parts.map(p => p.id).filter(i => /^H0[2-7]_/.test(i)) : [id];
  list.addEventListener('click', e => { const b = e.target.closest('button'); if (b) show(b.dataset.id); }); show('P01');
  const x = $('#explode'); x.addEventListener('input', () => { if (ch) { ch.explode = x.value / 100; ch.update(); } }); $('#explode-play').addEventListener('click', () => { const a = +x.value, b = a > 50 ? 0 : 100; anim(a, b, 2200, v => { x.value = v; if (ch) { ch.explode = v / 100; ch.update(); } }); });
  $$('#finish button').forEach(b => b.addEventListener('click', () => { $$('#finish button').forEach(q => q.setAttribute('aria-pressed', q === b)); ch?.finish(b.dataset.f === 'paint' ? (colour === 'natural' ? DATA.colours[0].fin : colour) : b.dataset.f); if (iso) ch?.ghost(idsOf(cur), true); }));
  $('#isolate').addEventListener('click', e => { iso = !iso; e.currentTarget.setAttribute('aria-pressed', iso); ch?.ghost(idsOf(cur), iso); }); });

setColour(colour);
const setSeat = f => { seat = f; store.set('seat', f); chairs.forEach(c => c.seat(f)); films.forEach(q => q.kit.seat(f)); $$('[data-seat]').forEach(b => b.setAttribute('aria-pressed', b.dataset.seat === f)); const m = $('#mail-seat'); if (m) m.textContent = DATA.seats[f]; document.dispatchEvent(new Event('seatform')); };
guard('seat', () => { $$('[data-seat]').forEach(b => b.addEventListener('click', () => setSeat(b.dataset.seat))); setSeat(seat); });
guard('copy', () => $$('[data-copy]').forEach(b => b.addEventListener('click', async () => {
  const el = $(b.dataset.copy), t = el.innerText; let done = false;
  try { await navigator.clipboard.writeText(t); done = true; } catch { const r = document.createRange(); r.selectNodeContents(el); const s = getSelection(); s.empty(); s.addRange(r); try { done = document.execCommand('copy'); } catch { /* the text stays selected for a manual copy */ } }
  const old = b.textContent; b.textContent = done ? 'Copied' : 'Text selected, copy it now'; setTimeout(() => { b.textContent = old; }, 2200);
})));

guard('joints', () => { const box = $('#joint-svg'), sel = $('#joint-sel'); const draw = () => jointSection(box, DATA.chair, sel.value, $('#joint-text')); sel.addEventListener('change', draw); draw(); let w = box.clientWidth < 620; addEventListener('resize', () => { const n = box.clientWidth < 620; if (n !== w) { w = n; draw(); } }); });
guard('stability', () => stability(DATA));
guard('region', () => {      // the country for the shop links: saved choice, else a guess from the language of the browser
  const P = $$('select[data-region]'); if (!P.length) return; const l = (navigator.language || '').toLowerCase(), cc = l.split('-')[1];
  const guess = { us: 'us', ca: 'ca', gb: 'uk', ie: 'eu', au: 'au', nz: 'nz' }[cc] || (/^(de|fr|nl|da|it|es|pt|sv|fi|pl|cs|sk|hu|el|ro|bg|hr|sl|et|lv|lt)\b/.test(l) && !/-(br|mx|ar|co|cl|pe)$/.test(l) ? 'eu' : 'us');
  const set = r => { P.forEach(s => { s.value = r; }); $$('.rg').forEach(e => e.toggleAttribute('data-on', e.dataset.r === r)); }, saved = store.get('region');
  P.forEach(s => s.addEventListener('change', () => { const y = s.getBoundingClientRect().top; store.set('region', s.value); set(s.value); scrollBy(0, s.getBoundingClientRect().top - y); })); set([...P[0].options].some(o => o.value === saved) ? saved : guess);
});
guard('checks', () => $$('input[data-k]').forEach(i => { i.checked = store.get(i.dataset.k) === '1'; i.addEventListener('change', () => { store.set(i.dataset.k, i.checked ? '1' : '0'); count(); }); }));
const count = () => { document.dispatchEvent(new Event('ticks')); $$('[data-count]').forEach(c => { const a = $$('input[data-k]', $(c.dataset.count)); c.textContent = `${a.filter(i => i.checked).length} of ${a.length} done`; }); }; count();
// Scoped to #need so clearing shopping ticks never wipes Steps 1-12 or Arrival checklist!
$('#reset-checks')?.addEventListener('click', () => { $$('#need input[data-k]').forEach(i => { i.checked = false; store.set(i.dataset.k, '0'); }); count(); });
guard('gap', () => { const g = $('#gap-sel'); g.addEventListener('change', () => { $$('[data-gap]').forEach(t => { t.textContent = (+g.value).toFixed(1); }); $$('[data-gapin]').forEach(i => { i.dataset.nom = g.value; i.dispatchEvent(new Event('input')); }); }); });
guard('measure', () => {
  const gapIns = $$('[data-gapin]');
  const judgeOne = i => {
    const out = i.closest('tr').querySelector('.res'), v = parseFloat(i.value);
    if (!isFinite(v)) { out.textContent = ''; out.className = 'res'; return; }
    const dp = +i.dataset.dp || 1, d = v - +(+i.dataset.nom).toFixed(dp);
    let ok = Math.abs(d) <= +i.dataset.tol + 1e-4, msg = (d >= 0 ? '+' : '') + d.toFixed(dp);
    if (i.dataset.min != null && v < +i.dataset.min - 1e-6) { ok = false; msg += ' (cannot be negative)'; }
    else if (ok && i.hasAttribute('data-gapin') && gapIns.length === 2) {
      const a = parseFloat(gapIns[0].value), b = parseFloat(gapIns[1].value);
      if (isFinite(a) && isFinite(b) && Math.abs(a - b) > 0.4 + 1e-4) { ok = false; msg += ` (front/rear differ by ${Math.abs(a - b).toFixed(1)} > 0.4)`; }
    }
    out.textContent = msg + (ok ? ' in tolerance' : ' out of tolerance'); out.className = 'res ' + (ok ? 'pass' : 'fail');
  };
  $$('[data-nom]').forEach(i => i.addEventListener('input', () => { if (i.hasAttribute('data-gapin')) gapIns.forEach(judgeOne); else judgeOne(i); }));
});
guard('keep', () => {      // measured values and the choice of wood stay in this browser, and are judged again after a reload or a step back
  const N = $$('[data-nom]'), g = $('#gap-sel'), again = () => { g.dispatchEvent(new Event('change')); N.forEach(i => i.dispatchEvent(new Event('input'))); };
  const old = store.get('gap'); if (old && [...g.options].some(o => o.text === old)) g.selectedIndex = [...g.options].findIndex(o => o.text === old); N.forEach((i, n) => { const v = store.get('m' + n); if (v) i.value = v; i.addEventListener('input', () => store.set('m' + n, i.value)); }); g.addEventListener('change', () => store.set('gap', g.selectedOptions[0].text));
  again(); addEventListener('pageshow', again); $('#reset-sheet')?.addEventListener('click', () => { N.forEach(i => { i.value = ''; }); again(); });
});

guard('fe', () => { const F = DATA.fe, el = $('#fe-stage'); if (!F) return; when3D(el, () => { const st = new Stage(el, { from: [1.25, .85, 2.25], target: [0, .38, 0], fov: 26 }); const b = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
  const q = (s, k) => { const a = new Int16Array(b(s)), o = new Float32Array(a.length); for (let i = 0; i < a.length; i++) o[i] = a[i] * k; return o; };
  const stops = [[0, 22, 62, 118], [.25, 92, 140, 186], [.5, 226, 225, 220], [.75, 222, 132, 88], [1, 158, 38, 20]], lin = c => { c /= 255; return c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4; };
  const ramp = t => { t = Math.max(0, Math.min(1, t)); let i = 0; while (i < stops.length - 2 && t > stops[i + 1][0]) i++; const a = stops[i], c = stops[i + 1], k = (t - a[0]) / (c[0] - a[0]); return [1, 2, 3].map(j => lin(a[j] + (c[j] - a[j]) * k)); };
  $('#fe-ramp').style.background = `linear-gradient(90deg,${stops.map(s => `rgb(${s.slice(1).join(',')}) ${s[0] * 100}%`).join(',')})`;
  const mesh = { x: q(F.x, F.kx), t: F.t32 ? new Uint32Array(b(F.t)) : new Uint16Array(b(F.t)) }, v = new FEView(st, mesh, ramp), sel = $('#fe-case'), mag = $('#fe-mag'); const cases = F.cases.map(c => ({ ...c, u: q(c.u, c.ku), sr: q(c.s, c.ks) })); const span = F.hi - F.lo;
  cases.forEach(c => { c.s = c.sr.map(x => (x - F.lo) / span); }); const show = () => { const c = cases[+sel.value]; v.setCase(c); $('#fe-note').textContent = c.note; $('#fe-worst').textContent = `Largest bending moment: ${c.worstNm.toFixed(0)} N·m, in joint ${c.worst}`; magf(); }, magf = () => { v.mag = +mag.value; $('#fe-mag-out').textContent = `Movement drawn ${mag.value} times larger. Real maximum: ${cases[+sel.value].umax.toFixed(1)} mm`; v.apply(); };
  sel.addEventListener('change', show); mag.addEventListener('input', magf); show(); let play = false, t0 = 0; $('#fe-play').addEventListener('click', e => { play = !play; t0 = performance.now(); e.currentTarget.setAttribute('aria-pressed', play); if (!play) { v.phase = 1; v.apply(); } }); st.hooks.push(() => { if (play) { v.phase = .5 - .5 * Math.cos((performance.now() - t0) / 700); v.apply(); } }); window.__fe = v; }); });

guard('nav', () => { const L = $$('nav.top a[href^="#"]').filter(a => a.hash.length > 1), map = new Map(L.map(a => [$(a.hash), a])); const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { L.forEach(a => a.removeAttribute('aria-current')); const a = map.get(e.target); if (a) { a.setAttribute('aria-current', 'true'); a.parentElement.scrollTo({ left: a.offsetLeft - 60, behavior: reduced ? 'auto' : 'smooth' }); } } }), { rootMargin: '-45% 0px -50% 0px' }); map.forEach((_, s) => s && io.observe(s)); });
$$('.stack').forEach(t => { const h = [...t.rows[0].cells].map(c => c.textContent); [...t.tBodies[0].rows].forEach(r => [...r.cells].forEach((c, i) => c.dataset.l = h[i])); });
root.classList.remove('boot', 'simple'); root.classList.add('ready');      // everything is wired up: leave the simple view
