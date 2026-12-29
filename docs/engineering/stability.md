# Stability of the free-standing chair

Can the chair tip over, in which direction, and how easily? This document treats the chair as a rigid body on a hard floor without stops. The strength of the chair is in `structure.md`.

Calculated for the confirmed lean of 10.0 degrees, flat-cut 10.0 degree floor-parallel feet, joinery version 3 (milled ash loose twin tenons + structural epoxy) and the wedge seat of FRAMA's 3D file with `src/stability.py`. The other seat form, an even board, changes almost nothing (section 5). All results are in `fea/global/stability.json`. This is a calculation, not a test and not a certificate.

Sides: "left" and "right" in the drawings mean seen from the front. The chair leans to the viewer's right. For the person sitting in it, that is the **left** side. This document says "lean side" (viewer's right, sitter's left) and "other side".

## 1. Result in short

1. **The chair fails two of the six EN 1022:2023 stability cases by calculation: sideways towards the lean side (short by 12.1 N·m) and the front corner on the lean side (short by 3.1 N·m).** The other four cases pass. The cause is the shape: the lean carries the seat beyond the feet on that side. Better joints or better wood do not change it, and cutting the feet flat parallel to the floor leaves the lean-side overhang virtually unchanged (+0.7 mm wider on the lean side, +27.7 mm wider on the other side).
2. A person sitting normally does not tip the chair. An 80 kg person in the middle of the seat can move their centre of gravity 134 mm towards the lean side before the chair tips, and 298 mm towards the other side.
3. **Be careful on the sitter's left.** Nobody should sit on, lean on, push down on or stand near that edge. On the empty chair, a push down of 92 N (about 9.4 kg) on the outer edge of the lean-side rail is enough to tip it.
4. No vertical load on the seat can tip the chair forwards, backwards or to the other side, because the seat does not reach beyond the feet there.
5. **Limit for sitting: at most 60 mm off the middle towards the lean side.** This is about half of the distance at which the chair would start to tip in everyday use (119 mm).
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
| Mass | 5.54 kg | calculated from the CAD solids at 690 kg/m³, the mean density of ash at 12 % moisture |
| Centre of gravity | X 2.5, Y 393.6, Z -21.6 mm | calculated |
| Feet | bevel-cut 10.0 degrees parallel to the floor (`30.5 x 30 mm` flat bearing pad per foot, `28.5 x 28 mm` inside the 1 mm edge break) | Version 3 design change so the chair bears flat without denting wood floors and accepts `25 x 25 mm` square felt pads |
| Contact envelope of the feet | X -271.1 mm (other side) to X +133.1 mm (lean side), Z -199 to +199 mm | calculated, inside the 1 mm rounded foot arris |
| Seat centre, point A | X 7.8, Y 435.6, Z 5 mm | calculated |
| Lean-side outer frame face at seat height | X 210.4 mm | calculated, 77 mm beyond the foot line |
| Lean-side edge of the seat panel | X 180.9 mm | calculated, 48 mm beyond the foot line |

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
| 60 | 137 | 119 | 128 | **60** | 304 |
| 70 | 136 | 119 | 125 | **60** | 301 |
| 80 | 134 | 119 | 123 | **60** | 298 |
| 90 | 133 | 119 | 121 | **60** | 296 |
| 100 | 133 | 119 | 119 | **60** | 294 |
| 110 | 132 | 119 | 117 | **60** | 293 |

- The offset is the distance of the person's centre of gravity from the middle of the seat, not the distance they slide.
- "Everyday effects" are a 20 N sideways push at seat height, a floor slope of 4 mm per metre, and the elastic sway of the frame (flat-cut feet do not crush a knife edge).
- "Carpet" is a spring of 100 N/mm under each foot (assumed).
- **The limit to use is 60 mm, in every document of this package.** It is the everyday limit divided by almost 2 (1.98). The reserve is a choice, not a value from a standard. An earlier version said about 80 mm, that is the everyday limit divided by 1.5. This is withdrawn.
- The limit hardly depends on body weight, because the chair is light compared with the person.

## 5. EN 1022:2023 by calculation

![View from above with the test load points](fig_stab_plan.png)

Loads and load points come from `research/02_standards.md`, section 4. The feet are stopped from sliding but can lift. The load-bearing edge is taken as the outer face of the frame, as section 4 of that document reads the definition in the standard.

| Test | Load | Load point X, Z in mm | Restoring, N·m | Overturning, N·m | Margin, N·m | Result |
|---|---|---|---|---|---|---|
| Forwards, 7.3.1 | 600 N down, 20 N forwards | 7.8, 140 | 38.7 | 0 | +38.7 | pass |
| Corner, lean side, 7.3.3 | 300 N down | 167.2, 158.4 | 7.1 | 10.2 | **-3.1** | **fail** |
| Corner, other side, 7.3.3 | 300 N down | -151.6, 158.4 | 24.2 | 0 | +24.2 | pass |
| Sideways, lean side, 7.3.4 | 600 N down, 20 N outwards | 150.4, 5 | 7.1 | 19.2 | **-12.1** | **fail** |
| Sideways, other side, 7.3.4 | 600 N down, 20 N outwards | -134.8, 5 | 88.0 | 0 | +88.0 | pass |
| Rearwards, 7.3.6 | 600 N down, 161 N backwards at Y 735.6 | 7.8, 5 | 132.0 | 118.6 | +13.4 | pass |

"Restoring" and "overturning" are the net parts of each force about the tipping edge. Where a load holds the chair down, its push is already subtracted.

Why the lean side fails, by hand: the test load stands 60 mm inside the frame edge, at X = 210.4 - 60 = 150.4 mm. The flat right-hand feet end at X = 133.1 mm. The 600 N therefore act 17.3 mm outside the feet and turn the chair over with 600 × 0.0173 = 10.4 N·m. The 20 N push at 436 mm height adds 8.7 N·m. The chair's own weight holds back only 54.4 N × 0.131 m = 7.1 N·m.

How firm is this result?

- **It does not depend on wood density.** For 577, 690 and 803 kg/m³ the sideways margin stays around -13.3, -12.1 and -10.9 N·m, and the corner margin stays negative.
- **It does not depend on the 0.5 degree question.** At 9.5 degrees both lean-side cases still fail.
- **It does depend on how a test laboratory measures the 60 mm.** Measured from the edge of the seat panel instead of the frame, both cases pass narrowly. The standard's wording favours the frame. Only a laboratory can settle this.
- The original FRAMA chair has the same lean geometry in the manufacturer model, so it should show the same behaviour. No published EN 1022 report for it was found.

### The even seat board

FRAMA's product photo shows an even seat board (measured about 27.5 to 28 mm thick), FRAMA's 3D file a wedge. The even board calculated here is 29.46 mm thick, so that its top stays flush with both side rails. The builder chooses. Only the seat, part P12, differs. The seat top, the frame and the flat-cut feet are the same. Calculated with `src/global_seat_even.py`:

| | Wedge (default) | Even board | Change |
|---|---|---|---|
| Thickness, left and right end | 29.54 and 34.75 mm | 29.46 mm | |
| Mass of the seat | 2.53 kg | 2.33 kg | -0.21 kg |
| Mass of the chair | 5.54 kg | 5.34 kg | -0.21 kg |
| Centre of gravity X, Y, Z | 2.5, 393.6, -21.6 mm | 0.3, 393.1, -22.5 mm | 2 mm away from the lean side, 1 mm to the rear |
| Sideways, lean side, 7.3.4 | -12.1 N·m, **fail** | -12.2 N·m, **fail** | -0.1 |
| Corner, lean side, 7.3.3 | -3.1 N·m, **fail** | -3.3 N·m, **fail** | -0.2 |
| Sideways, other side, 7.3.4 | +88.0 N·m | +87.3 N·m | -0.7 |
| Corner, other side, 7.3.3 | +24.2 N·m | +23.8 N·m | -0.4 |
| Forwards, 7.3.1 | +38.7 N·m | +38.3 N·m | -0.4 |
| Rearwards, 7.3.6 | +13.4 N·m | +13.0 N·m | -0.4 |
| Tipping limit for 80 kg towards the lean side | 134 mm | 134 mm | |
| Push down on the lean-side rail edge that tips the empty chair | 92 N | 90 N | |

**The choice of the seat does not change the stability result.** The same two cases fail by almost the same amount, and the limit of 60 mm stays. The even board is lighter, so it holds the chair down a little less. At the same time its centre of gravity lies a little further from the lean side. The two effects nearly cancel.

## 6. Floor friction

**Does the leaning frame need friction to stand? No.** In the solid model the chair was loaded with 1300 N on feet that slide freely. The sum of the horizontal floor forces is 0.0 N at every foot, and the chair stands. Only vertical forces act on the four feet, and four vertical forces balance any vertical load whose line falls between the feet. The frame moves 1.9 mm sideways at seat height while it bends.

If the feet are held, small horizontal forces appear because the frame wants to spread a little: at most 6 N per foot under 800 N, which is under 5 % of the vertical foot load. Any floor provides that.

**Sliding or tipping?** A sideways push at seat height tips the chair if the floor grips, and slides it if the floor is smooth. The change is at these friction values:

| Direction | Chair with 80 kg person | Empty chair |
|---|---|---|
| Lean side | 0.29 | 0.30 |
| Rear | 0.46 | |
| Front | 0.45 | |
| Other side | 0.64 | |

Wood on oak parquet is about 0.40 (0.20 to 0.60) and on tiles about 0.35 (0.20 to 0.50), both inferred values from `research/03_material_ash.md`, section 3. So a push towards the lean side normally tips the chair, while a push in the other directions often slides it first. Rubber pads raise friction and make tipping more likely. Smooth felt pads lower it.

## 7. Flat-cut foot contact, soft floors, uneven floors

**Flat-cut bearing pad.** In version 3 all four feet are bevel-cut 10.0 degrees parallel to the floor (`30.5 x 30 mm` full face, `28.5 x 28 mm` = 797 mm² inside the 1 mm edge break). Under a peak 970 N foot load the mean bearing pressure is 1.2 MPa (0.55 MPa at 440 N), well below the ~8 MPa across-grain crushing limit of an oak floor. Earlier square-cut knife-edge feet would dent hardwood floors and peel off felt pads. Stick one **25 x 25 mm square self-adhesive felt pad (2 to 3 mm thick)** squarely centred on each flat foot face (assembly guide, step 11).

**Soft floor.** With springs of 50, 100, 200, 500 and 5000 N/mm under each foot, the tipping limit for 80 kg towards the lean side drops on thick carpet by about 10 %.

**Floor slope.** A slope of 4 mm per metre down towards the lean side costs about 3 mm of margin.

**Leg length and rocking.** The frame resists twisting with 39 N per mm at one foot (beam model with joint stiffness in the middle of the range used in `structure.md`, section 12).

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
| A. Keep the 10.0 degree silhouette, cut feet flat, know the weak side, place the chair well | none | recommended for a private chair that matches the original silhouette without denting floors |
| B. Move the foot line on the lean side outwards | 18.5 mm | both failing cases then pass with nothing to spare. Needs a flat foot plate or runner that projects under the overhanging leg. Stays inside the outline of the chair seen from above, but is visible at floor level |
| C. Reduce the lean | to about 7.4 degrees or less | clearly visible, contradicts the confirmed 10.0 degrees and the product name |
| D. Add weight at the feet on the other side | 3.1 kg over the foot line | about 390 cm³ of steel, nearly half the volume of the rear leg on that side. Not practical inside 30 × 30 mm legs |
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
