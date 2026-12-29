/* The video as a list of shots at 30 pictures a second. 120 beats per minute, so one beat is 15 pictures and every cut falls on a beat.
   film: [scene, first beat, part of it, last beat, part of it]     text: stays until the next shot that has one     zoom: [from, to] during the shot */
const pad = i => String(i).padStart(4, '0');
const RED = '#a9322b', SKY = '#a1d5ec', ROSE = '#f0a9a4', SAND = '#efe3cb', SUN = '#f0c232', LEAF = '#2a8a59', INK = '#1b1815';
export const SHOTS = [
  { n: 30, img: i => `v_black/${pad(Math.round(i * 1.4))}.png`, text: 'I wanted this chair', ink: '#fff', zoom: [1.05, 1] },
  { n: 30, img: i => `v_red/${pad(45 + Math.round(i * 1.4))}.png`, text: 'I wanted this chair\nin red.', ink: '#fff', keep: 1, zoom: [1.05, 1] },
  { n: 60, img: i => `v_turn/${pad(turn(i))}.png`, plain: 1, text: 'From the side, it looks like\nan ordinary chair.', ink: '#0d2233', zoom: [1.06, 1] },
  { n: 60, img: i => `v_turn/${pad(turn(60 + i))}.png`, plain: 1, text: 'From the front,\nit leans by ten degrees.', ink: '#0d2233', zoom: [1, 1.05] },
  { n: 60, film: ['check', 1, .04, 1, .97], bg: ROSE, fit: 1.2, y: 300, text: 'So I asked Claude to help me\nbuild one at home.', ink: INK, step: 1 },
  /* bass comes in: the work starts */
  { n: 30, film: ['dry', 2, .24, 2, .66], bg: SKY, fit: .85, text: 'Hidden twin tenons\nhold it together.', ink: '#0d2233', step: 3 },
  { n: 30, film: ['test', 4, .1, 4, .95], bg: SAND, fit: .95, y: 330, text: 'Nine test joints are loaded\nuntil they break.', ink: INK, step: 2 },
  { n: 45, film: ['test', 6, .75, 8, .12], bg: SAND, fit: .8, y: 330, step: 2 },
  { n: 30, film: ['left', 1, .3, 1, .8], bg: ROSE, fit: 1.05, y: 420, text: 'Each side frame is glued,\nclosed and clamped.', ink: INK, step: 4 },
  { n: 30, film: ['left', 2, .1, 3, .9], bg: SUN, fit: .88, step: 4 },
  { n: 30, film: ['left', 5, .05, 5, .8], bg: SUN, fit: .8, step: 4 },
  { n: 45, film: ['right', 2, .1, 5, .7], bg: SKY, fit: .92, step: 5 },
  /* the full band: the chair closes */
  { n: 30, film: ['seat', 7, .05, 7, .95], bg: LEAF, fit: .9, y: 300, text: 'Then the whole chair\ncloses in one move.', ink: '#fff', step: 6 },
  { n: 30, film: ['rehearse', 1, .1, 1, .95], bg: LEAF, fit: .92, step: 8 },
  { n: 30, film: ['rehearse', 2, .05, 2, .95], bg: LEAF, fit: .84, step: 8 },
  { n: 45, film: ['rehearse', 3, .05, 4, .8], bg: LEAF, fit: .92, step: 8 },
  { n: 30, film: ['rehearse', 5, .1, 6, .6], bg: SUN, fit: .95, y: 300, text: 'It spends a night\nin the jig.', ink: INK, step: 8 },
  { n: 30, film: ['rehearse', 7, .05, 7, .8], bg: SUN, fit: .85, step: 8 },
  { n: 75, film: ['stand', 1, .45, 3, .9], bg: SKY, fit: .85, text: 'Outside the jig,\nit leans by itself.', ink: '#0d2233', step: 9 },
  { n: 30, film: ['sand', 3, .15, 3, .9], bg: SAND, fit: 1.4, y: 430, text: 'It is sanded, then sprayed\nin thin coats of red.', ink: INK, step: 10 },
  { n: 30, film: ['finish', 3, .1, 3, .95], bg: SAND, fit: .85, step: 11 },
  { n: 30, film: ['finish', 5, .05, 5, .95], bg: SAND, fit: .8, step: 11 },
  { n: 45, film: ['load', 2, .1, 3, .8], bg: ROSE, fit: .95, y: 300, text: 'Weights test it\nbefore anyone sits down.', ink: INK, step: 12 },
  { n: 75, img: i => `v_red/${pad(105 + Math.round(59 * (1 - (1 - Math.min(1, i / 68)) ** 2)))}.png`, text: 'The plans are finished.\nNow I have to build it.', ink: '#fff', end: 1, zoom: [1.06, 1] },
];
/* picture of the turning chair: stands for a beat, turns for four, stands again */
function turn(i) { return Math.round(35 + 65 * Math.min(1, Math.max(0, (i - 15) / 65))); }
