# Part specifications (Version 3: loose twin tenons + flat-cut feet)

One section per part. Left and right as seen from the front. Sizes in mm. All numbers come directly from the parametric CAD model.

**Coordinates.** Numbers use the machining zero point of each part, matching the STEP files, `cnc_tables.xlsx` and drawings:
- Posts and legs (P01..P04): X = 0 at the foot long-edge datum, up along the grain. Y = 0 and Z = 0 are the two outer faces. Foot ends are bevel-cut 10.0° parallel to the floor.
- Rails (P05..P11): plain 340 mm bars. Look at the inner face with top up: X = 0 is the left/rear square end, Y = 0 outer face, Z = 0 top face (Z counts down).
- Seat (P12): X to the right along the grain. Slots are measured from the middle of the seat depth (Y = 0).
- Loose tenons (H02..H07): grain runs along X (length 48 or 34 mm); full-radius long edges (`R2.90` / `R2.40`); 0.8 x 45° tip chamfer both ends.

**Seat P12: choose W or E first.** Only one seat is made (`W`: a wedge, as in the manufacturer's 3D file; `E`: an even board, close to the manufacturer's product photos). All other parts, joints and side-rail slots are identical.

**Loose twin tenons (Version 3).** Every frame joint has twin blind mortises in BOTH post and rail end joined by two milled ash loose tenons (`H02` to `H07`) bonded with slow-set structural toughened epoxy. In tables, `a` lies nearer to the outer face of the chair. All six types are drawn on sheet C95-18.

| Type | Joints | Loose tenon | Tenons T x H x L (post+rail) | Mortises W x H x Dp/Dr | Centres | Rib | Wood outer / inner | Contour cutter |
|---|---|---|---|---|---|---|---|---|
| A | J02 J04 J06 J09 J11 J12 J13 J14 | H02 | 2 x (5.8 x 25.4 x 48, 23+25) | 2 x (6 x 26 x 25/27) | 12 ±0.08 | 6 | 6 / 6 | 4 mm |
| B | J05 J10 | H03 | 2 x (5.8 x 19.4 x 48, 23+25) | 2 x (6 x 20 x 25/27) | 12 ±0.08 | 6 | 6 / 6 | 4 mm |
| CA | J07 | H04 | 2 x (4.8 x 25.4 x 48, 23+25) | 2 x (5 x 26 x 25/27) | 9 ±0.08 | 4 | 6 / 10 | 3 mm |
| CB | J01 | H05 | 2 x (4.8 x 19.4 x 48, 23+25) | 2 x (5 x 20 x 25/27) | 9 ±0.08 | 4 | 6 / 10 | 3 mm |
| KA | J03 | H06 | 2 x (5.8 x 25.4 x 34, 9+25) | 2 x (6 x 26 x 10/27) | 12 ±0.08 | 6 | 6 / 6 | 4 mm |
| KB | J08 | H07 | 2 x (5.8 x 19.4 x 34, 9+25) | 2 x (6 x 20 x 10/27) | 12 ±0.08 | 6 | 6 / 6 | 4 mm |

A normal joint, B open leg end (7 mm wood above), CA and CB long pair at shared left-hand corner (2 mm off centre towards outer face), KA and KB short pair at the same corner (9 mm post embedment + 25 mm rail embedment).

**Same for all ash parts**

| Item | Value |
|---|---|
| Material | American white ash (6 to 8 % MC) or European ash (8 to 9 % MC). One species per chair, kiln-dried, straight grain (1:20 or better), no knots within 40 mm of any joint |
| Section of bars | 30.00 ±0.10, all 11 members within 0.10 |
| Mortises (post and rail ends) | width 6.00 or 5.00 +0.06/-0.02, height +0.15/0, depth +0.50/0 (2 mm bottom epoxy pocket; 1 mm on short J03/J08 post mortises), ends R3.0 or R2.5, position ±0.10, from reference face ±0.08 |
| Loose tenons (H02..H07) | thickness 5.80 or 4.80 +0.04/-0.04, height 0/-0.15 (0.60 mm less than mortise height), length 0/-0.50 (48 or 34 mm), full-radius long edges R2.90 or R2.40 (no 45° flat chamfers), tip chamfer 0.8 x 45° |
| Pair centre distance | 12.00 or 9.00 ±0.08 on both post mortises and rail end mortises |
| Clearance (epoxy fit) | 0.20 mm nominal total (**accept 0.14 to 0.30 mm total = 0.07 to 0.15 mm per cheek**); 0.60 mm in height |
| Contour cutters | 4 mm carbide upcut spiral for 6 mm mortises; 3 mm upcut spiral for 5 mm mortises (cutting length >= 28 mm); helical ramp in, step <= 0.5 x dia |
| Rail ends & flat foot bevel | rail ends square within 0.05 over 30 (0.1°); flat foot bevel 10.0° ±0.15° |
| General tolerance | ISO 2768-m |
| Surface as delivered | planed and sanded P150, arrises sharp, bare wood, no filler |
| Adhesive | Slow-set structural toughened epoxy (West System G/flex 650 or 105/206 + 406 colloidal silica); 45 to 60 min open time |
| Finish ordered | RAL 3020 Traffic red, opaque satin, open pores (grain texture stays visible), thin clear satin coat, or buyer's selected colour/finish path (see assembly guide step 10) |
| Pre-assembly painting | Front/rear seat edges (+5 mm wrap) and inner faces of P05/P06 ONLY (<= 0.10 mm/face). **Leave BOTH seat end faces 100 % BARE before closing.** |

Monte Carlo tolerance chain (`cnc/tolerance_chain.csv`, 200,000 samples): **100.0 %** of loose-tenon pairs assemble without binding (`±0.08 mm` pair pitch vs `0.20 mm` nominal clearance), max epoxy bondline `<= 0.23 mm` (limit 0.35 mm), and 99 %+ chairs stay within 0.30 mm foot rocking in the jigs.

## P01  Rear post, left

*Pfosten hinten links*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 800 (foot bevel-cut 10° flat) |
| Rough size | 35 x 35 x 830 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 479 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-04. `cad/parts/P01.step`. `dxf/P01.dxf` |
| Reference faces | Y = 0: rear face. Z = 0: left face. X = 0: foot foot long-edge datum |
| Angles | top square; foot end bevel-cut 10° flat (30.5 x 30 mm floor face) |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M2 a, b two mortises | J05 | B | right face | 783 | 9 and 21 | 30 | each 20 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H03 / P07 R1 | cut both mortises of the pair in one set-up using undersize spiral contour pass; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still +30 mm too long, then trim to length |
| M3 a, b two mortises | J07 | CA | front face | 430 | 30 | 8.5 and 17.5 | each 26 x 5 x 25 | rib 4, centres 9 ±0.08 | 6 / 10 | H04 / P08 R2 | cut both mortises of the pair in one set-up using undersize spiral contour pass; pair sits 2 mm off centre, towards the outer face |
| M4 a, b two mortises | J11 | A | front face | 280 | 30 | 9 and 21 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P10 R2 | cut both mortises of the pair in one set-up using undersize spiral contour pass |
| M1 a, b two mortises | J03 | KA | right face | 430 | 9 and 21 | 30 | each 26 x 6 x 10 | rib 6, centres 12 ±0.08 | 6 / 6 | H06 / P06 R1 | cut both mortises of the pair in one set-up using undersize spiral contour pass; ends where the long pair M3 runs past: cut that pair first |

## P02  Rear post, right

*Pfosten hinten rechts*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 800 (foot bevel-cut 10° flat) |
| Rough size | 35 x 35 x 830 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 474 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-05. `cad/parts/P02.step`. `dxf/P02.dxf` |
| Reference faces | Y = 0: right face. Z = 0: rear face. X = 0: foot foot long-edge datum |
| Angles | top square; foot end bevel-cut 10° flat (30.5 x 30 mm floor face) |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 a, b two mortises | J04 | A | left face | 364.76 | 30 | 9 and 21 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P06 R2 | cut both mortises of the pair in one set-up using undersize spiral contour pass |
| M2 a, b two mortises | J06 | A | left face | 719.76 | 30 | 9 and 21 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P07 R2 | cut both mortises of the pair in one set-up using undersize spiral contour pass |
| M3 a, b two mortises | J09 | A | front face | 430 | 9 and 21 | 30 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P09 R1 | cut both mortises of the pair in one set-up using undersize spiral contour pass |
| M4 a, b two mortises | J13 | A | front face | 280 | 9 and 21 | 30 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P11 R1 | cut both mortises of the pair in one set-up using undersize spiral contour pass |

## P03  Front leg, left

*Bein vorne links*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 445 (foot bevel-cut 10° flat) |
| Rough size | 35 x 35 x 475 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 265 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-06. `cad/parts/P03.step`. `dxf/P03.dxf` |
| Reference faces | Y = 0: left face. Z = 0: front face. X = 0: foot foot long-edge datum |
| Angles | top square; foot end bevel-cut 10° flat (30.5 x 30 mm floor face) |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 a, b two mortises | J01 | CB | right face | 428 | 30 | 8.5 and 17.5 | each 20 x 5 x 25 | rib 4, centres 9 ±0.08 | 6 / 10 | H05 / P05 R2 | cut both mortises of the pair in one set-up using undersize spiral contour pass; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still +30 mm too long, then trim to length; pair sits 2 mm off centre, towards the outer face |
| M3 a, b two mortises | J12 | A | rear face | 280 | 9 and 21 | 30 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P10 R1 | cut both mortises of the pair in one set-up using undersize spiral contour pass |
| M2 a, b two mortises | J08 | KB | rear face | 428 | 9 and 21 | 30 | each 20 x 6 x 10 | rib 6, centres 12 ±0.08 | 6 / 6 | H07 / P08 R1 | cut both mortises of the pair in one set-up using undersize spiral contour pass; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still +30 mm too long, then trim to length; ends where the long pair M1 runs past: cut that pair first |

## P04  Front leg, right

*Bein vorne rechts*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 445 (foot bevel-cut 10° flat) |
| Rough size | 35 x 35 x 475 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 260 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-07. `cad/parts/P04.step`. `dxf/P04.dxf` |
| Reference faces | Y = 0: front face. Z = 0: right face. X = 0: foot foot long-edge datum |
| Angles | top square; foot end bevel-cut 10° flat (30.5 x 30 mm floor face) |
| Length tolerance | ±0.20 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 a, b two mortises | J02 | A | left face | 364.76 | 9 and 21 | 30 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P05 R1 | cut both mortises of the pair in one set-up using undersize spiral contour pass |
| M2 a, b two mortises | J10 | B | rear face | 428 | 30 | 9 and 21 | each 20 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H03 / P09 R2 | cut both mortises of the pair in one set-up using undersize spiral contour pass; open leg end: 7 mm of wood stays above the mortise; cut while the leg is still +30 mm too long, then trim to length |
| M3 a, b two mortises | J14 | A | rear face | 280 | 30 | 9 and 21 | each 26 x 6 x 25 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P11 R2 | cut both mortises of the pair in one set-up using undersize spiral contour pass |

## P05  Front seat rail

*Zarge vorne*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 340 (square ends, blind twin end mortises) |
| Rough size | 35 x 35 x 370 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 202 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-08. `cad/parts/P05.step`. `dxf/P05.dxf` |
| Reference faces | Y = 0: front face. Z = 0: top face. X = 0: right square end |
| Angles | all 90° |
| Length tolerance | ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 a, b two mortises | J02 | A | left end (X=0) | 0 | 9 and 21 | 15 | each 26 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P04 M1 | end mortise pair for loose tenons H02 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| R2 a, b two mortises | J01 | CB | right end (X=340) | 340 | 8.5 and 17.5 | 17 | each 20 x 5 x 27 | rib 4, centres 9 ±0.08 | 6 / 10 | H05 / P03 M1 | end mortise pair for loose tenons H05 (25 mm embedment + 2 mm epoxy pocket); pair sits 2 mm off centre, towards the outer face; cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |

## P06  Rear seat rail

*Zarge hinten*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 340 (square ends, blind twin end mortises) |
| Rough size | 35 x 35 x 370 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 200 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-09. `cad/parts/P06.step`. `dxf/P06.dxf` |
| Reference faces | Y = 0: rear face. Z = 0: top face. X = 0: left square end |
| Angles | all 90° |
| Length tolerance | ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 a, b two mortises | J03 | KA | left end (X=0) | 0 | 9 and 21 | 15 | each 26 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H06 / P01 M1 | end mortise pair for loose tenons H06 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| R2 a, b two mortises | J04 | A | right end (X=340) | 340 | 9 and 21 | 15 | each 26 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P02 M1 | end mortise pair for loose tenons H02 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |

## P07  Top back rail

*Lehnenquerstück oben*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 340 (square ends, blind twin end mortises) |
| Rough size | 35 x 35 x 370 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 201 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-10. `cad/parts/P07.step`. `dxf/P07.dxf` |
| Reference faces | Y = 0: rear face. Z = 0: top face. X = 0: left square end |
| Angles | all 90° |
| Length tolerance | ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 a, b two mortises | J05 | B | left end (X=0) | 0 | 9 and 21 | 17 | each 20 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H03 / P01 M2 | end mortise pair for loose tenons H03 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| R2 a, b two mortises | J06 | A | right end (X=340) | 340 | 9 and 21 | 15 | each 26 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P02 M2 | end mortise pair for loose tenons H02 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |

## P08  Seat side rail, left

*Seitenzarge links*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 340 (square ends, blind twin end mortises) |
| Rough size | 35 x 35 x 370 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 195 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-11. `cad/parts/P08.step`. `dxf/P08.dxf` |
| Reference faces | Y = 0: left face. Z = 0: top face. X = 0: front square end |
| Angles | all 90° |
| Length tolerance | ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 a, b two mortises | J08 | KB | left end (X=0) | 0 | 9 and 21 | 17 | each 20 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H07 / P03 M2 | end mortise pair for loose tenons H07 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| R2 a, b two mortises | J07 | CA | right end (X=340) | 340 | 8.5 and 17.5 | 15 | each 26 x 5 x 27 | rib 4, centres 9 ±0.08 | 6 / 10 | H04 / P01 M3 | end mortise pair for loose tenons H04 (25 mm embedment + 2 mm epoxy pocket); pair sits 2 mm off centre, towards the outer face; cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| S1 slot | D1 |  | right face | 285 | 30 | 15 | 30 x 8.3 x 16 |  |  | H01 / P12 | long sliding slot (30 x 8.30 mm), stays DRY: clears movement up to 14 % MC and humid beech Domino swell |
| S2 slot | D2 |  | right face | 170 | 30 | 15 | 22 x 8 x 16 |  |  | H01 / P12 | tight slot, glued (16 mm CNC or 15 mm DF 500 with 38.5 mm trimmed Domino) |
| S3 slot | D3 |  | right face | 55 | 30 | 15 | 30 x 8.3 x 16 |  |  | H01 / P12 | long sliding slot (30 x 8.30 mm), stays DRY: clears movement up to 14 % MC and humid beech Domino swell |

## P09  Seat side rail, right

*Seitenzarge rechts*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 30 x 30 x 340 (square ends, blind twin end mortises) |
| Rough size | 35 x 35 x 370 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 194 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-12. `cad/parts/P09.step`. `dxf/P09.dxf` |
| Reference faces | Y = 0: right face. Z = 0: top face. X = 0: rear square end |
| Angles | all 90° |
| Length tolerance | ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 a, b two mortises | J09 | A | left end (X=0) | 0 | 9 and 21 | 15 | each 26 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P02 M3 | end mortise pair for loose tenons H02 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| R2 a, b two mortises | J10 | B | right end (X=340) | 340 | 9 and 21 | 17 | each 20 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H03 / P04 M2 | end mortise pair for loose tenons H03 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| S4 slot | D4 |  | left face | 55 | 30 | 15 | 30 x 8.3 x 16 |  |  | H01 / P12 | long sliding slot (30 x 8.30 mm), stays DRY: clears movement up to 14 % MC and humid beech Domino swell |
| S5 slot | D5 |  | left face | 170 | 30 | 15 | 22 x 8 x 16 |  |  | H01 / P12 | tight slot, glued (16 mm CNC or 15 mm DF 500 with 38.5 mm trimmed Domino) |
| S6 slot | D6 |  | left face | 285 | 30 | 15 | 30 x 8.3 x 16 |  |  | H01 / P12 | long sliding slot (30 x 8.30 mm), stays DRY: clears movement up to 14 % MC and humid beech Domino swell |

## P10 and P11  Low stretchers, left and right (identical)

*Stege unten links und rechts*

| Item | Value |
|---|---|
| Quantity | 2 |
| Finished size | 30 x 30 x 340 (square ends, blind twin end mortises) |
| Rough size | 35 x 35 x 370 |
| Grain | along the length, straight, slope 1:20 or better |
| Mass | 200 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-13. `cad/parts/P10.step`. `dxf/P10.dxf` |
| Reference faces | Y = 0: left face. Z = 0: top face. X = 0: front square end |
| Angles | all 90° |
| Length tolerance | ±0.10, all 7 rails within 0.10 |

| Feature | Joint | Type | Face | X | Y | Z | Long x wide x deep | Between pair | Wood outer / inner | Mates with | Note |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 a, b two mortises | J12 | A | left end (X=0) | 0 | 9 and 21 | 15 | each 26 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P03 M3 | end mortise pair for loose tenons H02 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |
| R2 a, b two mortises | J11 | A | right end (X=340) | 340 | 9 and 21 | 15 | each 26 x 6 x 27 | rib 6, centres 12 ±0.08 | 6 / 6 | H02 / P01 M4 | end mortise pair for loose tenons H02 (25 mm embedment + 2 mm epoxy pocket); cut both end mortises in one set-up (vertical fixture or horizontal aggregate head) |

The table shows P10. P11 is identical: R1 is joint J13 in P02, R2 is joint J14 in P04.

## P12  Seat, version W or E

*Sitzplatte, Fassung W oder E*

| Item | Value |
|---|---|
| Quantity | 1 |
| Finished size | 351.4 x 333 x 34.75 (thin end 29.54). Version W (wedge). Version E (even board): 351.9 x 333 x 29.46. Customer chooses |
| Rough size | 400 x 355 x 40, glued from 2 or 3 boards |
| Grain | left to right (along the 400); flat sawn, arched figure on top |
| Mass | 2533 g at 690 kg/m³ |
| Drawing, CAD file, outline | C95-14; version E: C95-14E. `cad/parts/P12.step` (version W). `dxf/P12.dxf`, version E: `dxf/P12_even_board.dxf` |
| Boards | 2 or 3 wide flat-sawn boards, arched figure on top, edge glued, no strip panel |
| Tolerances | thickness ±0.15, angles ±0.10°, depth ±0.20 against the 14 % MC table below |
| Length between bare end faces, square to them | **0 to 0.20 shorter than the measured length of P05 and P06 (end faces left bare before gluing)** (nominal 340.00) |
| Depth | 333 is the painted size (for 14 % MC / ~75 % RH). Cut bare wood by the table below |
| Edges | 4 long arrises R0.8 before painting; end arrises stay sharp |
| Pre-assembly painting | Front/rear edges (+5 mm wrap) ONLY; **both seat ends completely BARE** |

**The two versions**

| | W, wedge | E, even board |
|---|---|---|
| Source | manufacturer's 3D file | close to manufacturer's product photos (~28 to 29.5 mm) |
| Length over all, along grain | 351.4 | 351.9 |
| Thickness | 29.54 left arris, 34.75 right | 29.46 everywhere |
| End cuts, blade tilt from square (parallel, cut on sliding crosscut sled) | 10.00° | 10.86° |
| Top vs bottom face | 0.862°, rising to the right | parallel |
| Inside angles bottom left, bottom right | 80.00°, 100.00° | 79.14°, 100.86° |
| Drawing / CAD / CNC | sheet C95-14, `cad/parts/P12.step`, `cnc_tables.xlsx` | sheet C95-14E, `cad/options/P12_even_board.step`, `cnc/options/P12_even_board.csv` |

**Slots for H01 Dominos (identical in W and E)**

| Slot | Loose tenon | Seat end | From middle of depth | Height | Long x wide x deep |
|---|---|---|---|---|---|
| S1 | D1 | left | 115 behind the middle | centre 15 below top arris | 22 x 8 x 26 |
| S2 | D2 | left | in the middle | centre 15 below top arris | 22 x 8 x 26 |
| S3 | D3 | left | 115 in front of the middle | centre 15 below top arris | 22 x 8 x 26 |
| S4 | D4 | right | 115 behind the middle | centre 15 below top arris | 22 x 8 x 26 |
| S5 | D5 | right | in the middle | centre 15 below top arris | 22 x 8 x 26 |
| S6 | D6 | right | 115 in front of the middle | centre 15 below top arris | 22 x 8 x 26 |

Cut slots square to end face (DF 500: 25 mm depth, clamp against 90° block on obtuse left end, trim Domino to 38.5 mm).

**Measure the wood moisture on the day of cutting**, in three places on each board, and take the size from the table. The drawn depth of 333 mm is the painted size (sized for up to 14 % wood moisture / ~75 % indoor summer humidity). It fits European ash at 9 % and American white ash at 7 %. The paint on the seat edge and on the rail together takes about 0.1 to 0.2 mm of each gap, so the bare wood is cut 0.4 mm shallower than the painted size. **The gap must be there after painting.** It must be the value in the table, plus or minus 0.4, front and rear equal within 0.4. Leave **both seat end faces completely bare** before assembly (no pre-paint coat on the end faces). Always measure the slots from the middle of the seat depth: one in the middle, one 115 in front of it and one 115 behind it.

| Wood moisture on the day of cutting | 6 % | 7 % | 8 % | 9 % | 10 % |
|---|---|---|---|---|---|
| European ash: cut the bare wood to, mm | 328.7 | 330.0 | 331.2 | 332.5 | 333.8 |
| European ash: gap front and rear after painting, mm | 5.5 | 4.8 | 4.2 | 3.5 | 2.9 |
| American white ash: cut the bare wood to, mm | 331.5 | 332.5 | 333.4 | 334.3 | 335.3 |
| American white ash: gap front and rear after painting, mm | 4.0 | 3.6 | 3.1 | 2.6 | 2.2 |

## H01  Loose tenon, seat

*Loser Zapfen, Sitz*

| Item | Value |
|---|---|
| Quantity | 6 |
| Material | beech, bought: Domino 8 x 40 |
| Size | 8 x 22 x 40, ends round |
| Fit | centre rail slots 22.0 x 8.05 mm; 4 outer sliding rail slots 30 x 8.30 mm (DF 500 users trim length to 38.5 mm and dress outer halves 0.3 mm thinner) |
| Position | 25 in seat, 15 in side rail |
| Glue | D2, D5 (middle): both ends. D1, D3, D4, D6: glued in seat ONLY, lightly waxed and dry in rail |

## H02  Loose twin tenon, type A

*Loser Doppelzapfen, Typ A*

| Item | Value |
|---|---|
| Quantity | 16 |
| Material | kiln-dried ash, straight grain (milled loose twin tenon) |
| Finished size | 5.80 x 25.40 x 48 (full-radius long edges R2.90, 0.8 tip chamfer) |
| Grain | straight grain along length (X), slope 1:20 or better |
| Embedment | 23 mm in post + 25 mm in rail |
| Used in joints | J02 J04 J06 J09 J11 J12 J13 J14 |
| Drawing / CAD / DXF | C95-18, `cad/parts/H02.step`, `drawings/dxf/loose_tenons_H02_H07.dxf` |

## H03  Loose twin tenon, type B

*Loser Doppelzapfen, Typ B*

| Item | Value |
|---|---|
| Quantity | 4 |
| Material | kiln-dried ash, straight grain (milled loose twin tenon) |
| Finished size | 5.80 x 19.40 x 48 (full-radius long edges R2.90, 0.8 tip chamfer) |
| Grain | straight grain along length (X), slope 1:20 or better |
| Embedment | 23 mm in post + 25 mm in rail |
| Used in joints | J05 J10 |
| Drawing / CAD / DXF | C95-18, `cad/parts/H03.step`, `drawings/dxf/loose_tenons_H02_H07.dxf` |

## H04  Loose twin tenon, type CA

*Loser Doppelzapfen, Typ CA*

| Item | Value |
|---|---|
| Quantity | 2 |
| Material | kiln-dried ash, straight grain (milled loose twin tenon) |
| Finished size | 4.80 x 25.40 x 48 (full-radius long edges R2.40, 0.8 tip chamfer) |
| Grain | straight grain along length (X), slope 1:20 or better |
| Embedment | 23 mm in post + 25 mm in rail |
| Used in joints | J07 |
| Drawing / CAD / DXF | C95-18, `cad/parts/H04.step`, `drawings/dxf/loose_tenons_H02_H07.dxf` |

## H05  Loose twin tenon, type CB

*Loser Doppelzapfen, Typ CB*

| Item | Value |
|---|---|
| Quantity | 2 |
| Material | kiln-dried ash, straight grain (milled loose twin tenon) |
| Finished size | 4.80 x 19.40 x 48 (full-radius long edges R2.40, 0.8 tip chamfer) |
| Grain | straight grain along length (X), slope 1:20 or better |
| Embedment | 23 mm in post + 25 mm in rail |
| Used in joints | J01 |
| Drawing / CAD / DXF | C95-18, `cad/parts/H05.step`, `drawings/dxf/loose_tenons_H02_H07.dxf` |

## H06  Loose twin tenon, type KA

*Loser Doppelzapfen, Typ KA*

| Item | Value |
|---|---|
| Quantity | 2 |
| Material | kiln-dried ash, straight grain (milled loose twin tenon) |
| Finished size | 5.80 x 25.40 x 34 (full-radius long edges R2.90, 0.8 tip chamfer) |
| Grain | straight grain along length (X), slope 1:20 or better |
| Embedment | 9 mm in post + 25 mm in rail |
| Used in joints | J03 |
| Drawing / CAD / DXF | C95-18, `cad/parts/H06.step`, `drawings/dxf/loose_tenons_H02_H07.dxf` |

## H07  Loose twin tenon, type KB

*Loser Doppelzapfen, Typ KB*

| Item | Value |
|---|---|
| Quantity | 2 |
| Material | kiln-dried ash, straight grain (milled loose twin tenon) |
| Finished size | 5.80 x 19.40 x 34 (full-radius long edges R2.90, 0.8 tip chamfer) |
| Grain | straight grain along length (X), slope 1:20 or better |
| Embedment | 9 mm in post + 25 mm in rail |
| Used in joints | J08 |
| Drawing / CAD / DXF | C95-18, `cad/parts/H07.step`, `drawings/dxf/loose_tenons_H02_H07.dxf` |

## Use

The design belongs to its owners (FRAMA and the designer). These files are meant for one copy for your own private use. Please do not sell chairs made from them. Note that paying a commercial shop to fabricate a protected design is restricted in several jurisdictions (for example, under German copyright law Sec. 53(1) sentence 2 UrhG, third-party private copies are only permitted free of charge / unentgeltlich). This note is not legal advice; check local law before commissioning paid fabrication.
