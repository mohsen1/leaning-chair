# How to write a step film

One file per step: `scenes/<id>.js`. It exports `{ beats, draw }`. `scenes/left.js` is the model: read it first, then `film.js` (class `Kit`) and `props.js`.

**Every frame is drawn from scratch.** `draw(k, b, t)` gets the kit `k`, a progress function `b` and the time `t` in seconds. Before each frame everything is hidden and reset, so show what you need every time. Never keep state between frames, never use Math.random, Date or timers: films are scrubbed back and forth.

**Beats.** `{ d, li, cap, cam }`
- `d` seconds (2.5 to 5), whole film 18 to 32 s. The player stretches every beat by a fifth, and more if the caption is long; `pace: 1` in the scene switches that off
- `li` index (from 0) of the numbered instruction in the step text that this beat shows. Cover every instruction that can be shown. Several beats may share one `li`
- `cap` one short plain sentence, sentence case, no full stop at the end, no em dash, under 80 characters
- `cam` `[azimuth°, elevation°, distance mm, [x, y, z] mm]`, azimuth 0 = from the front (+Z), positive = from the right. Left out: stays as before. The engine glides from one to the next. Field of view 26°: the visible height is about 0.46 x distance. The picture is about 860 x 740 on a computer and 390 x 350 on a phone: fill it well, keep the action in the middle, nothing important near the edge. The upper left 60 px of the stage hold the caption: keep that corner quiet

**Progress.** `b(i)` = eased progress of beat i, 0 before it, 1 after it. `b(i, .2, .7)` = between 20 % and 70 % of the beat. `b(-1)` = last beat. A thing that appears in beat 2 and leaves in beat 4: `b(2, 0, .15) * (1 - b(4, .85, 1))`. `seg(x, a, z)`, `lerp`, `mix`, `E` (easings) come from film.js.

**Two spaces, millimetres.** *frame*: e across (0 = left posts, 370 = right posts), f up along the legs (left feet at 0, right feet at 65.24 = `k.H`), z depth (+185 = front, -185 = rear). The chair is axis-aligned there. *world*: X right, Y up, Z towards the viewer, floor or table at Y = 0.
`k.pose('lean'|'jig'|'stand'|'boardL'|'boardR'|'blocks')` puts the frame into the world: lean = finished chair on the floor, leaning 10°; jig = upright in the closing jig; stand = upright on the floor without jig; boardL/boardR = side frame lying on the jig board, outer face down; blocks = left side down on two blocks 100 mm high (`k.prop('blocks')`), feet to the left. `k.mixP(a, b, p, lift)` moves between two poses, `k.moved(pose, [x,y,z])`, `k.turned(pose, axis, degrees, point)`. `k.w([e,f,z], pose)` = world point of a frame point. `k.at('P03', [e,f,z])` = the same, but follows that part.

**Parts.** P01 rear post left, P02 rear post right, P03 front leg left, P04 front leg right, P05 front rail, P06 rear rail, P07 top rail, P08/P09 seat side rail left/right, P10/P11 low stretcher left/right, P12 seat, H01_D1..D3 loose tenons left (rear, middle, front), H01_D4..D6 right. Lists: LEFT, RIGHT, RAILS, DOM, SEAT (P12 + tenons), WOOD, ALL. "Left" is always as seen from the front.
`k.show(ids, alpha)`, `k.off(ids, [e,f,z])` moves them in frame directions (adds up), `k.set(ids, pose)` gives some parts another pose, `k.spin(ids, axis, degrees, point)`, `k.hi(ids, amount)` highlight.

**Joints.** J01 P05-P03, J02 P05-P04, J03 P06-P01, J04 P06-P02, J05 P07-P01, J06 P07-P02, J07 P08-P01, J08 P08-P03, J09 P09-P02, J10 P09-P04, J11 P10-P01, J12 P10-P03, J13 P11-P02, J14 P11-P04. `k.joints.J01` has the exact boxes. `k.glue(ids, amount, 'both'|'tenon'|'mortise')`, `k.beads(ids, amount)`.

**Jigs and clamps.** `k.board()`, `k.framed('closing'|'caulL'|'caulR'|'dummy_J01'|'dummy_J03'|'s_leg'|'s_rail'|'s_stub', alpha, [e,f,z] offset, pose)`, `k.gauge(alpha, dx)` (10° gauge against P04 of the leaning chair), `k.clamp(key, {a, b, side, reach, small, P}, p)`: p 0 away, 0.5 in place, 1 tight. Clamps for the closing jig: a [-15,442,176] b [385,442,176] with small:false and 18 mm added on both sides for the long cauls (a e = -33, b e = 403), side [0,0,1] in front, [0,0,-1] at the rear, in the middle use clamps(k, p) from closing_shared.js, because the stretchers block the straight way from below; top rail a [-15,785,-185] b [385,785,-185] side [0,0,-1].

**Finish.** Wood is bare by default. `k.hidden(p)` paints the hidden faces (step 6), so call `k.hidden()` in every later step, `k.tape(p)`, `k.wax(p)`, `k.paint(edge, dir, soft)` paints everything whose world position along dir is below edge; `k.paint()` = all painted.

**Notes in the picture.** `k.label(key, text, worldPoint, alpha, cls)` cls '', 'dim', 'good', 'bad', 'soft'. `k.dim(key, a, b, text, alpha, tickDirection)`, `k.arrow(key, from, to, alpha)`, `k.line(...)`, `k.readout('12.5 kg')` large figure in the lower right corner, `k.night(p)`, `k.cloud(key, 'dust'|'spray', from, dir, amount, t, options)` (option size: 13 close up, 34 for the whole chair). At most four labels at a time. Labels under 26 characters. Numbers only if they stand in the step text or in the assembly guide.

**Props.** `k.prop(name, alpha, key)` from props.js, in world millimetres, reset each frame: set position and rotation after the call. Use another key for a second copy. All films share one kit, and a thing is built once per key, so begin your own keys with the name of the scene. Missing something? Build it once with `k.make(key, (THREE, k) => group, alpha)` in your scene file. Do not edit film.js, props.js or other scenes.

**Look.** Calm and exact, like a good Danish instruction film. Things ease in and out, nothing bounces or flashes. One action at a time. Bare ash is pale, jigs are slate blue, clamps black, glue amber, dummies and arrows red. Parts must never pass through each other or through a jig: check the start and end of every move. What the film shows must match the written step exactly (order, direction, which part, which side).

**Look at it.** `cd manual/src && node film_shots.cjs <id> /abs/path/out.png [pictures per beat] [wide|phone] [beats]`, a few seconds each. Then open the picture. Check the middle of each move, not only the ends, and phone size as well.
