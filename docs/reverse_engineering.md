# 1. Reverse engineering report

Status labels: **verified** = measured in the manufacturer's file or read in an official document. **inferred** = derived from photographs or calculation. **unknown** = no evidence found.

## 1.1 The finding that explains the chair

The chair is an ordinary square frame, rotated sideways by 10 degrees as one piece. Then one end of the seat is lifted until the seat is nearly level again.

- Every wooden member except the seat is a 30 x 30 mm square bar (verified, GLB).
- Inside the rotated frame, all 14 frame joints are exact right angles (verified, GLB).
- The lean is created by one dimension only: the left-right rails meet the right-hand posts 65.24 mm lower than the left-hand posts (370 mm x tan 10°).
- The only angled cuts are on the seat, which is a wedge: measured vertically 29.5 mm thick at the left end (30.0 mm along its slanted edge) and 34.75 mm at the right end.
- The feet are cut square to the legs. Each foot therefore stands on its lower right-hand edge, not on a face (GLB and photographs agree).

The designer describes the same idea: "The chair is tilted at 9,5 degrees. By tilting the chair and then elevating one end of the seat back to a straight angle, a triangle was created. This actually made the construction stronger and reduced the need for a stabilising cross rod." (Rasmus B. Fex, text supplied to Dezeen in 2012, read in the copy on 5election.com.) Section 9 of `docs/engineering/structure.md` tests this claim: in our frame model the raised seat makes the frame about 44 % stiffer sideways.

## 1.2 Components extracted from the GLB

The file is a SolidWorks export (bodies named Boss-Extrude) with 12 separate bodies. World axes: X to the right seen from the front, Y up, Z to the front. Origin on the floor. Millimetres.

| Part | Name | Size | Centre X, Y, Z | Axis to vertical |
|---|---|---|---|---|
| P01 | Rear post, left | 800 x 30 x 30 | -187.9, 396.5, -185 | 10.000° |
| P02 | Rear post, right | 800 x 30 x 30 | 187.9, 396.5, -185 | 10.000° |
| P03 | Front leg, left | 445 x 30 x 30 | -218.7, 221.7, 185 | 10.000° |
| P04 | Front leg, right | 445 x 30 x 30 | 157.0, 221.7, 185 | 10.000° |
| P05 | Front seat rail | 340 x 30 x 30 | -0.5, 393.9, 185 | 80.000° |
| P06 | Rear seat rail | 340 x 30 x 30 | -0.5, 393.9, -185 | 80.000° |
| P07 | Top back rail | 340 x 30 x 30 | 61.2, 743.6, -185 | 80.000° |
| P08 | Seat side rail, left | 340 x 30 x 30 | -182.6, 426.1, 0 | 90° |
| P09 | Seat side rail, right | 340 x 30 x 30 | 193.1, 426.1, 0 | 90° |
| P10 | Low stretcher, left | 340 x 30 x 30 | -208.7, 278.4, 0 | 90° |
| P11 | Low stretcher, right | 340 x 30 x 30 | 167.0, 278.4, 0 | 90° |
| P12 | Seat | 346 wide x 340 deep, wedge | 5.2, 426.1, 0 | top 0.86° from level |

Our parametric model reproduces the 11 bars to 0.001 mm. The seat agrees to 0.75 mm. The remaining difference is one vertex pair in the GLB whose right edge is not in line with the rail face; we made it a plane.

There is **no** left-right stretcher near the floor. The low stretchers run front to back only.

## 1.3 Angles, heights and floor contact

| Quantity | Value | Status |
|---|---|---|
| Lean of all posts and legs, to the right | 10.000° | verified (GLB) |
| Slope of front, rear and top rails | 10.000°, down to the right | verified (GLB) |
| Lean front to back | 0° | verified (GLB) |
| Seat top against the floor | 0.86°, higher on the right | verified (GLB) |
| Seat underside against the floor | 0° | verified (GLB) |
| Seat height | 438.2 mm left, 443.4 mm right | verified (GLB) |
| Floor contact lines | X = -242.5 mm (left feet), X = 133.2 mm (right feet) | derived from the GLB |
| Support polygon | 375.7 mm wide, 400 mm deep | derived from the GLB |
| Seat centre to the right-hand contact line | 125 mm (250 mm to the left one) | derived from the GLB |
| Arris radius | about 0.5 to 1.5 mm; our model uses 1.0 mm. Feet up to 4 mm on one photographed chair | inferred |

## 1.4 What is perspective and what is real

Cameras were calibrated for four cut-out product photographs by fitting the projected model to the photo outline. A leaning chair photographed close up also looks tapered and twisted. After removing perspective, lens distortion and about 2 pixels of cut-out erosion, these features are **real**: the sideways lean, the sloping rails, the right post projecting above the top rail, the wedge gap between seat and front rail. These are **perspective only**: any apparent front-to-back lean, any difference in lean between the four legs, any taper of the bars.

## 1.5 Discrepancy register

| Item | GLB | FRAMA page (2026) | FRAMA spec sheet (2020) | Our photo measurements | Conclusion |
|---|---|---|---|---|---|
| Height | 793 | 790 | 795 | scale reference | agree within rounding |
| Depth | 400 | 400 | 400 | 395 ± 5 | agree |
| **Overall width** | **544** | **450** | **540** | not measured separately | The web page is wrong. 540 is the right order; "45" may be a transposed 54, or a misplaced dimension bracket in the drawing (inferred) |
| **Seat height** | 438 to 443 | 440 | 450 | about 7 mm higher than the 3D file | The sources disagree, see below |
| **Seat board** | wedge, 29.5 mm left to 34.75 mm right | - | parallel, about 25 mm in the drawing | **even board, 27.4 ± 0.3 mm** (measured in one photo). The same scan on our render of the 3D file gives 33.2 mm, the file itself 33.2 mm at the same place | **Open, the client chooses.** Both seats are supplied |
| **Lean** | 10.0° | name 9.5° | 9.55° and 9.76° (measured in the vector drawing) | 9.1° in four cut-out photos and in three uncut ones, 9.2 ± 0.5° in `frama_2` | 10.0° decided, see below |
| Low stretcher underside, along the leg | 265 | - | about 276 | 12 to 14 mm higher than the 3D file | The sources disagree |
| Section | 30.0 | - | 30.2 to 30.7 | 28.8 plus erosion | 30 mm confirmed |
| Year | - | 2014 | 2009 | - | Design existed by 2009, FRAMA launch 2014 |
| Origin | - | Lithuania | Sweden | - | Production moved after 2020 (inferred) |

**FRAMA's current product page contradicts itself.** Its text (790 high, seat 440) and its 3D file agree with each other. Its photographs show a chair with a lean of about 9.1°, stretchers 12 to 14 mm higher, a seat about 7 mm higher and an even, thinner seat board. The 2020 spec sheet is closer to the photographs. Two explanations are possible and neither is proven: there are two production versions, or the 3D file is a simplified model. This project follows the 3D file, because it is the only source that gives every dimension.

**Lean: 10.0°, decided.** It comes from the only fully dimensioned manufacturer source. The difference to the 9.5° in the name is 7 mm sideways at the top of the back, the difference to the photographed chair (about 9.1°) is about 12 mm. (For the record: 9.5° would change only P02, P04, the seat P12 and the jig step, 61.9 mm instead of 65.2 mm.)

## 1.6 How the original is made

| Question | Answer | Status |
|---|---|---|
| Material and finish | Ash, "stained black" (2020 spec sheet) and "lacquered" (FRAMA Material Guide, ash in black). The exact products and the sheen are not published | verified |
| Joints | Plain butt lines, leg end grain visible on top, no tenon ends, screws, pins or plugs on any outer face | verified on photographs |
| Hidden joint type | Mortise and tenon, dowel or loose tenon | **unknown** |
| Seat | Separate panel between the side rails, grain left to right, no ply lines visible, a natural split on the underside of one used chair. Reads as solid ash | inferred |
| Seat figure | At least one photographed chair (`frama_2.jpg`) shows arched, flat-sawn figure. We follow it: flat-sawn boards with arched figure. See 1.7 | inferred |
| Glue | - | **unknown** |
| Foot pads | None visible, none mentioned | inferred |
| Weight | About 5 to 6 kg in retail snippets; our solid-ash model gives 5.6 kg | inferred |

No source supports a plywood seat, so this project uses solid ash.

## 1.7 Points where the reconstruction can differ from the original in a way you could see

Nothing here was changed to make a calculation pass.

| Point | What we build | Status | Visible effect |
|---|---|---|---|
| Lean | 10.0° (GLB) | decided | about 12 mm further over at the top of the back than on the photographs, 7 mm compared with 9.5° |
| **Seat board** | wedge as in the GLB, or even board (29.5 mm) as on the photographs. Only part P12 differs | **open, the builder chooses** | the wedge looks up to 6 mm thicker at the right-hand end than the photographed seat, the even board about 2 mm |
| Seat and stretcher height | as in the GLB | follows from the choice of source | seat about 7 mm lower and stretchers 12 to 14 mm lower than on the photographs |
| Feet and post ends | rounded by about 1 mm | default, 2 to 3 mm on request | the photographed feet look rounder, about 2 to 4 mm |
| Joint lines | closed, painted over in one film | consequence of the colour | on the black original they show as fine dark lines, under opaque paint they almost disappear |
| Seat figure | Flat-sawn boards, arched figure on top, as in one FRAMA photograph | decided | none intended |
| Gap in front of and behind the seat | 1.5 mm at 9 % wood moisture. It follows from the flat-sawn seat, which moves about 1.8 times as much as quarter-sawn wood. The GLB shows no gap | follows from the seat grain | A shadow line that is about 0.2 mm wide in damp summer air and 2.8 mm in dry winter air. It is readable only near the left end, where seat and rail are level |
| Colour | Bright red, RAL 3020, sprayed with open pores. Black stain and clear matt lacquer is the documented alternative | decided | red instead of black, the grain is still visible but weaker |
| Maker's plate under the seat | None. It carries FRAMA's and the designer's names, so do not copy it | default | Only visible from below |

How the gap follows from the wood: ash moves about 0.38 % per 1 % moisture across flat-sawn boards. Rooms at 35 to 60 % humidity bring the wood to about 6.9 to 11.0 % moisture. The gap is set so that 0.2 mm is left at 11 %.

The cutting table for European and American ash, with the allowance for paint, is on drawing sheet C95-17 and in every shop brief.
