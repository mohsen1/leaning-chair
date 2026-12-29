# Part specifications

One section per part. Left and right as seen from the front. Sizes in mm. The numbers come from the parametric CAD model.

**Coordinates.** The numbers use the machining zero point of each part, the same as in the STEP files, `cnc_tables.xlsx` and the drawings.
- Posts and legs: X = 0 at the foot, up along the grain. Y = 0 and Z = 0 are the two outer faces.
- Rails: look at the inner face with the top up. X = 0 is the **shoulder** on your left hand. Y = 0 outer face, Z = 0 top face, Z counts down.
- Seat: X to the right along the grain. The slots are given from the middle of the seat depth, see P12.

**Seat P12: choose first.** There are two versions, W (a wedge, as in the manufacturer's 3D file) and E (an even board, close to the manufacturer's product photos). Only one is made. No seat may be cut before the customer has chosen. All other parts, all joints and all slots in the side rails are the same for both.

**Twin tenons.** Every frame joint has two thin tenons side by side and two mortises. In the tables, a and b are the two members of a pair; a lies nearer to the outer face of the chair. All six types are drawn on sheet C95-18.

| Type | Joints | Tenons T x H x L | Mortises W x H x D | Centre distance | Rib / slot | Wood outer / inner side | Cutter |
|---|---|---|---|---|---|---|---|
| A | J02 J04 J06 J09 J11 J12 J13 J14 | 2 x (5.9 x 25.8 x 23) | 2 x (6 x 26 x 24) | 12 ±0.03 | 6 / 6.1 | 6 / 6 | 6 mm |
| B | J05 J10 | 2 x (5.9 x 19.8 x 23) | 2 x (6 x 20 x 24) | 12 ±0.03 | 6 / 6.1 | 6 / 6 | 6 mm |
| CA | J07 | 2 x (4.9 x 25.8 x 23) | 2 x (5 x 26 x 24) | 9 ±0.03 | 4 / 4.1 | 6 / 10 | 5 mm |
| CB | J01 | 2 x (4.9 x 19.8 x 23) | 2 x (5 x 20 x 24) | 9 ±0.03 | 4 / 4.1 | 6 / 10 | 5 mm |
| KA | J03 | 2 x (5.9 x 25.8 x 9) | 2 x (6 x 26 x 10) | 12 ±0.03 | 6 / 6.1 | 6 / 6 | 6 mm |
| KB | J08 | 2 x (5.9 x 19.8 x 9) | 2 x (6 x 20 x 10) | 12 ±0.03 | 6 / 6.1 | 6 / 6 | 6 mm |

A normal joint, B open leg end (7 mm of wood above), CA and CB long pair at a shared left-hand corner (2 mm off centre, towards the outer face), KA and KB short pair at the same corner. CB and KB lie at an open leg end.

**Same for all ash parts**

| Item | Value |
|---|---|
| Material | American white ash (Fraxinus americana), usually at 6 to 8 % wood moisture, or European ash (Fraxinus excelsior), 8 to 9 %. Equal substitutes. One kind for the whole chair, kiln-dried, sound, no knots within 40 of a joint |
| Section of the members | 30.00 ±0.10, all 11 members within 0.10 |
| Mortises, two per joint | width 6.00 or 5.00 +0.03/-0.02 each, length +0.10/0, depth +0.50/0, ends R3 or R2.5, position along the leg ±0.10, distance from the reference face ±0.05 |
| Tenons, two per joint | thickness 5.90 or 4.90 +0.03/-0.02 each, height 0/-0.10, length 0/-0.30, ends R2.95 or R2.45, or a chamfer of 2.5 or 2 x 45°, tips 0.8 x 45° |
| Centre distance of a pair | 12.00 or 9.00 ±0.03, on the mortises and on the tenons |
| Clearance | 0.10 in total for each tenon in thickness. **Accept from 0.05 to 0.15, measured.** 0.20 in height; the jigs need this play |
| Slot between two tenons | saw or mill it from the end of the rail, along its length, so that the bottom is flat into the corners. Cut from the side it needs square corners at the bottom, or the shoulder stays open |
| Mortise cutters | 6 mm and 5 mm upcut spiral, cutting length at least 25; ramp in, depth steps of at most half the diameter, clear the chips after each step (starting values) |
| Shoulders, foot ends | square within 0.05 over 30 (0.1°) |
| General tolerance | ISO 2768-m |
| Surface as delivered | planed and sanded P150, arrises sharp, no filler, no glue marks, raw |
| Surface before painting | P150 to P180 along the grain, raised fibres taken off, free arrises R1, sharp at the joint lines |
| Finish ordered | RAL 3020 Traffic red, sprayed opaque, open pores (grain texture stays visible), satin, thin clear satin coat. About 30 degrees gloss. Sand P320 between the coats. If the order names another colour, that colour replaces RAL 3020 |
| Order of painting | 1. Round and sand the edges that end up in the seat gap. 2. Before gluing paint only what is hidden later: front and rear edge of the seat with a strip of about 5 round the arris, and the inner faces of P05 and P06, with at most three thin colour coats and no clear coat, not thicker than 0.10 per face; the two seat ends with one thin coat. 3. Glue the chair. 4. Spray bars, seat top and underside together, so that all get the same coats and one film covers all joint lines |
| Keep free of paint while the joints are open | tenon cheeks, shoulders, mortises, seat slots, the middle 70 of the seat ends, the 28 long slots in P08 and P09, seat top and underside |
| Alternative finish | black stain and clear matt lacquer, the look of the original; or black hard-wax oil |
| Marking | part ID in pencil on a tenon or inside a mortise |

Why the tolerances are as they are: the joint is tight in the tenon thickness and in the centre distance of the pair, because the glue lines carry the load there. It is loose in the tenon height and depth, because there the jigs must be able to set the position of the feet. Calculated for hand assembly in the jigs, the fourth foot is off by less than 0.30 in about 98 % of cases (sheet Tolerances in `cnc_tables.xlsx`, a calculation, not a measurement).

## P01  Rear post, left

*Pfosten hinten links*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 800 |
| Rough size | 35 x 35 x 830 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 482 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-04. `cad/parts/P01.step`. `dxf/P01.dxf` |
| Reference faces | Y = 0: rear face. Z = 0: left face. X = 0: foot end |
| Angles | all 90° |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M2 a, b two mortises | J05 | B | right face | 783 | 9 and 21 | 30 | each 20 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P07 T1 | cut both mortises of the pair in one set-up; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still 20 to 30 mm too long |
| M3 a, b two mortises | J07 | CA | front face | 430 | 30 | 8.5 and 17.5 | each 26 x 5 x 24 | rib 4, centres 9 ±0.03 | 6 / 10 | P08 T2 | cut both mortises of the pair in one set-up; pair sits 2 mm off centre, towards the outer face |
| M4 a, b two mortises | J11 | A | front face | 280 | 30 | 9 and 21 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P10 T2 | cut both mortises of the pair in one set-up |
| M1 a, b two mortises | J03 | KA | right face | 430 | 9 and 21 | 30 | each 26 x 6 x 10 | rib 6, centres 12 ±0.03 | 6 / 6 | P06 T1 | cut both mortises of the pair in one set-up; ends where the long pair M3 runs past: cut that pair first |

## P02  Rear post, right

*Pfosten hinten rechts*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 800 |
| Rough size | 35 x 35 x 830 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 477 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-05. `cad/parts/P02.step`. `dxf/P02.dxf` |
| Reference faces | Y = 0: right face. Z = 0: rear face. X = 0: foot end |
| Angles | all 90° |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 a, b two mortises | J04 | A | left face | 364.76 | 30 | 9 and 21 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P06 T2 | cut both mortises of the pair in one set-up |
| M2 a, b two mortises | J06 | A | left face | 719.76 | 30 | 9 and 21 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P07 T2 | cut both mortises of the pair in one set-up |
| M3 a, b two mortises | J09 | A | front face | 430 | 9 and 21 | 30 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P09 T1 | cut both mortises of the pair in one set-up |
| M4 a, b two mortises | J13 | A | front face | 280 | 9 and 21 | 30 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P11 T1 | cut both mortises of the pair in one set-up |

## P03  Front leg, left

*Bein vorne links*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 445 |
| Rough size | 35 x 35 x 475 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 266 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-06. `cad/parts/P03.step`. `dxf/P03.dxf` |
| Reference faces | Y = 0: left face. Z = 0: front face. X = 0: foot end |
| Angles | all 90° |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 a, b two mortises | J01 | CB | right face | 428 | 30 | 8.5 and 17.5 | each 20 x 5 x 24 | rib 4, centres 9 ±0.03 | 6 / 10 | P05 T2 | cut both mortises of the pair in one set-up; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still 20 to 30 mm too long; pair sits 2 mm off centre, towards the outer face |
| M3 a, b two mortises | J12 | A | rear face | 280 | 9 and 21 | 30 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P10 T1 | cut both mortises of the pair in one set-up |
| M2 a, b two mortises | J08 | KB | rear face | 428 | 9 and 21 | 30 | each 20 x 6 x 10 | rib 6, centres 12 ±0.03 | 6 / 6 | P08 T1 | cut both mortises of the pair in one set-up; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still 20 to 30 mm too long; ends where the long pair M1 runs past: cut that pair first |

## P04  Front leg, right

*Bein vorne rechts*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 445 |
| Rough size | 35 x 35 x 475 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 263 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-07. `cad/parts/P04.step`. `dxf/P04.dxf` |
| Reference faces | Y = 0: front face. Z = 0: right face. X = 0: foot end |
| Angles | all 90° |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 a, b two mortises | J02 | A | left face | 364.76 | 9 and 21 | 30 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P05 T1 | cut both mortises of the pair in one set-up |
| M2 a, b two mortises | J10 | B | rear face | 428 | 30 | 9 and 21 | each 20 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P09 T2 | cut both mortises of the pair in one set-up; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still 20 to 30 mm too long |
| M3 a, b two mortises | J14 | A | rear face | 280 | 30 | 9 and 21 | each 26 x 6 x 24 | rib 6, centres 12 ±0.03 | 6 / 6 | P11 T2 | cut both mortises of the pair in one set-up |

## P05  Front seat rail

*Zarge vorne*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 386 (340 between the shoulders; two tenons at each end) |
| Rough size | 35 x 35 x 400 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 218 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-08. `cad/parts/P05.step`. `dxf/P05.dxf` |
| Reference faces | Y = 0: front face. Z = 0: top face. X = 0: right shoulder |
| Angles | all 90° |
| Length tolerance | shoulder to shoulder ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 a, b two tenons | J02 | A | shoulder at X=0 | 0 | 9 and 21 | 15 | each 25.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P04 M1 | fit to the sample mortises |
| T2 a, b two tenons | J01 | CB | shoulder at X=340 | 340 | 8.5 and 17.5 | 17 | each 19.8 x 4.9 x 23 | slot 4.1, centres 9 ±0.03 | 6.05 / 10.05 | P03 M1 | pair sits 2 mm off centre, towards the outer face; fit to the sample mortises |

## P06  Rear seat rail

*Zarge hinten*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 372 (340 between the shoulders; two tenons at each end) |
| Rough size | 35 x 35 x 400 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 217 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-09. `cad/parts/P06.step`. `dxf/P06.dxf` |
| Reference faces | Y = 0: rear face. Z = 0: top face. X = 0: left shoulder |
| Angles | all 90° |
| Length tolerance | shoulder to shoulder ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 a, b two tenons | J03 | KA | shoulder at X=0 | 0 | 9 and 21 | 15 | each 25.8 x 5.9 x 9 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P01 M1 | short pair: it stops in front of the crossing tenons; fit to the sample mortises |
| T2 a, b two tenons | J04 | A | shoulder at X=340 | 340 | 9 and 21 | 15 | each 25.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P02 M1 | fit to the sample mortises |

## P07  Top back rail

*Lehnenquerstück oben*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 386 (340 between the shoulders; two tenons at each end) |
| Rough size | 35 x 35 x 400 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 219 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-10. `cad/parts/P07.step`. `dxf/P07.dxf` |
| Reference faces | Y = 0: rear face. Z = 0: top face. X = 0: left shoulder |
| Angles | all 90° |
| Length tolerance | shoulder to shoulder ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 a, b two tenons | J05 | B | shoulder at X=0 | 0 | 9 and 21 | 17 | each 19.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P01 M2 | fit to the sample mortises |
| T2 a, b two tenons | J06 | A | shoulder at X=340 | 340 | 9 and 21 | 15 | each 25.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P02 M2 | fit to the sample mortises |

## P08  Seat side rail, left

*Seitenzarge links*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 372 (340 between the shoulders; two tenons at each end) |
| Rough size | 35 x 35 x 400 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 210 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-11. `cad/parts/P08.step`. `dxf/P08.dxf` |
| Reference faces | Y = 0: left face. Z = 0: top face. X = 0: front shoulder |
| Angles | all 90° |
| Length tolerance | shoulder to shoulder ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 a, b two tenons | J08 | KB | shoulder at X=0 | 0 | 9 and 21 | 17 | each 19.8 x 5.9 x 9 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P03 M2 | short pair: it stops in front of the crossing tenons; fit to the sample mortises |
| T2 a, b two tenons | J07 | CA | shoulder at X=340 | 340 | 8.5 and 17.5 | 15 | each 25.8 x 4.9 x 23 | slot 4.1, centres 9 ±0.03 | 6.05 / 10.05 | P01 M3 | pair sits 2 mm off centre, towards the outer face; fit to the sample mortises |
| S1 slot | D1 |  | right face | 285 | 30 | 15 | 28 x 8 x 16 |  |  | H01 / P12 | long slot, stays DRY: the seat moves here |
| S2 slot | D2 |  | right face | 170 | 30 | 15 | 22 x 8 x 16 |  |  | H01 / P12 | tight slot, glued |
| S3 slot | D3 |  | right face | 55 | 30 | 15 | 28 x 8 x 16 |  |  | H01 / P12 | long slot, stays DRY: the seat moves here |

## P09  Seat side rail, right

*Seitenzarge rechts*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 386 (340 between the shoulders; two tenons at each end) |
| Rough size | 35 x 35 x 400 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 213 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-12. `cad/parts/P09.step`. `dxf/P09.dxf` |
| Reference faces | Y = 0: right face. Z = 0: top face. X = 0: rear shoulder |
| Angles | all 90° |
| Length tolerance | shoulder to shoulder ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 a, b two tenons | J09 | A | shoulder at X=0 | 0 | 9 and 21 | 15 | each 25.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P02 M3 | fit to the sample mortises |
| T2 a, b two tenons | J10 | B | shoulder at X=340 | 340 | 9 and 21 | 17 | each 19.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P04 M2 | fit to the sample mortises |
| S4 slot | D4 |  | left face | 55 | 30 | 15 | 28 x 8 x 16 |  |  | H01 / P12 | long slot, stays DRY: the seat moves here |
| S5 slot | D5 |  | left face | 170 | 30 | 15 | 22 x 8 x 16 |  |  | H01 / P12 | tight slot, glued |
| S6 slot | D6 |  | left face | 285 | 30 | 15 | 28 x 8 x 16 |  |  | H01 / P12 | long slot, stays DRY: the seat moves here |

## P10 and P11  Low stretchers, left and right (identical)

*Stege unten links und rechts*

| Item | Value |
|---|---|
| Quantity | 2 |
| Finished size | 30 x 30 x 386 (340 between the shoulders; two tenons at each end) |
| Rough size | 35 x 35 x 400 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 220 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-13. `cad/parts/P10.step`. `dxf/P10.dxf` |
| Reference faces | Y = 0: left face. Z = 0: top face. X = 0: front shoulder |
| Angles | all 90° |
| Length tolerance | shoulder to shoulder ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between the pair | Wood to the outer / inner face | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T1 a, b two tenons | J12 | A | shoulder at X=0 | 0 | 9 and 21 | 15 | each 25.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P03 M3 | fit to the sample mortises |
| T2 a, b two tenons | J11 | A | shoulder at X=340 | 340 | 9 and 21 | 15 | each 25.8 x 5.9 x 23 | slot 6.1, centres 12 ±0.03 | 6.05 / 6.05 | P01 M4 | fit to the sample mortises |

The table shows P10. P11 is the same piece: T1 is joint J13 in P02, T2 is joint J14 in P04.

## P12  Seat, version W or E

*Sitzplatte, Fassung W oder E*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 351.4 x 337 x 34.75 (thin end 29.54). This is version W, the wedge. Version E, the even board: 351.9 x 337 x 29.46. The customer chooses |
| Rough size | 400 x 355 x 40, glued from 2 or 3 boards |
| Grain | left to right (along the 400); flat sawn, arched figure on the top face |
| Mass | 2563 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-14; version E: C95-14E. `cad/parts/P12.step` (version W). `dxf/P12.dxf`, version E: `dxf/P12_even_board.dxf` |
| Boards | 2 or 3 wide flat-sawn boards, arched figure on top, edge glued, no strip panel |
| Tolerances | thickness ±0.15, angles ±0.10°, depth ±0.20 against the table below |
| Length between the end faces, square to them | **0 to 0.20 shorter than the measured shoulder length of P05 and P06, paint included** (nominal 340.00) |
| Depth | 337 is the painted size. Cut the bare wood by the table below |
| Edges | the four long arrises R0.8, before any painting. End arrises stay sharp: they meet the side rails flush |
| Painting before the chair is closed | front and rear edge with a strip of about 5 round the arris; seat ends one thin coat, middle 70 bare; top and underside masked |

**The two versions**

| | W, wedge | E, even board |
|---|---|---|
| Which source shows it | the manufacturer's 3D file | close to the manufacturer's product photos, where the board measures about 27.5 to 28 |
| Length over all, along the grain | 351.4 | 351.9 |
| Thickness | 29.54 at the left arris, 34.75 at the right | 29.46 everywhere |
| End cuts, blade tilt from square, both ends parallel | 10.00° | 10.86° |
| Top face against the bottom face | 0.862°, rising to the right | parallel |
| Inside angles bottom left, bottom right | 80.00°, 100.00° | 79.14°, 100.86° |
| In the chair | underside level, top flush with both side rails | top flush with both side rails, underside parallel to the top |
| Drawing | sheet C95-14 | sheet C95-14E |
| CAD and cutting table | `cad/parts/P12.step`, sheet P12 in `cnc_tables.xlsx` | `cad/options/P12_even_board.step`, `cnc/options/P12_even_board.csv` |

Saw: bottom face on the table, do not turn the seat round between the two end cuts.

**Slots for the loose tenons, the same in both versions**

| Slot | Loose tenon | Seat end | From the middle of the seat depth | Height | Long x wide x deep |
|---|---|---|---|---|---|
| S1 | D1 | left | 115 behind the middle | centre 15 below the top arris, measured on the end face | 22 x 8 x 26 |
| S2 | D2 | left | in the middle | centre 15 below the top arris, measured on the end face | 22 x 8 x 26 |
| S3 | D3 | left | 115 in front of the middle | centre 15 below the top arris, measured on the end face | 22 x 8 x 26 |
| S4 | D4 | right | 115 behind the middle | centre 15 below the top arris, measured on the end face | 22 x 8 x 26 |
| S5 | D5 | right | in the middle | centre 15 below the top arris, measured on the end face | 22 x 8 x 26 |
| S6 | D6 | right | 115 in front of the middle | centre 15 below the top arris, measured on the end face | 22 x 8 x 26 |

Cut the slots square to the end face. Never measure them from the front edge: that is right only if the seat is exactly 337 deep.

**Measure the wood moisture on the day of cutting**, in three places on each board, and take the size from the table. The drawn depth of 337 mm is the painted size. It fits European ash at 9 % and American white ash at 8 %. The paint on the seat edge and on the rail together takes about 0.1 to 0.2 mm of each gap, so the bare wood is cut 0.4 mm shallower than the painted size. **The gap must be there after painting.** It must be the value in the table, plus or minus 0.4, front and rear equal within 0.4. Always measure the slots from the middle of the seat depth: one in the middle, one 115 in front of it and one 115 behind it.

| Wood moisture on the day of cutting | 6 % | 7 % | 8 % | 9 % | 10 % |
|---|---|---|---|---|---|
| European ash: cut the bare wood to, mm | 332.7 | 334.0 | 335.3 | 336.6 | 337.9 |
| European ash: gap front and rear after painting, mm | 3.4 | 2.8 | 2.1 | 1.5 | 0.8 |
| American white ash: cut the bare wood to, mm | 334.5 | 335.5 | 336.4 | 337.3 | 338.3 |
| American white ash: gap front and rear after painting, mm | 2.5 | 2.1 | 1.6 | 1.1 | 0.7 |

## H01  Loose tenon, seat

*Loser Zapfen, Sitz*

| Item | Value |
|---|---|
| Quantity | 6 |
| Material | beech, bought: Domino 8 x 40 |
| Size | 8 x 22 x 40, ends round |
| Fit | slot 8 +0.05/0 wide. Measure the real width of the bought tenons first. The drawings assume 22. |
| Position | 25 in the seat, 15 in the side rail |
| Glue | D2, D5 (middle): both ends. D1, D3, D4, D6: only in the seat, waxed and dry in the rail |

## Use

The design belongs to its owners (FRAMA and the designer). These files are meant for one copy for your own private use. Please do not sell chairs made from them. Having a paid shop make the parts can be judged differently from making them yourself. This note is not legal advice; ask a lawyer if you are unsure.
