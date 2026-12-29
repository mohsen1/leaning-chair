# Joints: strength, stiffness and limits

This document explains how strong the hidden joints of the chair are, how that was calculated, and what is still unknown. It covers **version 3 of the joinery** (milled ash loose twin tenons `H02` to `H07` bonded with slow-set structural toughened epoxy, `src/chair_params.py`) and explains why version 1 (one 10 mm tenon) and version 2 (integral twin tenons with narrow end-grain slots and PVAc) were superseded.

**No joint of this chair has been tested. All strength values below are calculated. A calculation is not a certification.**

Labels: **[V]** verified (read in a source, or checked against theory or a second program), **[C]** calculated with the model, **[I]** inferred, **[U]** unknown.

## 1. Results in short

1. **Mean strength of a type A joint: about 65 N·m.** Version 1 had 48 N·m. The other types reach 20 to 53 N·m (section 5). [C]
2. **A weak joint (1 in 20) may carry only about 57 % of that.** [I]
3. **The glue line fails first**, or the wood right beside it. Tenons, thin walls and the 7 mm of wood above the open mortises are strong enough as long as the cheeks are glued and the shoulder touches. [C]
4. **The back test S2 and sideways test S5b are the hardest static loads.** An average chair uses 108 % of the mean strength at the rear left corner (J03 with J07, 106 % solid model) and 82 % at the right side rail (J09) in S2 (328 N on the back rail at the seat centreline), and 113 % at J01 with J08 in S5b (calibrated beam model; 72 % solid model). So it is **not shown** that the chair passes EN 12520. [C]
5. **Careful sitting is covered for an average joint, not for a weak one.** A person of 110 kg who sits still uses up to 48 % of the mean strength (41 % solid model). Leaning back off centre uses 54 % (51 % solid model). A weak joint (1 in 20) at the left corners or at J09 could fail within days of use by a 110 kg person (section 9). Dropping into the chair is worse: a free fall of 25 mm uses 111 to 138 % of J03 (83 % with soft joints). [C]
6. **Repeated load is as critical as S2.** After 25,000 cycles of test D1 the rear left corner J07/J03 is at 113 % of what remains (J09 drops to 86 %). [I]
7. **The biggest unknown is your own gluing.** After the size of the joints is taken out, published tests from different laboratories still differ by a factor of up to 2.7. This study conservatively uses the lowest (Kasal slip-fit PVAc) cohesive strength baseline while modelling structural toughened epoxy bondline stiffness explicitly. **Break nine sample joints before you build the chair (section 12).**

## 2. Joints of the chair

Every rail or stretcher end is joined into a post or leg with **two milled ash loose twin tenons (`H02` to `H07`)** glued into matching blind mortises in BOTH the post face and the square rail end (`25 mm` rail embedment, `27 mm` rail mortise depth with a `2 mm` bottom glue pocket, full-radius long edges `R2.90` or `R2.40`). Switching from integral twin tenons (version 2) to loose twin tenons removes the unmachinable 4.1 to 6.1 mm deep end-grain slots and allows standard 3-axis CNC machining with practical tolerances (`0.20 mm` thickness clearance, `0.60 mm` height clearance, `±0.08 mm` pair pitch) using slow-set structural toughened epoxy. The moment that matters most bends the rail in its own vertical plane ("strong axis").

| Type | Loose tenon | Joints | Tenons (post + rail), mm | Post / rail mortise depth | Special point |
|---|---|---|---|---|---|
| A | H02 (16 pcs) | J02 J04 J06 J09 J11 J12 J13 J14 | 2 x 5.8 x 25.4 x (23 + 25) | 25 / 27 | post continues above and below |
| B | H03 (4 pcs) | J05 J10 | 2 x 5.8 x 19.4 x (23 + 25) | 25 / 27 | open end of the leg or post, 7 mm of wood above the mortise |
| CA | H04 (2 pcs) | J07 | 2 x 4.8 x 25.4 x (23 + 25) | 25 / 27 | shared corner, long pair |
| KA | H06 (2 pcs) | J03 | 2 x 5.8 x 25.4 x (9 + 25) | 10 / 27 | shared corner, short pair |
| CB | H05 (2 pcs) | J01 | 2 x 4.8 x 19.4 x (23 + 25) | 25 / 27 | shared corner, long pair, open leg end |
| KB | H07 (2 pcs) | J08 | 2 x 5.8 x 19.4 x (9 + 25) | 10 / 27 | shared corner, short pair, open leg end |

Tenon sizes are number x thickness x height x length. At the two shared corners (J01 with J08, J07 with J03) two rails meet in one post at the same height and load the same piece of wood. Their mortises end at the same plane, so the bottom of the short mortises opens into the long ones. The models contain this.

## 3. How the joint model works

- Wood is orthotropic: different stiffness along the grain, radially and tangentially. Ash values come from `research/material_ash.json`. Growth rings are taken parallel to the member faces.
- The glue line on the tenon faces and on the rounded tenon edges is a layer of springs that can fail. Each point carries stress up to a limit **S**, then softens until the energy **Gf** is used up. This describes the glue together with the thin layer of wood next to it.
- The shoulder of the rail is not glued. It can press on the post but not pull. The pressure is limited to the crushing strength of the post across the grain.
- The tenon breaks when its edge stress at the shoulder reaches the bending strength of the wood (105 N/mm² for ash, mean).
- The load grows until the joint cannot carry more. Every bending strength is repeated with other step sizes until two runs agree within 3 %. Some values for combined loads rest on one run. In all cases seen so far a run that went wrong gave too low a value, not too high.

**Peak stresses are not used.** At the sharp inner corners of a joint the calculated stress grows without limit when the mesh gets finer. Such a peak has no meaning as a strength value. The table shows this.

### Verification

| Check | Result | Label |
|---|---|---|
| Patch test, 110 inner nodes | displacement error 5e-11, stress error 6e-10 (relative) | [V] |
| Cantilever against beam theory with shear | deflection 0.998 of theory at 10 mm mesh, bending stress 1.0001 | [V] |
| Same linear joint in CalculiX and in `src/ofe.py`, 23,262 unknowns | displacement and stress differ by about 1e-7 | [V] |
| Same joint with a pressing shoulder in both programs | rotation 0.3 %, displacement 0.4 %; stress field 6 % (post), 8 % (rail), 1 % (tenon); largest stresses within 0.5 % | [V] |
| Fast joint model against the full mesh | rotation within 0.4 %; 1 to 3 % for the half model with glue springs used in the fitting | [V] |

### Mesh study (type A of version 1)

| Mesh size, mm | Stiffness, kN·m/rad | Highest point stress in the glue, N/mm² per N·m | 4 mm average | Mean over the cheeks | Failure moment, N·m |
|---|---|---|---|---|---|
| 7.0 | 3.90 | 0.52 | 0.201 | 0.0313 | 63.0 |
| 5.5 | 3.87 | 0.56 | 0.200 | 0.0311 | 61.2 |
| 4.5 | 3.86 | 0.63 | 0.213 | 0.0310 | 61.1 |
| 3.5 | 3.84 | 0.73 | 0.209 | 0.0309 | 61.1 |

Stiffness, averaged stresses and the failure moment settle. The point stress keeps rising and never settles. This study used trial glue values, so its failure moment is not the design value.

![Mesh study](fig_joint_convergence.png)

## 4. Calibration against published tests

57 test series from five papers were rebuilt as models. The two glue numbers were fitted to the 37 series of Kasal and others (2015 and 2016), because those joints are the closest to the chair: integral tenons, slip fit, PVAc glue, square shoulders without glue. One of them is a 30 mm wide stretcher joint. It reached 65 N·m in the test and the model gives the same value within 1 % (test divided by model 1.01).

Fitted values: S = 5.7 N/mm² and Gf = 0.13 N/mm. Other pairs fit equally well (7.4 with 0.11, or 4.5 with 0.16) and change the result for a type A joint by only 2 %.

| Test campaign | Joint | Series | Test divided by model |
|---|---|---|---|
| Kasal 2016 | integral tenon, T-joint, beech, PVAc | 19 | 0.98 |
| Kasal 2015 | integral tenon, L-joint, beech, PVAc | 18 | 1.03 |
| Derikvand 2014 | loose tenon, beech, PVAc | 15 | 1.28 |
| Hajdarevic 2020 | factory-made corner with press fit | 2 | 2.41 |
| Bas 2024 | Domino 8x40, shoulder not glued (two in bending, one pulled out) | 3 | 2.68 |

![Calibration](fig_joint_calibration.png)

**The short tenons lie outside every test.** The tested tenons were 30 to 50 mm long (Kasal), 15 to 35 mm in the rail and 38 mm in the post (Derikvand), 15 mm in the post and 25 mm in the rail (Bas), 20 and 30 mm (Hajdarevic). The tenons of J03 and J08 are only **9 mm** long. No calibration test and no published test that was found has such a short tenon, so the strength of J03 and J08 is an extrapolation. The 23 mm of the other joints lies inside the tested lengths. J03 is also the weakest corner in the back test. That is why J03 is now one of the sample types (section 12). **[I]**

What this means:

- Inside one test campaign the model hits single series with a scatter of 23 %.
- **Between laboratories the strength level differs by a factor of up to 2.7 for the same calculation.** Geometry does not explain this. The likely reasons are the fit and the way of gluing (inferred). The chair is calculated with the **lowest** level.
- Simple elastic stress measures also work inside one campaign, but not between campaigns. The average shear stress on the cheeks at failure (root mean square) is 1.8 N/mm² in Kasal, 3.1 in Derikvand and 5.4 to 7.4 in the press-fit tests.
- The formula of Derikvand fits its own tests (ratio 1.00). It is a little too high for the tests of Kasal (measured 0.78 of the formula in 2016 and 0.98 in 2015) and too low for the factory joints (measured 2.33). The formula needs the shear strength of the wood. For Kasal's beech this is 10.31 N/mm², as printed in both papers. An earlier version of this document used 14.19 N/mm², the value of Derikvand's beech, and gave 0.59 and 0.73. That was a mistake. It did not touch the joint model or any design value.

**Twin tenons.** Only one publication with single and twin tenons side by side was found: Hajdarevic and others (2020). There the twin tenon was 1.67 times (20 mm long) and 1.48 times (30 mm long) as strong as the single one. The model gives 1.86 and 1.99. The model is too optimistic, so all twin tenon results are multiplied by **0.80**. This correction rests on one paper with beech corners and slightly wider members.

**Transfer from beech to ash.** The glue values are kept the same for ash, because the shear strengths of both woods are similar. This is inferred. If the bond on ash were 20 % weaker, the strength would fall by 18 %.

## 5. Strength and stiffness, version 3

<!-- capacity -->
| Joints | Type | Mean, N·m | 5 %, N·m | Model value top / bottom pressed, N·m | Version 1 mean, N·m | Stiffness, working value (low to high), kN·m/rad |
|---|---|---|---|---|---|---|
| J02, J04, J06, J09, J11, J12, J13, J14 | A | **65** | 37 | 81 / 82 | 47 to 48 | 2.6 (0.7 to 9.5) |
| J07 | CA | **53** | 30 | 66 / 67 | 42 | 2.3 (0.6 to 8.3) |
| J05, J10 | B | **42** | 24 | 64 / 53 | 39 | 1.4 (0.4 to 5.2) |
| J01 | CB | **38** | 22 | 51 / 48 | 34 | 1.4 (0.4 to 5.1) |
| J03 | KA | **26** | 15 | 32 / 33 | 30 | 1.9 (0.5 to 6.8) |
| J08 | KB | **20** | 12 | 25 / 27 | 23 | 1.1 (0.3 to 4.1) |
<!-- end capacity -->

"Mean" is the average expected from many joints made like the ones in Kasal's tests. "5 %" is the value that 1 joint in 20 would not reach. It is a rough estimate: 0.57 x mean, from the scatter of the model (23 %), of single joints (15 %), of the change from beech to ash (15 %), of workmanship (10 %) and of the twin tenon correction (10 %). The numbers for species, workmanship and correction are judgement. The unknown bond level is not inside this value.

"Top pressed" means that the upper shoulder presses on the post, "bottom pressed" the lower one. In `fea/joint_capacity.json` these are called "plus" and "minus". The convention is the same for all 14 joints: plus means that the far end of the rail is pushed up and the joint opens at the bottom. The design mean is 0.80 x the lower of the two model values.

### Cross-check without the joint model

The formula of Derikvand for one tenon, in ash (shear strength 13.0 N/mm²), times 0.87 to match Kasal's tests, times the published gain of a twin tenon (1.48 to 1.67, Hajdarevic 2020):

<!-- formula2 -->
| Type | Formula, one tenon of this size, N·m | Scaled to Kasal's tests | Times the published gain 1.48 to 1.67 | Design mean used here, N·m |
|---|---|---|---|---|
| A (J02) | 50 | 44 | 65 to 73 | **65** |
| B (J05) | 39 | 34 | 50 to 57 | **42** |
| CA (J07) | 50 | 44 | 65 to 73 | **53** |
| CB (J01) | 39 | 34 | 50 to 57 | **38** |
| KA (J03) | 20 | 17 | 26 to 29 | **26** |
| KB (J08) | 15 | 13 | 20 to 22 | **20** |
<!-- end formula2 -->

- For A, B, KA and KB the design mean lies at the lower end of the formula values or inside them. This supports the 68 N·m and the 26 N·m used here. [I]
- For J07 and J01 the design mean is lower than the formula. The formula does not know that two joints share one post and that these tenons are thinner. The lower value is used.
- The formula was tested with tenons 15 to 35 mm long and 8 mm thick, so for J03 and J08 it is an extrapolation as well.

Compared with version 1 the short tenons at the shared corners (J03, J08) became slightly weaker and the long ones (J07, J01) stronger. That is intended: the long pairs carry the larger loads.

### Other loads

| Load, type A | Version 1 | Version 3 (x 0.80) |
|---|---|---|
| Bending, strong axis | 48 N·m | 65 N·m |
| Bending, weak axis (sideways) | 41 N·m | 46 N·m |
| Pulling the rail straight out | 4,160 N | 5,053 N |
| Twisting the rail | 23 N·m | not calculated |
| Shear | 2,410 N | not calculated |

Torsion and shear strength have never been checked against tests, neither here nor in the papers used. **[U]**

### Version 1 and other methods

| Joint (version 1) | Model, N·m | Elastic shear measure | Derikvand formula | The same, scaled to Kasal's tests | If the bond were as good as in the press-fit tests |
|---|---|---|---|---|---|
| A (J04, J06, J09, J11 to J14) | 48 | 46 | 49 | 43 | 92 |
| A, tenon 4 mm off centre (J02) | 47 | 44 | 49 | 43 | 71 |
| A, shared corner (J07) | 42 | 42 | 49 | 43 | about 63 |
| B, open end (J05, J10) | 39 | 34 | 39 | 34 | 60 |
| B, shared corner (J01) | 34 | 35 | 39 | 34 | about 51 |
| A short, 13.5 mm (J03) | 30 | 30 | 29 | 25 | about 45 |
| B short, 13.5 mm (J08) | 23 | 23 | 23 | 20 | about 35 |

The formula columns use the shear strength of ash (13.0 N/mm²). "About" values in the last column were not calculated. They are the mean x 1.5, the lowest ratio of the joints that were calculated.

![Moment and rotation](fig_joint_curves.png)

## 6. Which part fails first

At the failure moment the other parts of the joint were compared with their mean strengths.

| Check | Version 1 A | Version 1 B | Version 2 A | Version 2 B | Comment |
|---|---|---|---|---|---|
| Glue line and wood next to it | 100 % | 100 % | 100 % | 100 % | **governs in every case** |
| Bending of the tenon (105 N/mm²) | 46 % | 57 % | 61 % | 77 % | tenon does not break first |
| Shear of the tenon (13 N/mm²) | 18 % | 30 % | not calculated | not calculated | two tenons have 20 to 30 % more section |
| Rolling shear in the post (3.5 N/mm²) | 58 % | 59 % | 61 % | 58 % | limit uncertain, 2.4 to 5.6 |
| Shear along the grain in the post (13 N/mm²) | 36 % | 38 % | 45 % | 48 % | |
| Tension across the grain, splitting (7.5 N/mm²) | 54 % | 59 % | 61 % | 58 % | |
| Shoulder crushing the post (7.1 N/mm²) | 103 % | 107 % | 137 % | 147 % | expect small dents beside the shoulder before failure; the model lets the wood yield there |
| Pull-out alone, largest pull in any load case | 9 % | 15 % | 8 % | 13 % | |

Stresses in the post are averages over 3 mm. Version 2 values are taken at the uncorrected model moment (85 and 64 N·m), so they are on the high side.

Thin walls of version 2 (`src/joint_twin_wood.py`). Stresses at the design mean strength (0.80 x model) as a share of the mean strength of the wood:

| Type | Bending of the tenons | Rib between the two tenons, tension across the grain | Side walls, the same | Blind wall, the same | Highest value anywhere in the post | Shear along the grain | Push on the 7 mm of wood above the mortise |
|---|---|---|---|---|---|---|---|
| A | 49 % | 39 % | 42 % | 12 % | 49 % | 36 % | none, post continues |
| B | 62 % | 40 % | 40 % | 13 % | 47 % | 39 % | 259 of 5,824 N |
| CB (J01) | 56 % | 35 % | 36 % | 14 % | 64 % | 36 % | 123 of 5,460 N |
| KB (J08) | 21 % | 23 % | 28 % | 19 % | 33 % | 24 % | 92 of 3,276 N |
| CA (J07) | 44 % | 35 % | 37 % | 14 % | 62 % | 34 % | none, post continues |
| KA (J03) | 16 % | 26 % | 29 % | 19 % | 31 % | 20 % | none, post continues |

- **Rib (6 mm, at CA and CB 4 mm) and side walls (6 mm).** They work at 23 to 42 % of the mean strength across the grain. They do not govern. The 5 % value of the wood is less than half of its mean (3.4 against 7.5 N/mm²), so a weak or cracked piece can split there before the glue fails. Use sound, straight-grained wood.
- **Wood above the open-end mortises (7 mm, short grain).** As long as the cheeks are glued it takes only a small force. If the cheeks had no glue at all it would get about 2,600 N. Its shear strength is about 3,300 N above the short pairs and 5,500 to 5,800 N above the long ones. It holds, provided it is not split by the clamp or by glue pressure.
- **Blind wall (6 mm) behind the tenons.** In a tight joint it carries almost nothing. If the shoulder does not touch the post, it can see up to 690 N of about 1,080 to 1,250 N (checked for version 1, the wall is the same).
- **Wood left in the post.** At a type A joint 612 of 900 mm² remain (version 1: 660). The bending stress there is in `structure.md`, section 7: at most 27 % of the mean strength.
- **Tension across the grain beside J09** under the full S2 load: 4.0 N/mm² in the model of the whole chair and 3.3 N/mm² in the joint model, averaged over 3 mm. The mean strength is 7.5 N/mm², the 5 % value 3.4 N/mm².

Stress and damage in the glue on one flat face of the version 1 joint (type A). The glue starts to soften at a small part of the failure moment. The load then moves to the rest of the face until nothing is left to take over.

![Stress in the glue line](fig_joint_traction.png)

## 7. Variants, and why version 2

All variants keep the outside of the chair unchanged. Gain means the change of the weaker bending direction against version 1.

| Rank | Variant | Type A | Type B | Comment |
|---|---|---|---|---|
| 1 | **Two tenons, 6 mm each, 26 (B: 20) high** | **+42 %** (model +77 %, corrected x 0.80) | **+28 %** (model +60 %) | chosen |
| 2 | One tenon 12 x 26 x 25 (B: 12 x 22 x 25) | +24 % | +19 % | blind wall only 4 mm |
| 3 | PU glue instead of PVAc | about +18 % | about +18 % | average of tests by Kasal; one group became weaker [V] |
| 4 | One tenon 12 x 26 x 23 (B: 12 x 22 x 23) | +16 % | +13 % | |
| 5 | Height 26 (B: 22) | +9 % | +7 % | |
| 6 | Thickness 12 | +9 % | not calculated | |
| 7 | Glue on the shoulder too | +7 % | +12 % | tests on Domino joints: +23 % closing, -6 % opening [V] |
| 8 | Length 25 | +6 % | +4 % | blind wall 4 mm |
| 9 | Clearance 0.05 / 0.20 / 0.30 mm instead of 0.10 | +2 / -1 / -2 % | | elastic effect only, see below |
| 10 | Height 22, thickness 8, length 20 | -8, -8, -9 % | | |
| 11 | Height 20 | -14 % | | |
| 12 | Shoulder does not touch the post | **-16 %** | | bad fit |
| 13 | Rounded tenon edges without glue | **-50 %** | | glue only on the flat faces |

Epoxy: no test of an epoxy tenon joint was found. In published lap shear tests it is about as strong as PVAc on wood that is well fitted. It fills gaps better. **[I]**

**Interlocking the tenons at the shared corners does not pay.** With both tenons cut into each other J08 gains 17 % but J01 loses 27 %; at the rear corner J03 gains 7 % and J07 loses 37 %. The solution with one long and one short pair is better.

![Variants](fig_joint_variants.png)

**Recommendation: keep version 2.** With version 1, five of the fourteen joints reached 100 % of their mean strength or more in the back test S2, J09 even 140 %. The largest single tenon that fits into 30 mm lowers that to 115 % only.

### An option that was not taken: three tenons of 4 mm for the short pairs

**Decision: version 2 stays as it is, with two short tenons of 6 mm. No test of a joint with three tenons exists, so nobody can say how much of the calculated gain is real.** The option is not in the drawings. It is described here so that the reason can be checked.

J03 and J08 are the weak side of version 2. By calculation one change would help and stay hidden: three short tenons of 4 mm (centre distance 8 mm, 26 mm high, 9 mm long) instead of two of 6 mm. The wood section stays the same, the glued area grows by half. The walls become 5 mm and the ribs 4 mm.

| Rear left corner | Two of 6 mm (version 2) | Three of 4 mm (option) |
|---|---|---|
| J03, model value | 32 N·m | 39 N·m |
| J03, mean with the factor 0.80 | 26 N·m | 31 N·m |
| J07, model value | 64 N·m | 64 N·m |
| Use of the corner in S2, all forces of the solid model | 108 % | 91 % |
| Use of the corner in the repeated load D1, share of the strength that is left | 111 % | 94 % |
| Use of J03 at a free fall of 25 mm | 97 to 124 % | about 79 to 101 % |

No test of a joint with three tenons was found. The factor 0.80 comes from twin tenons and may be too high for three. The model is already too optimistic for two tenons, and 9 mm is outside every test. J08 was not calculated for this option. If the J03 samples come out too weak and better gluing does not help, this option could be tried, but only with its own samples.

## 8. Use under static load

"Use" is the load divided by the mean strength. All six forces at the rail end act together: bending in both directions, twist, pull and shear in both directions. At the shared corners both rails act at once.

<!-- static -->
| Use of the mean strength, % | J01+J08 | J02 | J03+J07 | J04 | J05 | J06 | J09 | J10 | J11 | J12 | J13 | J14 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 seat, 1300 N | 58 | 28 | 53 | 22 | 10 | 8 | 27 | 49 | 5 | 4 | 5 | 6 |
| S2 seat and back | 52 | 19 | **108** | 48 | 32 | 20 | 82 | 35 | 36 | 34 | 72 | 59 |
| S3 front edge, 1300 N | 63 | 42 | 27 | 12 | 6 | 5 | 25 | 61 | 12 | 9 | 10 | 14 |
| S4 legs pushed forward | 85 | 40 | 44 | 20 | 4 | 4 | 26 | 52 | 24 | 31 | 35 | 55 |
| S5a sideways to the lean side | 96 | 84 | **102** | 66 | 30 | 15 | 24 | 55 | 5 | 7 | 10 | 11 |
| S5b sideways, other side | **113** | 10 | **104** | 10 | 12 | 16 | 23 | 49 | 8 | 7 | 10 | 11 |
| D1 seat and back, one of 25,000 | 34 | 15 | 73 | 32 | 22 | 13 | 55 | 24 | 23 | 22 | 48 | 39 |
| D2 front corner, one of 20,000 | 27 | 33 | 13 | 13 | 3 | 2 | 23 | 42 | 2 | 2 | 10 | 13 |
| U1 person of 110 kg, centred | 48 | 24 | 44 | 18 | 8 | 6 | 25 | 40 | 4 | 3 | 4 | 5 |
| U2 the same, off centre, leaning back | 22 | 10 | 54 | 29 | 16 | 8 | 48 | 35 | 16 | 17 | 27 | 22 |

For 100 of the 140 pairs of joint and load case the forces of the solid model of the whole chair were also used; the larger value counts. The rest rests on the beam model of the frame. For joints below about 15 % a simple sum on the safe side was used instead of the joint model.
<!-- end static -->

![Use of the joints](fig_joint_utilisation.png)

How to read the table:

- 100 % means that an average joint is just about to fail. A weak joint (1 in 20) fails at about 57 %.
- Values of 100 % or more are bold. The load of test S2 is 1450 N on the seat together with 328 N on the back rail on the true seat centreline (`structure.md`, section 5). With the older high-end bound (356 N), J03/J07 rises from 106 to 112 % and J09 from 82 to 86 %.
- Joints J01 and J08 sit in one post, J03 and J07 in another. The value holds for the pair, with both rails loaded at once.
- Both the solid model and the calibrated beam model now agree closely in S2 (J03/J07: 106 % solid vs 108 % beam; J01/J08: 52 % solid vs 34 % beam). In S5b the calibrated beam model is stiffer at the left corner and gives 113 % at J01/J08 against 72 % in the solid model; the larger value is reported.
- Twist and shear matter. For J09 in test S2 the bending moment alone gives 62 % of the mean strength; all six forces together give 82 %.

Version 1 for comparison: J09 reached 140 % and four more joints 106 % in S2.

### Dropping into the chair

The impact calculation in `structure.md`, section 11, gives the bending moment in every joint when a 110 kg person drops onto the seat. The joint with the highest use is **J03**, because it has the short tenons:

| Free fall | Use of J03, % of the mean strength |
|---|---|
| 5 mm | 66 to 69 |
| 10 mm (about the same as sitting down hard) | 79 to 90 |
| 25 mm | 111 to 138 |
| 50 mm | 139 to 191 |

These values are for stiff joints and count bending only. With soft joints (1,000 N·m per radian) a fall of 25 mm uses 83 %.

## 9. Repeated load

No fatigue test of a glued mortise and tenon joint was found. **[U]** The values below use the curve for solid wood in bending: 65 % of the short-term strength remains after 20,000 to 25,000 cycles. **[I]**

<!-- fatigue -->
| Joint | D1, mean joint | D1, weak joint (5 %) | D2, mean joint | D2, weak joint (5 %) | Years of daily use, mean joint | Years, weak joint |
|---|---|---|---|---|---|---|
| J01 | 52 | 92 | 41 | 73 | 2.2 | under 0.1 |
| J02 | 23 | 41 | 50 | 89 | over 100 | 17.4 |
| J03 | **113** | **199** | 20 | 34 | 8.6 | under 0.1 |
| J04 | 49 | 87 | 20 | 35 | over 100 | 88.9 |
| J05 | 33 | 59 | 5 | 9 | over 100 | over 100 |
| J06 | 21 | 36 | 3 | 5 | over 100 | over 100 |
| J07 | **113** | **199** | 20 | 34 | 8.6 | under 0.1 |
| J08 | 52 | 92 | 41 | 73 | 2.2 | under 0.1 |
| J09 | 86 | **151** | 35 | 61 | over 100 | under 0.1 |
| J10 | 36 | 64 | 64 | **113** | 55.9 | under 0.1 |
| J11 | 36 | 63 | 3 | 5 | over 100 | over 100 |
| J12 | 34 | 60 | 4 | 6 | over 100 | over 100 |
| J13 | 74 | **131** | 14 | 26 | over 100 | 16.9 |
| J14 | 61 | **107** | 20 | 35 | over 100 | over 100 |
<!-- end fatigue -->

**Years of daily use.** Assumed use for a heavy person (110 kg): 14 normal sits a day (1.2 x weight), 1 hard sit (1.6 x weight), 30 times leaning back off centre, 5 pushes off the front edge, once a week a hard push against the back (60 % of test S2), once a month dragging or tilting sideways while seated (half of S5a and half of S5b). This spectrum is an assumption, not a measurement.

For average joints the calculated life is over 100 years, except for J03 and J07 (about 38 years each).

**For a weak joint (1 in 20) it is practically zero, and normal sitting is enough to cause that.** The table shows how much of its strength a weak joint uses each time, in %. Weak means 0.57 x the mean. "Fails at once" means that the load is higher than the strength.

<!-- weak -->
| Person and event | Average J03/J07 | Weak J03/J07 | Weak J01/J08 | Weak J09 | Weak J10 | Weak J02 | How often the worst of the weak joints stands it, by the fatigue line of solid wood |
|---|---|---|---|---|---|---|---|
| 110 kg, sits down normally, 14 times a day | 53 | 94 | **101** | 52 | 86 | 50 | J01/J08: fails at once |
| 110 kg, sits down hard, once a day | 71 | **125** | **135** | 70 | **114** | 66 | J01/J08: fails at once |
| 110 kg, leans back, 60 mm off centre, 30 times a day | 54 | 95 | 40 | 85 | 62 | 18 | J03/J07: about 3 times |
| 110 kg, pushes off from the front edge, 5 times a day | 22 | 39 | 92 | 36 | 88 | 61 | J01/J08: about 9 times |
| hard push against the back, once a week | 65 | **114** | 55 | 87 | 37 | 20 | J03/J07: fails at once |
| 80 kg, sits down normally, 14 times a day | 39 | 68 | 74 | 38 | 62 | 36 | J01/J08: about 2,000 times |
| 80 kg, sits down hard, once a day | 52 | 91 | 98 | 51 | 83 | 48 | J01/J08: about 1 times |
| 80 kg, leans back, 60 mm off centre, 30 times a day | 39 | 69 | 29 | 62 | 45 | 13 | J03/J07: about 6,600 times |
| 80 kg, pushes off from the front edge, 5 times a day | 16 | 28 | 67 | 26 | 64 | 44 | J01/J08: about 13,000 times |
<!-- end weak -->

- **A weak joint at the left corners (J01, J03, J07, J08) or at J09 could fail within days of use by a 110 kg person.** The reason is ordinary sitting: one hard sit a day is already more than a weak J03, J07, J01 or J08 can carry, and a weak J09 is close to its limit every time the person leans back. The weekly push against the back only adds to this. A weak J10 comes close to its limit in the hard sit once a day.
- For a person of 80 kg the loads are about a quarter lower. The hard sit still uses 84 % of a weak J03.
- The number of repeats comes from a curve for solid wood in bending. For glued joints there is no such curve. Read the numbers as "a few days" or "many years", not as exact counts.
- The bond level in this document is the lowest one found in published tests. Better gluing makes every joint stronger, also the weak ones. **Weak joints must be found and avoided: by samples, by careful gluing, and by checking the finished chair for movement at the corners.**

These lives are extremely sensitive: 10 % more stress shortens the calculated life about four to seven times. They show which joints are critical. They are not a promise of service life.

## 10. Stiffness for the frame model

The model with perfect glue is much stiffer than real joints. For Kasal's joints it is 12 to 15 times stiffer than the measured rotation. The reasons are not known. Likely ones are slip in the test set-up, soft glue and small gaps at the shoulder.

- Use the **working value** in the table of section 5 for normal calculations.
- Repeat every important result with the low and the high value.
- Softer joints lower the moments in the joints a little and raise the sway a lot. In the back test the largest joint moment was 41 N·m with soft joints and 50 N·m with stiff ones. The top of the back moved 46 mm and 16 mm (version 1, frame model).

## 11. What the workshop must get right

1. **Glue all round with slow-set structural toughened epoxy.** Coat the flat cheeks, full-radius long edges (`R2.90`/`R2.40`) of every loose tenon (`H02` to `H07`), and both post and rail mortise walls with thickened slow-set structural epoxy (West System G/flex 650 or 105/206 + 406 colloidal silica, 45 to 60 minutes open time). Without glue on the rounded edges about half of the strength is lost.
2. **The shoulder must touch the post all round.** Test every joint dry. A gap costs about 16 %, and the blind wall is then loaded.
3. **Practical epoxy fit.** `0.20 mm` total clearance in thickness (`0.10 mm` per cheek), `0.60 mm` total clearance in height (clears +4 % MC cross-grain swell without seizing), and a `2.0 mm` bottom glue pocket in every `25/27 mm` mortise (`1.0 mm` in the `10 mm` short mortises).
4. **Pair pitch accuracy.** The centre distance of each twin mortise pair must hold within `±0.08 mm` so the `0.20 mm` clearance guarantees hand-slip dry assembly without starving any epoxy cheek.
5. Do not squeeze the open leg ends across the 7 mm of wood above the mortise.
6. Put a thin film of epoxy on the shoulder too and wipe every squeeze-out immediately with isopropyl or denatured alcohol (epoxy cures rock-hard and blocks paint if left behind).

## 12. Test samples before you build the chair

Because the bond level is unknown by a factor of up to 2.7, **break sample joints first**. Same wood, same cutters, same structural toughened epoxy, same person.

**Nine samples, three of each type:**

| Type | Joint | What is glued | Why this one |
|---|---|---|---|
| A | J09 | rail end into a post piece (`2 x H02`) | stands for eight joints |
| CB | J01 | front rail end into a leg piece (`2 x H05`), with the short J08 stub (`2 x H07`) glued into the same piece | front left corner, long pair, open leg end |
| KA | J03 | rear rail end with the 9 mm post tenons (`2 x H06`) into a post piece, with the long J07 pair (`2 x H04`) glued into the same piece | rear left corner, the weakest place in the back test. Its 9 mm tenon length lies outside every published test |

- Three samples per type are the minimum. Five are better: the mean of three samples can be wrong by about 12 %.
- Hold the post in a vice and load the rail like a lever, 300 mm from the shoulder. For J01 pull the rail end **down**, towards the foot of the leg: this presses the lower shoulder, as in the sideways test S5b. For J03 the direction does not matter, the joint is the same at the top and at the bottom (calculated 25.7 and 26.1 N·m). Load only the rail of J03, not the glued J07 stub.
- Note the force at which it breaks and the place where it breaks.

### The rule

The limits follow from the highest bending moment that any static laboratory test puts on this type of joint in the solid model of the whole chair. The mean of the samples must reach `min(1.15 x demand, floor(expected mean))` so the target never exceeds the calculated expectation, with no single sample below `0.90 x demand`. A mean below `1.00 x demand` means: do not build.

| Moment, and force at 300 mm | Type A, J09 (and seven others) | Type CB, J01 | Type KA, J03 |
|---|---|---|---|
| **As strong as calculated: build, for normal careful sitting** | mean at least **64 N·m** (213 N), none below **52 N·m** (173 N) | mean at least **35 N·m** (117 N), none below **27 N·m** (90 N) | mean at least **25 N·m** (83 N), none below **20 N·m** (67 N) |
| **Weaker than calculated: only for one calm adult, loading stops at 100 kg, or improve the gluing and break three new samples** | mean 58 to 64 N·m, or a higher mean with one sample below 52 | mean 30 to 35 N·m, or a higher mean with one sample below 27 | mean 22 to 25 N·m, or a higher mean with one sample below 20 |
| **Do not build** | mean below **58 N·m** (193 N) | mean below **30 N·m** (100 N) | mean below **22 N·m** (73 N) |

**None of this shows that the chair passes the European strength test EN 12520. For that, J09 would need about 74 N·m, J01 about 44 N·m, and J03 about 30 N·m.**

The worst of the three types counts for the chair.

| Where the limits come from | J09 | J01 | J03 |
|---|---|---|---|
| Highest calculated moment, solid model | 57.3 N·m (J02, S5a) | 29.6 N·m (J01, S5b) | 21.5 N·m (J03, S2) |
| The same in the calibrated beam model | 43 N·m (J13, S2) | **43 N·m** (J01, S5b) | 24 N·m (J03, S2) |
| Calculated mean strength | 65 N·m | 38 N·m | 25.7 N·m |

- The factor 1.15 (capped at the calculated expected mean) gives margin for what pure bending leaves out (pull, shear and twist) and small-sample scatter. The factor 0.90 catches a single badly glued joint. Both factors are a choice, not a standard.
- The limits are the same numbers as in `fea/summary.json`, field `sample_test`.

### What the result means

- **If your epoxy joints match the conservative baseline** (15 % scatter), about 1 set of nine samples in 4 clears "as strong as calculated" on all three types (J01 alone clears 83 % of the time). With epoxy joints 10 % stronger than the conservative PVAc baseline, 74 % of sets reach the best outcome; at +20 %, **96 %** reach it (`src/joint_sample_chance.py`, calculated). [C]
- **"Build" does not mean that the chair would pass EN 12520.** With all forces acting together the corner J03/J07 is at 106 % (solid) / 108 % (beam) in S2, and J09 is at 82 %. "Build" means that your joints are at least as strong as the conservative calculation. For an average joint that leaves a factor of about two for careful sitting, and 1.1 to 1.5 for J03 when a heavy person sits down hard (a free fall of 5 to 10 mm).
- **The J03 sample does not contain everything.** In the chair the side rail J07 pulls on the same piece of post at the same time. In the sample only J03 is loaded.
- A mean of **74 N·m** or more for type A, with the other types stronger by the same share (`J01 >= 44`, `J03 >= 30`), would bring an average chair to 100 % or less in every load case of this study, including S2, S5b and the repeated load D1.
- **93 N·m** or more would let 95 % of the type A joints pass every case, if single samples spread by about 18 %. [I]
- The corner joints J01, J03, J07 and J08 would need about 1.5 x their calculated mean for the same: 59, 38, 76 and 30 N·m. [I]
- Types B, CA and KB are not sampled on their own. For them everything rests on the calculation and on the same careful cutting and gluing. CA (J07) and KB (J08) are glued into the J03 and J01 samples, but they are not loaded there.

The table below is stricter. It shows what the calculated mean of type A would have to be **without** any samples, when the full uncertainty of the model counts. All other joints are assumed to rise by the same factor.

<!-- needed -->
| Load case | Critical joint | Use, mean joint | Use, weak joint (5 %) | Mean of type A needed without samples so that a weak joint passes, N·m |
|---|---|---|---|---|
| D1 seat and back, one of 25,000 | J03 | 73 % | 129 % | 129 |
| S5b sideways, other side | J01 | 113 % | 199 % | 129 |
| S2 seat and back | J03 | 108 % | 190 % | 123 |
| S5a sideways to the lean side | J03 | 102 % | 180 % | 117 |
| S4 legs pushed forward | J01 | 85 % | 150 % | 97 |
| D2 front corner, one of 20,000 | J10 | 42 % | 74 % | 73 |
| S3 front edge, 1300 N | J01 | 63 % | 111 % | 72 |
| S1 seat, 1300 N | J01 | 58 % | 102 % | 66 |
| U2 the same, off centre, leaning back | J03 | 54 % | 95 % | 62 |
| U1 person of 110 kg, centred | J01 | 48 % | 84 % | 54 |
<!-- end needed -->

## 13. Verified, inferred, unknown

| Point | Status |
|---|---|
| Solver, linear joint, contact | verified against theory and CalculiX |
| Test results used for fitting | verified, read in the papers |
| Relative strength of single tenon variants | calculated; scatter against tests 23 % |
| Gain of twin tenons | calculated, corrected with one publication |
| Strength of the 9 mm tenons (J03, J08) | **extrapolated**: the length lies outside all calibration tests |
| Three tenons instead of two | calculated only, no test exists, option not taken |
| Ash behaves like beech in the glue line | inferred |
| Strength level of your own joints | **unknown** until samples are broken |
| Torsion and shear strength of the joints | calculated, never compared with tests |
| Fatigue of the glued joint | unknown; solid wood values used |
| Effect of moisture changes, ageing, creep | not calculated |

## 14. Files and how to repeat the work

| File | Content |
|---|---|
| `fea/joint_capacity.json` | stiffness, mean and 5 % strength for each joint, version 2 |
| `fea/joint/capacity_v1.json` | the same for version 1 |
| `fea/joint/utilisation_static_v2.csv`, `utilisation_fatigue_v2.csv` | use per joint and load case; files without `_v2` are version 1 |
| `fea/joint/v2_*.json`, `twin_*.json`, `twincorner_*.json` | model results for twin tenons, before the factor 0.80 |
| `fea/joint/variants.csv`, `variants_summary.csv` | variants |
| `fea/joint/combined.csv`, `combined_*.json` | version 2 joints under all end forces of the solid chair model |
| `fea/joint/twin_wood.json` | stresses in the wood around the twin tenons |
| `fea/summary.json` | the main numbers for the manual, with the limits for the samples |
| `fea/joint/capacity_methods.csv`, `capacity_methods_v2.csv` | cross-check with the literature formula |
| `fea/joint/daily_use_weak_joint.csv` | daily use of weak joints, event by event |
| `fea/joint/sample_chance.json` | how likely each outcome of the nine samples is |
| `fea/joint/calibration.csv`, `calibration.json` | tests against model |
| `fea/joint/failure_modes.csv`, `verification.json`, `convergence.csv` | checks |

Order in `src/`: `demand.py`, `verify_fe.py`, `joint_convergence.py`, `joint_reduce.py`, `joint_calib.py run`, `joint_fit.py`, `joint_shoulder.py`, `joint_capacity.py pure`, `shear`, `cases`, `levels`, `joint_variants.py`, `joint_variants.py critical`, `joint_sensitivity.py`, `joint_twin.py 0 1 2 3 4 5 6`, `joint_twin_corner.py FL_a FL_c RL_a RL_c RL_t`, `joint_twin_valid.py 20` and `30`, `joint_v2.py A B FL RL`, `joint_twin_wood.py`, `joint_twin_combined.py` (after `global_run.py`), `joint_report.py`, `joint_figs.py`, and after `global_summary.py` also `joint_sample_chance.py`. The whole chain takes several hours on one processor core.

## 15. Sources

- Kasal and others 2015, BioResources 10(4), 7009: [L-shaped mortise and tenon joints](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2016/06/BioRes_10_4_7009_Kasal_EHEY_Bending_Moment_Capacity_L_shaped_Mortise_7410.pdf)
- Kasal and others 2016, BioResources 11(4), 9359: [chairs and chair joints](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2016/10/BioRes_11_4_9359_Kasal_KEHE_Static_Loading_Capac_Chairs_Chair_Joint_Strength_10176.pdf); and 11(3), 6836 (T-joints, link in `research/04_joinery.md`)
- Derikvand, Ebrahimi, Eckelman 2014, Wood and Fiber Science: [loose tenons](https://wfs.swst.org/index.php/wfs/article/view/668)
- Hajdarevic and others 2020, BioResources 15(4), 8249: [single and double tenons](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2020/09/BioRes_15_4_8249_Hajdarevic_OMM_Strength_Stiffness_Analys_Standard_Double_Mortise_Tenon_Joints_17584.pdf)
- Bas, Denes, Csiha 2024, Forests 15(2), 343: [Domino and other connectors](https://www.mdpi.com/1999-4907/15/2/343)
- Tankut 2007, Wood Research 52(4), 69: [glue line thickness of tenon joints](https://www.woodresearch.sk/wr/200704/07.pdf)
- Wood values and fatigue curve: `research/material_ash.json`, `research/03_material_ash.md`
