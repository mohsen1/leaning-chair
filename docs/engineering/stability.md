# Stability of the free-standing chair

Can the chair tip over, in which direction, and how easily? This document treats the chair as a rigid body on a hard floor without stops. The strength of the chair is in `structure.md`.

Calculated for the confirmed lean of 10.0 degrees, joinery version 2 (twin tenons) and the wedge seat of FRAMA's 3D file with `src/stability.py`. The other seat form, an even board, changes almost nothing (section 5). All results are in `fea/global/stability.json`. This is a calculation, not a test and not a certificate.

Sides: "left" and "right" in the drawings mean seen from the front. The chair leans to the viewer's right. For the person sitting in it, that is the **left** side. This document says "lean side" (viewer's right, sitter's left) and "other side".

## 1. Result in short

1. **The chair fails two of the six EN 1022:2023 stability cases by calculation: sideways towards the lean side (short by 12.6 N·m) and the front corner on the lean side (short by 3.3 N·m).** The other four cases pass. The cause is the shape: the lean carries the seat beyond the feet on that side. Better joints or better wood do not change it. The change to twin tenons did not change it either: mass and centre of gravity stayed the same within 10 g and 0.1 mm.
2. A person sitting normally does not tip the chair. An 80 kg person in the middle of the seat can move their centre of gravity 134 mm towards the lean side before the chair tips, and 268 mm towards the other side.
3. **Be careful on the sitter's left.** Nobody should sit on, lean on, push down on or stand near that edge. On the empty chair, a push down of 91 N (about 9 kg) on the outer edge of the lean-side rail is enough to tip it.
4. No vertical load on the seat can tip the chair forwards, backwards or to the other side, because the seat does not reach beyond the feet there.
5. **Limit for sitting: at most 60 mm off the middle towards the lean side.** This is about half of the distance at which the chair would start to tip in everyday use (117 mm).
6. The leaning frame does not need floor friction to stand. The lean loads the joints, not the floor (section 6).

![Front view with the foot line and the load points](fig_stab_front.png)

## 2. What this means in use

- Sit in the middle. **Stay within 60 mm of the middle towards the lean side.** This leaves a good reserve for any person from 60 to 110 kg.
- Do not sit sideways on the lean-side edge, and do not perch on that edge with one leg.
- Do not push yourself up with your left hand on the left edge of the seat after your weight has left the seat. Push on the middle, or on the table.
- Do not reach far down to the left while seated, for example to pick something up from the floor. Get up first.
- Do not stand on the chair. For an 80 kg person, a foot placed less than 40 mm from the lean-side edge of the seat panel tips it.
- Do not hang a heavy bag or coat on the lean-side rear leg. About 5 kg at its top end tips the empty chair.
- Do not let children climb on the lean side.
- If the chair stands beside a wall, put the lean side towards the wall. This takes away most of the risk without any change to the chair.

Tell guests which side leans. The lean is easy to see from the front and hard to feel while sitting.

## 3. Basis

| Item | Value | Status |
|---|---|---|
| Mass | 5.59 kg | calculated from the CAD solids at 690 kg/m³, the mean density of ash at 12 % moisture |
| Centre of gravity | X 2.5, Y 398.5, Z -21.5 mm | calculated |
| Feet | cut square to the legs, so each foot stands on its lower right edge | verified on the manufacturer model, photos agree |
| Contact lines of the feet | X -243.4 mm (other side) and X +132.4 mm (lean side), Z -199 to +199 mm | calculated, with the 1 mm rounded foot edge |
| Seat centre, point A | X 7.8, Y 440.8, Z 5 mm | calculated |
| Lean-side outer frame face at seat height | X 210.4 mm | calculated, 78 mm beyond the foot line |
| Lean-side edge of the seat panel | X 180.9 mm | calculated, 49 mm beyond the foot line |

X runs to the right seen from the front, Y up, Z to the front. The origin is the middle of the manufacturer model on the floor.

## 4. Tipping margin in every direction

![Tipping margin in every direction](fig_stab_polar.png)

Empty chair: distance from the centre of gravity to the foot line, tilt angle at which it falls over by itself, and horizontal push at seat height that starts to tip it. With a person: how far their centre of gravity can move from the middle of the seat, and the horizontal push at seat height that would tip chair and 80 kg person together. Angles are seen from above: 0 is the lean side, 90 is the front.

| Direction, degrees | Empty, mm | Empty, tilt in degrees | Empty, push N | 60 kg, mm | 80 kg, mm | 110 kg, mm | 80 kg, push N |
|---|---|---|---|---|---|---|---|
| 0 (lean side) | 130 | 18.1 | 16.2 | 137 | 134 | 131 | 238 |
| 15 | 134 | 18.6 | 16.7 | 141 | 138 | 136 | 246 |
| 30 | 150 | 20.6 | 18.7 | 158 | 154 | 151 | 275 |
| 45 | 184 | 24.7 | 22.9 | 193 | 189 | 185 | 336 |
| 60 | 255 | 32.6 | 31.7 | 248 | 242 | 237 | 430 |
| 75 | 228 | 29.8 | 28.4 | 222 | 217 | 212 | 386 |
| 90 (front) | 221 | 29.0 | 27.5 | 215 | 209 | 205 | 373 |
| 105 | 228 | 29.8 | 28.4 | 222 | 217 | 212 | 386 |
| 120 | 255 | 32.6 | 31.7 | 248 | 242 | 237 | 430 |
| 135 | 312 | 38.0 | 38.8 | 303 | 296 | 290 | 527 |
| 150 | 284 | 35.5 | 35.3 | 316 | 310 | 304 | 552 |
| 165 | 255 | 32.6 | 31.7 | 284 | 278 | 273 | 495 |
| 180 (other side) | 246 | 31.7 | 30.6 | 274 | 268 | 264 | 478 |
| 195 | 255 | 32.6 | 31.7 | 284 | 278 | 273 | 495 |
| 210 | 284 | 35.5 | 35.3 | 316 | 310 | 304 | 552 |
| 225 | 251 | 32.2 | 31.3 | 312 | 306 | 301 | 545 |
| 240 | 205 | 27.2 | 25.5 | 255 | 250 | 246 | 445 |
| 255 | 184 | 24.8 | 22.9 | 228 | 224 | 221 | 399 |
| 270 (rear) | 177 | 24.0 | 22.1 | 221 | 216 | 213 | 385 |
| 285 | 184 | 24.8 | 22.9 | 228 | 224 | 221 | 399 |
| 300 | 205 | 27.2 | 25.5 | 255 | 250 | 246 | 445 |
| 315 | 184 | 24.7 | 22.9 | 193 | 189 | 185 | 336 |
| 330 | 150 | 20.6 | 18.7 | 158 | 154 | 151 | 275 |
| 345 | 134 | 18.6 | 16.7 | 141 | 138 | 136 | 246 |

The values for every 5 degrees are in `fea/global/stability.json`. The empty chair needs only 16 N (about 1.6 kg) of sideways push at seat height to tip to the lean side, against 31 N to the other side. It is a light chair: the numbers for the other directions are ordinary.

### Safe offset towards the lean side

| Person, kg | Tipping limit, rigid chair and floor, mm | Limit with everyday effects, mm | Limit on carpet, mm | **Limit to use, mm** | Limit towards the other side, mm |
|---|---|---|---|---|---|
| 60 | 137 | 117 | 126 | **60** | 274 |
| 70 | 135 | 117 | 124 | **60** | 271 |
| 80 | 134 | 117 | 121 | **60** | 268 |
| 90 | 133 | 118 | 119 | **60** | 266 |
| 100 | 132 | 118 | 117 | **60** | 265 |
| 110 | 131 | 118 | 115 | **60** | 264 |

- The offset is the distance of the person's centre of gravity from the middle of the seat, not the distance they slide.
- "Everyday effects" are a 20 N sideways push at seat height, a floor slope of 4 mm per metre, the elastic sway of the frame, and 1 mm crushed at the foot edge.
- "Carpet" is a spring of 100 N/mm under each foot (assumed).
- **The limit to use is 60 mm, in every document of this package.** It is the everyday limit divided by almost 2 (1.95). The reserve is a choice, not a value from a standard. An earlier version said about 80 mm, that is the everyday limit divided by 1.5. This is withdrawn.
- The limit hardly depends on body weight, because the chair is light compared with the person.

## 5. EN 1022:2023 by calculation

![View from above with the test load points](fig_stab_plan.png)

Loads and load points come from `research/02_standards.md`, section 4. The feet are stopped from sliding but can lift. The load-bearing edge is taken as the outer face of the frame, as section 4 of that document reads the definition in the standard.

| Test | Load | Load point X, Z in mm | Restoring, N·m | Overturning, N·m | Margin, N·m | Result |
|---|---|---|---|---|---|---|
| Forwards, 7.3.1 | 600 N down, 20 N forwards | 7.8, 140 | 38.7 | 0 | +38.7 | pass |
| Corner, lean side, 7.3.3 | 300 N down | 167.2, 158.4 | 7.1 | 10.5 | **-3.3** | **fail** |
| Corner, other side, 7.3.3 | 300 N down | -151.6, 158.4 | 24.3 | 0 | +24.3 | pass |
| Sideways, lean side, 7.3.4 | 600 N down, 20 N outwards | 150.4, 5 | 7.1 | 19.7 | **-12.6** | **fail** |
| Sideways, other side, 7.3.4 | 600 N down, 20 N outwards | -134.8, 5 | 69.8 | 0 | +69.8 | pass |
| Rearwards, 7.3.6 | 600 N down, 160 N backwards at Y 740.8 | 7.8, 5 | 132.1 | 118.4 | +13.8 | pass |

"Restoring" and "overturning" are the net parts of each force about the tipping edge. Where a load holds the chair down, its push is already subtracted.

Why the lean side fails, by hand: the test load stands 60 mm inside the frame edge, at X = 210.4 - 60 = 150.4 mm. The feet end at X = 132.4 mm. The 600 N therefore act 18 mm outside the feet and turn the chair over with 600 × 0.018 = 10.8 N·m. The 20 N push at 441 mm height adds 8.8 N·m. The chair's own weight holds back only 54.9 N × 0.130 m = 7.1 N·m.

How firm is this result?

- **It does not depend on wood density.** For 577, 690 and 803 kg/m³ the sideways margin is -13.8, -12.6 and -11.4 N·m, the corner margin -4.5, -3.3 and -2.2 N·m.
- **It does not depend on the 0.5 degree question.** At 9.5 degrees the margins are -10.1 and -2.0 N·m, still a fail.
- **It does depend on how a test laboratory measures the 60 mm.** Measured from the edge of the seat panel instead of the frame, both cases pass narrowly (+5.2 and about +3 N·m). The standard's wording favours the frame. Only a laboratory can settle this.
- The original FRAMA chair has the same geometry in the manufacturer model, so it should show the same behaviour. No published EN 1022 report for it was found.

### The even seat board

FRAMA's product photo shows an even seat board (measured about 27.5 to 28 mm thick), FRAMA's 3D file a wedge. The even board calculated here is 29.5 mm thick, so that its top stays flush with both side rails. The builder chooses. Only the seat, part P12, differs. The seat top, the frame and the feet are the same. Calculated with `src/global_seat_even.py`:

| | Wedge (default) | Even board | Change |
|---|---|---|---|
| Thickness, left and right end | 29.5 and 34.75 mm | 29.5 mm | |
| Mass of the seat | 2.56 kg | 2.35 kg | -0.21 kg |
| Mass of the chair | 5.59 kg | 5.39 kg | -0.21 kg |
| Centre of gravity X, Y, Z | 2.5, 398.5, -21.5 mm | 0.3, 398.0, -22.4 mm | 2 mm away from the lean side, 1 mm to the rear |
| Sideways, lean side, 7.3.4 | -12.6 N·m, **fail** | -12.7 N·m, **fail** | -0.1 |
| Corner, lean side, 7.3.3 | -3.3 N·m, **fail** | -3.5 N·m, **fail** | -0.2 |
| Sideways, other side, 7.3.4 | +69.8 N·m | +69.2 N·m | -0.6 |
| Corner, other side, 7.3.3 | +24.3 N·m | +23.9 N·m | -0.4 |
| Forwards, 7.3.1 | +38.7 N·m | +38.3 N·m | -0.4 |
| Rearwards, 7.3.6 | +13.8 N·m | +13.4 N·m | -0.4 |
| Tipping limit for 80 kg towards the lean side | 134 mm | 133 mm | |
| Push down on the lean-side rail edge that tips the empty chair | 91 N | 89 N | |

**The choice of the seat does not change the stability result.** The same two cases fail by almost the same amount, and the limit of 60 mm stays. The even board is lighter, so it holds the chair down a little less. At the same time its centre of gravity lies a little further from the lean side. The two effects nearly cancel.

## 6. Floor friction

**Does the leaning frame need friction to stand? No.** In the solid model the chair was loaded with 1300 N on feet that slide freely. The sum of the horizontal floor forces is 0.0 N at every foot, and the chair stands. Only vertical forces act on the four feet, and four vertical forces balance any vertical load whose line falls between the feet. The frame moves 1.9 mm sideways at seat height while it bends.

If the feet are held, small horizontal forces appear because the frame wants to spread a little: at most 6 N per foot under 800 N, which is under 5 % of the vertical foot load. Any floor provides that.

**Sliding or tipping?** A sideways push at seat height tips the chair if the floor grips, and slides it if the floor is smooth. The change is at these friction values:

| Direction | Chair with 80 kg person | Empty chair |
|---|---|---|
| Lean side | 0.28 | 0.29 |
| Rear | 0.46 | |
| Front | 0.44 | |
| Other side | 0.57 | |

Wood on oak parquet is about 0.40 (0.20 to 0.60) and on tiles about 0.35 (0.20 to 0.50), both inferred values from `research/03_material_ash.md`, section 3. So a push towards the lean side normally tips the chair, while a push in the other directions often slides it first. Rubber pads raise friction and make tipping more likely. Smooth felt pads lower it.

## 7. Small foot contact, soft floors, uneven floors

**Contact strip.** Each foot stands on an edge, not on a face. The edge crushes until it carries the load: about 0.3 mm wide under 440 N and 0.7 mm under 970 N, taking 50 N/mm² for ash along the grain. An oak floor is softer than the foot across its grain (about 8 N/mm²) and would dent over a strip of about 2 to 4 mm. This moves the foot line by less than 1 mm on a hard floor and does not change any result above. It does mean that **the bare foot edge can mark a wooden floor**. Thin felt pads cut to the 28 mm foot width avoid this. Use 1 mm felt, 26 to 28 mm across, centred under the foot. It then ends 1 to 2 mm behind the standing edge (assembly guide, step 11).

**Soft floor.** With springs of 50, 100, 200, 500 and 5000 N/mm under each foot, the tipping limit for 80 kg towards the lean side is 118, 126, 130, 132 and 133 mm. On thick carpet the chair loses about 10 % of its margin.

**Floor slope.** A slope of 4 mm per metre down towards the lean side costs about 3 mm of margin.

**Leg length and rocking.** The frame resists twisting with 43 N per mm at one foot (beam model with joint stiffness in the middle of the range used in `structure.md`, section 12).

| Workshop accuracy | Gap under the fourth foot, half of all chairs | 95 % of all chairs |
|---|---|---|
| Good jig: angles 0.05 degrees, lengths 0.1 mm (standard deviation) | 0.16 mm or less | 0.45 mm or less |
| Ordinary: angles 0.1 degrees, lengths 0.2 mm | 0.31 mm or less | 0.91 mm or less |

- The empty chair closes a gap of about 0.2 mm by its own weight. Above that it rocks when empty.
- An 80 kg person closes about 3 mm. So the chair does not rock while someone sits in it, but the foot loads shift by 43 N per mm of gap and the joints get up to 1.6 N·m per mm in addition.
- Check the four feet on a flat plate after the final glue-up and take the long foot down by sanding. This is normal practice and invisible.
- A leg error does not change the tipping margin noticeably: 1 mm height difference between the two sides moves it by about 2 mm.

## 8. What it would take to pass (options only)

**No change has been made to the design.** Every option below changes the look, the weight or both.

| Option | Size needed | Remark |
|---|---|---|
| A. Keep the design, know the weak side, place the chair well | none | recommended for a private chair that has to match the original |
| B. Move the foot line on the lean side outwards | 19.3 mm | both failing cases then pass with nothing to spare. Needs a flat foot plate or runner that projects under the overhanging leg. Stays inside the outline of the chair seen from above, but is visible at floor level |
| C. Reduce the lean | to about 7.4 degrees or less | clearly visible, contradicts the confirmed 10.0 degrees and the product name |
| D. Add weight at the feet on the other side | 3.4 kg over the foot line | about 430 cm³ of steel, more than half the volume of the rear leg on that side. Not practical inside 30 × 30 mm legs |
| E. Fix the chair to the floor or a wall | one bracket | removes the problem, and the chair is no longer movable |

If the chair is ever sold, lent to the public or used in a restaurant, option A is not enough. A laboratory test to EN 1022 would then be needed.

## 9. Method, checks and limits

- Mass and centre of gravity come from the CAD solids with their joinery (`src/chair_cad.py`).
- For each direction the program finds where the resultant of all forces crosses the rectangle formed by the four foot edges. The EN 1022 cases compare moments about each of the four edges and take the worst.
- The sideways case was repeated by hand in section 5 and agrees within rounding.
- The solid model of `structure.md` gives the same foot loads as simple statics (S1: right-hand feet 866 N of 1300 N).
- Not included: a moving person, a swinging or thrown load, wear of the feet, a loose joint. A person who drops into the chair off centre adds sideways motion, so the margins above are for slow movement.
- The body is treated as a weight at one point. Where a real person's centre of gravity goes when reaching to the side was not modelled. The recommended limits are my judgement.

| Statement | Status |
|---|---|
| Loads and formula of EN 1022:2023 | verified in the sources listed in `research/02_standards.md`; the 60 mm distance is verified for the 2018 edition and inferred for 2023 |
| Load-bearing edge is the outer frame face | inferred from the definition in the standard |
| Fail towards the lean side | calculated, not tested |
| Friction values | inferred |
| Behaviour of the original FRAMA chair | inferred from the same geometry; no test report found |
