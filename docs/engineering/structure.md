# Strength and stiffness of the whole chair

How the chair carries a person, how far it bends, how hard each joint works, and how sure we can be. Tipping is a separate question, see `stability.md`: **the chair fails two EN 1022 stability cases towards its lean side by calculation.** Joint details are in `joints.md`. A half-page overview is in `README.md`.

Lean 10.0 degrees, ash, flat-cut 10.0 degree floor-parallel feet, joinery version 3 (milled ash loose twin tenons `H02` to `H07` + slow-set structural toughened epoxy) as in `src/chair_params.py`. This is a simulation. It is not a test and not a certificate. No part of it was compared with a real chair.

"Left" and "right" are seen from the front. The chair leans to the right, which is the **left** hand of the person sitting in it.

## 1. Result in short

1. **Careful sitting is covered for an average joint.** A 110 kg person sitting in the middle (U1) loads J02 with 15.5 N·m (24 % of its estimated mean strength of 65 N·m) and uses 41 % of J03/J07 in the solid model (48 % of J01/J08 in the calibrated beam model, all forces). Sitting 60 mm off centre and leaning back (U2) uses 51 % in the solid model (54 % beam model) at J03/J07 and 48 % at J09. The wood works at 6 to 11 % of its bending strength. The back moves 2 to 4 mm. **A weak joint (1 in 20) is not covered:** it holds only about 57 % of the mean, and at the left corners or at J09 it could fail within days of use by a 110 kg person (`joints.md`, section 9). Sample joints and careful epoxy gluing are there to avoid that.
2. **Version 3 loose twin tenons keep the twin-tenon gain while eliminating the unmachinable end-grain slots and PVAc hazards of version 2.** Estimated mean strength of the main Type A joints rose from 48 N·m (version 1) to 65 N·m (`0.80 x` loose-tenon FEA with epoxy bondline stiffness at the conservative Kasal cohesive baseline).
3. **EN 12520 is not shown to be met.** With all forces of the joint acting together (backrest load applied on the true seat centreline, 328 N in S2), three laboratory cases come close to or above the estimated mean strength:
   - seat and back test (S2): 106 % solid / 108 % beam at the shared corner J07/J03, 82 % at J09, 72 % at J13
   - sideways test towards the lean side (S5a): 84 % in J02 (57.3 N·m solid), 102 % beam at J03/J07
   - sideways test away from the lean side (S5b): 72 % solid / 113 % calibrated beam at the shared corner J01/J08 (29.6 N·m solid in J01)

   100 % of the mean means that about half of all chairs would break. In a random study of 3,000 simulated chairs with harmonized strength scatter and all joint forces, 61 % overload at least one joint in S2 (58 % solid model only), 67 % in S5b (20 % solid only), 35 % in S4 and 59 % in S5a (33 % solid only). All of this rests on untested strengths kept at the conservative Kasal slip-fit baseline. EN 12520 Test 13 (backward fall impact onto the rear posts) is not dynamically simulated and must be checked on a physical prototype.
4. **The joints decide, not the wood of the bars or the seat Dominos.** In every test case the bars work at 24 % of their mean bending strength (31 % of p05) or less, and the six 8 x 40 beech seat Dominos plus the 5.9 mm ash seat lip work at at most 1.98 MPa shear (22 % of p05) and 1.06 MPa bearing (worst case S3, D6).
5. The lean by itself costs little. It produces 61 to 63 N·m under 1300 N, shared by six rail ends. Without the lean this part would be close to zero.
6. **Dropping into the chair is the hardest load that a user can put on the joints.** The weak point is J03 (rear rail, left end), which has the short 9 mm post tenons. A 110 kg person falling freely by 10 mm uses 79 to 90 % of its mean strength, by 25 mm 111 to 138 %, by 50 mm 139 to 191 %. With joints as soft as in published tests (1,000 N·m/rad) a 25 mm drop uses 83 %.
7. The model is numerically sound: three meshes agree, forces balance, and CalculiX gives the same answer for the same mesh. The large uncertainty is in the real epoxy-bonded joints (strength and stiffness), which only breaking the nine sample joints can remove.

## 2. What version 3 changed (from version 1 and version 2)

Version 1 had one 10 mm integral tenon in every joint. Version 2 switched to two thin integral tenons side by side, which raised main-joint strength but required unmachinable 4.1 to 6.1 mm deep end-grain slots and tight PVAc tolerances. **Version 3 keeps the twin-tenon geometry and hidden exterior lines, replaces integral tenons with milled ash loose twin tenons (`H02` to `H07`) bonded into blind post and rail mortises with slow-set structural toughened epoxy, bevel-cuts all four feet 10.0 degrees flat parallel to the floor, widens the seat movement gap to 3.5 mm per side (14.0 % MC), and applies the EN 1728 backrest push on the true seat centreline.**

![Use of the joints before and after](fig_global_v1_v2.png)

| Joint | Case | Version 1: moment, N·m | Mean strength, N·m | Use | Version 3: moment, N·m | Mean strength, N·m | Use |
|---|---|---|---|---|---|---|---|
| J02 | S5a | 56.5 | 48 | 118 % | 57.3 | 65 | 88 % |
| J04 | S5a | 40.7 | 48 | 84 % | 42.7 | 65 | 65 % |
| J09 | S2 | 49.7 | 48 | 102 % | 40.6 | 65 | 62 % |
| J13 | S2 | 48.0 | 48 | 99 % | 35.6 | 65 | 54 % |
| J07 | S2 | 39.9 | 43 | 92 % | 44.2 | 54 | 82 % |
| J03 | S2 | 21.1 | 30 | 71 % | 21.5 | 26 | 84 % |
| J01 | S5b | 36.2 | 34 | 106 % | 29.6 | 38 | 77 % |
| J08 | S4 | 13.3 | 25 | 53 % | 12.4 | 21 | 58 % |
| J10 | S4 | 17.5 | 39 | 44 % | 16.9 | 42 | 40 % |
| J09 | D1 | 33.5 | 48 | 69 % | 27.3 | 65 | 42 % |
| J09 | U2 | 23.1 | 48 | 48 % | 21.9 | 65 | 33 % |
| J02 | U1 | 14.5 | 48 | 30 % | 15.5 | 65 | 24 % |

Bending moment alone (solid model). Version 3 strengths come from the orthotropic loose-twin-tenon joint model with epoxy bondline stiffness at the conservative Kasal cohesive baseline, multiplied by 0.80. S2 and D1 moments drop substantially compared with version 2 because the backrest push is now applied at the true seat centreline (328 N / 219 N) rather than biased towards the higher left end of the sloping rail.

- The moments rise by up to 6 % or fall by up to 7 %, because stiffer joints attract a little more load.
- **J03 and J08 lost strength** (30 to 26 and 23 to 20 N·m). Their tenons are 9 mm long instead of 13.5 mm, so that the more important J07 and J01 could get two long ones. This is the price of version 2. It shows when a person drops into the chair (section 11).
- Version 1 of this document compared the moments with a formula value of 49 N·m. The calibrated joint model gives 48 N·m for the same joint, so the older conclusions stand.

## 3. How the chair works

![The lean mechanism](fig_global_mechanism.png)

Think of the chair as two flat side frames (left and right), joined by three cross rails and the seat. Both side frames lean to the right.

- **The feet push up beside the joints, not under them.** A leg that leans 10 degrees has its foot 75 mm to the left of the rail joint on the left side, and 34 mm to the left on the right side. (The two values differ because the right joints sit 65 mm lower.)
- **Force times distance is a turning moment.** Under 1300 N on the seat the left feet carry 434 N and the right feet 866 N. This gives 434 N × 74.7 mm = 32.4 N·m and 866 N × 33.8 mm = 29.3 N·m, together 61.7 N·m. This moment tries to fold the two side frames over to the right.
- **The cross rails stop that.** The ends of the front, rear and back rail are glued square into the legs. They bend into a flat S and hold the moment. In the solid model the six rail ends add up to 61.7 N·m, the same as by hand.
- **The four seat-level ends do most of the work:** 12.7 and 18.0 N·m in the front rail, 10.8 and 14.4 N·m in the rear rail. (These are the parts of the moment that resist the lean. The table in section 6 gives the full moment, which includes bending in the other direction and is slightly larger.) The top back rail takes only 3.0 and 2.8 N·m because it is far from the feet and the legs above the seat are flexible.
- **The seat ties the two side frames together** through its middle pair of loose tenons. How much this helps against sideways movement is tested in section 9. Its outer loose tenons slide, so that the wood can move with the seasons.
- **The low stretchers do almost nothing under vertical load** (about 2 N·m). They work in the front to back direction, when someone leans against the back: then J13 carries almost as much as the rear seat joint.
- **The floor does not have to grip.** All horizontal floor forces are zero without friction. See `stability.md`, section 6.

## 4. The model

![Mesh and grain directions](fig_global_mesh.png)

| Subject | Choice |
|---|---|
| Geometry | all 12 parts and the 6 seat loose tenons from `chair_params.py`, lean 10.0 degrees, both tenons of every joint as real pieces of wood inside real mortises, with the rib of leg wood between them. Part volumes agree with the CAD within about 1 % |
| Elements | 20-node bricks, 27 integration points, own program `src/global_fe.py` with the PARDISO solver |
| Wood | ash, linear elastic, different stiffness in three directions: 13,000 N/mm² along the grain, 1,500 radial, 820 tangential; shear 1,340, 890 and 270 N/mm² |
| Grain | along each leg, along each rail, left to right in the seat (flat-sawn, arched figure on top) |
| Glue line | the four long faces of each tenon are joined to the mortise without a gap. The glue itself has no thickness |
| Tenon tip | free, with the 1 mm glue space |
| Shoulder | can press but not pull, no friction, no glue. This is on the safe side for the joint |
| Seat loose tenons | the middle pair is glued to the rails, the outer four are free to slide front to back and only bear up and down |
| Seat ends | press on the side rails, cannot pull |
| Floor | hard, each foot stands on its lower right edge, can lift off, no friction |
| Stops | on the feet named by the standard, can press only |
| Size of movement | small-displacement theory. The effect of the changed shape under load was checked with the frame model: joint moments rise by 3 to 6 % |

Left out: the 1 mm rounded edges, the rounded ends of the mortises (modelled square), glue flexibility, gaps, creep, moisture.

The shoulders matter. The program finds for each contact point whether it is closed or open and repeats the solution until nothing changes (1 to 11 rounds). In S5a 831 of 3,081 contact points are closed.

## 5. Load cases

Loads from EN 12520:2024 and EN 1728:2012 as listed in `research/02_standards.md`.

| Case | Load | Feet held by stops |
|---|---|---|
| S1 seat static | 1300 N down on the seat centre | none |
| S2 seat and back | 1450 N on the seat, 328 N backwards on the back rail at seat centreline | rear feet, backwards |
| S3 front edge | 1300 N, 100 mm behind the front edge | none |
| S4 leg forward | 1000 N on the seat, 400 N forwards at the rear seat rail | front feet, forwards |
| S5a leg sideways, to the lean side | 1000 N on the seat, 300 N to the right at the left side rail | right feet |
| S5b leg sideways, away from the lean side | 1000 N on the seat, 300 N to the left at the right side rail | left feet |
| D1 durability, seat and back | 1000 N and 219 N, 25,000 times | rear feet |
| D2 durability, front corner | 800 N, 100 mm from the front and the right edge, 20,000 times | none |
| U1 daily use | 110 kg person, centred (1079 N) | none |
| U2 daily use | 110 kg person, 60 mm to the lean side, leaning back with 140 N | rear feet |

**Backrest load height and position (S2 and D1).** EN 1728 places 450 N at 100 mm below the top of the back on the seat centreline (`X = 7.8 mm`). Because there is open air at that height, the force goes into the back rail above it, scaled so the turning moment about the seat stays identical. Version 3 applies this force on the true seat centreline `X = 7.8 mm` (where the loading pad actually bears) and measures the rail top height there (`763.0 mm` above the floor, rail axis `747.8 mm`). The older high-end bound is kept for comparison:

| Top of the back measured | Height above the floor | Load on the rail in S2 | Load on the rail in D1 |
|---|---|---|---|
| **on the true seat centreline (X = 7.8 mm), used here** | 763.0 mm | **328 N** | **219 N** |
| at the high (left) end of the rail, upper bound | 782.6 mm | 356 N | 237 N |

Comparison with the high-end bound (`src/global_backload.py`, superposition error 0.1 N·m):

| Joint | Use in S2 (all forces), 328 N centreline | With 356 N high-end bound |
|---|---|---|
| J07 (with J03) | **106 %** | 112 % |
| J09 | 82 % | 86 % |

**The conclusion stays the same: S2 is not shown to be passed.** If a laboratory puts the full 450 N on the rail without moment conversion, rear moments rise further. The seat load is 1450 N instead of 1300 N so the front feet stay down. Note also that EN 12520 Test 13 (backward fall impact onto the rear posts) is not simulated here and must be checked on a physical prototype.

## 6. Joint moments

![Bending moment in each joint](fig_global_moments.png)

These values are for perfect joints. Real joints are softer. Softer joints share the load better in the sideways tests, but not in the back test:

![Effect of joint stiffness](fig_global_stiffness_sweep.png)

- In S5a the moment in J02 is 20 N·m with joints of 500 N·m per radian, 28 at 1,000, 44 at 4,000 and 49 at 8,000 (beam model).
- In S2 the largest moment stays between 56 and 59 N·m whatever the stiffness, because the push on the back has only one way down to the floor: through the rear legs, the side rails and the low stretchers. **S2 is the test that decides.**
- Published tests on similar joints with one tenon give about 420 to 1,400 N·m per radian (`research/04_joinery.md`, section 3). The solid model behaves like 3,500 to 11,000 in the front, rear and back rail and 6,700 to 22,000 in the side frames, because its glue has no flexibility. The truth lies in between. In the joint model, twin tenons are about 1.4 times stiffer than a single one.

Comparison with the estimated mean strength (`joints.md`, `fea/joint_capacity.json`). **No test of this joint exists.** The strength differs a little with the direction of the moment. The table uses the value that fits each load. The use counts the bending moment only.

| Joint | Static tests, N·m | Mean strength for that direction, N·m | Use | Durability, N·m | Use | Daily use, N·m | Use |
|---|---|---|---|---|---|---|---|
| J01 front rail, left end | **34.8** (S5b) | 40 | **88 %** | 5.6 (D1) | 14 % | 10.8 (U1) | 27 % |
| J02 front rail, right end | **58.0** (S5a) | 69 | **84 %** | 21.3 (D2) | 31 % | 14.9 (U1) | 22 % |
| J03 rear rail, left end (short tenons) | **21.0** (S2) | 26 | **82 %** | 14.2 (D1) | 56 % | 10.2 (U2) | 40 % |
| J04 rear rail, right end | 43.0 (S5a) | 69 | 63 % | 20.1 (D1) | 29 % | 17.9 (U2) | 26 % |
| J05 back rail, left end | 9.7 (S5a) | 52 | 19 % | 4.7 (D1) | 9 % | 4.1 (U2) | 8 % |
| J06 back rail, right end | 6.7 (S5b) | 68 | 10 % | 3.4 (D1) | 5 % | 2.3 (U1) | 3 % |
| J07 left side rail, rear end | **41.2** (S2) | 53 | **78 %** | 27.5 (D1) | 52 % | 15.6 (U2) | 29 % |
| J08 left side rail, front end (short tenons) | 12.4 (S4) | 21 | 58 % | 5.0 (D1) | 25 % | 6.0 (U1) | 28 % |
| J09 right side rail, rear end | 51.2 (S2) | 69 | 75 % | 34.6 (D1) | 50 % | 24.2 (U2) | 35 % |
| J10 right side rail, front end | 19.0 (S2) | 52 | 37 % | 12.5 (D1) | 24 % | 7.2 (U1) | 14 % |
| J11 left stretcher, rear end | 18.0 (S2) | 69 | 26 % | 12.0 (D1) | 17 % | 6.6 (U2) | 10 % |
| J12 left stretcher, front end | 21.4 (S4) | 69 | 31 % | 10.5 (D1) | 15 % | 5.8 (U2) | 8 % |
| J13 right stretcher, rear end | 49.1 (S2) | 69 | 71 % | 32.7 (D1) | 48 % | 17.6 (U2) | 26 % |
| J14 right stretcher, front end | 36.0 (S4) | 69 | 52 % | 23.1 (D1) | 34 % | 11.2 (U2) | 16 % |

### All forces together

A joint never carries bending alone. It is also pulled, pushed sideways and twisted. The calibrated joint model was therefore loaded with all six forces of the solid model at once. At the two shared corners (J07 with J03, J01 with J08) both rails were loaded together, because they pull on the same piece of leg. Values in % of the estimated mean strength:

| Joint | S2 | S4 | S5a | S5b | D1 | U2 |
|---|---|---|---|---|---|---|
| J09 | **96 %** | 16 % | 20 % | 22 % | 65 % | 50 % |
| J13 | 75 % | 35 % | below 11 % | below 11 % | 50 % | 28 % |
| J07 | **108 %** | 26 % | 75 % | 77 % | 72 % | 49 % |
| J03 | **108 %** | 26 % | 75 % | 77 % | 72 % | 49 % |
| J02 | below 29 % | 37 % | 84 % | below 15 % | 11 % | 12 % |
| J04 | 48 % | 19 % | 61 % | below 8 % | 32 % | 28 % |
| J01 | 42 % | 73 % | 58 % | 80 % | 27 % | 14 % |
| J08 | 42 % | 73 % | 58 % | 80 % | 27 % | 14 % |
| J10 | 40 % | 48 % | 24 % | 28 % | 27 % | 8 % |
| J14 | 53 % | 54 % | below 12 % | below 11 % | 35 % | 18 % |

"Below" is a quick estimate on the safe side for lightly loaded joints. The two joints of a shared corner have one common value. `joints.md`, section 8, has the complete table. It takes the larger value of the solid model and the beam model, so some numbers there are higher, above all J01/J08 in S2 (98 % with the beam model, 42 % here).

- **S2 stays critical.** The corner J07/J03 reaches 108 % and J09 96 % of the mean. For J09 bending alone gives 75 %. The rest comes from the 533 N that the rail pushes down on its joint and from 5.3 N·m of twist.
- In S5b the corner J01/J08 gets a lower value than bending alone, because the push of the rails into the post helps the joint.
- A weak piece (the 5 % value is 57 % of the mean) would fail in S2, and also in S4, S5a and S5b.
- **Durability, D1.** Clear wood keeps about 65 % of its short-term strength after 25,000 cycles (inferred from `research/03_material_ash.md`, section 2.6; no data for glued joints were found). Against this reduced strength the use in D1 is 101 % in J09 and 111 % at the corner J07/J03. Without the reduction the values are 65 and 72 %. The durability test is as critical as the static back test.
- In daily use no average joint goes above 51 % (larger of both models). For a weak joint the same load is 90 % of its strength (J09, U2) and 72 % (J03, sitting still). Sitting down hard is more than a weak joint at the left corners can carry, see `joints.md`, section 9.

## 7. Stress in the wood

![Stress along the grain, deformed shapes](fig_global_stress.png)

| Case | Largest stress, full section | Largest stress at a mortise | Where | Use of mean bending strength (105) | Use of the 5 % value (80) |
|---|---|---|---|---|---|
| S1 | 7.3 (P08) | 8.1 | right rear leg, beside J04 | 8 % | 10 % |
| S2 | 18.7 (P02) | 22.9 | right rear leg, beside J13 | 22 % | 29 % |
| S3 | 8.6 (P04) | 11.0 | right front leg, beside J02 | 10 % | 14 % |
| S4 | 19.2 (P04) | 24.8 | right front leg, beside J14 | 24 % | 31 % |
| S5a | 17.6 (P02) | 24.8 | right rear leg, beside J04 | 24 % | 31 % |
| S5b | 11.5 (P01) | 16.8 | left rear leg, beside J03 | 16 % | 21 % |
| D1 | 12.5 (P02) | 15.4 | right rear leg, beside J13 | 15 % | 19 % |
| D2 | 7.5 (P04) | 9.5 | right front leg, beside J02 | 9 % | 12 % |
| U1 | 6.0 (P08) | 6.8 | right rear leg, beside J04 | 6 % | 8 % |
| U2 | 9.8 (P02) | 11.9 | right rear leg, beside J13 | 11 % | 15 % |

All stresses in N/mm². "At a mortise" counts only the wood left beside the mortises (including the axial-force eccentricity `N*(c0 - c_net)` of the asymmetric cut section). The glued tenons carry part of the load, so this is on the safe side.

- The legs are the hardest-working parts, at the mortises for the low stretcher and the seat rails.
- **Tension across the grain in the legs.** This is what would start a split along the leg. Averaged over a sphere of 3 mm radius it reaches 4.4 N/mm² beside J02 in S5a, 3.9 N/mm² beside J03 in S2, and 3.7 N/mm² beside J01 in S5b. The mean strength is 7.5 N/mm², the 5 % value 3.4 N/mm². Choose straight, sound wood (slope 1:20 or better) for all four legs.
- **Seat Dominos (`H01`, D1 to D6) and the 5.9 mm ash seat lip.** Checked explicitly across all 10 load cases in `src/global_post.py` (`fea/global/members_h10.json`). Peak vertical shear on any single 8 x 40 beech Domino is **584 N** (case S3 front edge, Domino D6). Mean shear stress on the twin shear planes of the 5.9 mm ash lip above/below the slot is **1.98 N/mm²** (22 % of the 9.0 N/mm² 5th-percentile shear strength of ash), and slot bearing pressure is **1.06 N/mm²**. The six seat Dominos and seat lip are not critical.
- The seat panel itself is lightly loaded away from the slots (about 3.4 N/mm² along the grain in S3).
- Repeated load: the durability case D1 reaches 15 % of the bending strength. Wood stands about 40 % for tens of millions of cycles.
- The model shows higher peaks at the sharp inner corners of the joints. These peaks depend on the mesh and are not used to judge strength here.

## 8. Stiffness, sway and vibration

Movement of the back rail (solid model, perfect joints, flat-cut feet):

| Case | Movement of the back rail |
|---|---|
| U1 | 1.9 mm to the right |
| U2 | 3.8 mm backwards |
| S1 | 2.3 mm to the right |
| S2 | 8.7 mm backwards |
| S4 | 5.4 mm forwards |
| S5a | 9.0 mm to the right |
| S5b | 3.0 mm to the left |

With softer joints the movement grows. The standard sets no limit for movement.

Stiffness with 800 N on the seat and all feet held:

| Direction | Force per mm at seat height | Movement at the seat per 100 N | Movement at the back rail per 100 N |
|---|---|---|---|
| Sideways, towards the lean side | 92 N/mm | 1.1 mm | 1.2 mm |
| Sideways, away from the lean side | 103 N/mm | 1.0 mm | 1.1 mm |
| Forwards | 205 N/mm | 0.5 mm | 0.6 mm |
| Backwards | 207 N/mm | 0.5 mm | 0.6 mm |
| Twisting about the vertical axis | 193 N·m per degree | | |

The chair is about half as stiff sideways as front to back, because the sides have low stretchers and the front and rear do not. This belongs to the design.

Lowest natural frequencies of the empty chair (flat-cut feet):

| | First | Second | Third |
|---|---|---|---|
| Standing, feet held, shoulders tight | 33 Hz (sideways) | 37 Hz (front to back) | 53 Hz (twisting) |
| Standing, feet held, shoulders open | 29 Hz | 35 Hz | 48 Hz |
| Hanging free, shoulders tight | 57 Hz | 85 Hz | 93 Hz |
| Hanging free, shoulders open | 38 Hz | 53 Hz | 69 Hz |

"Shoulders open" means that only the glued tenons connect the parts. A finished chair that is hung on a cord and tapped should ring between these two sets of values. A first frequency below about 38 Hz would point to a loose joint. This is a suggestion, not a proven test.

## 9. The triangle claim of the designer

The designer says that the leaning frame and the level seat form a triangle that makes the chair stronger. Two models were asked: how far does the frame move sideways under 100 N, with the real seat and with the seat cut free from the side rails? The right feet were held. In the solid model the frame was loaded with 800 N on the side rails, not on the seat, and the coarse mesh was used.

| Model | Without the seat tie | With the seat tie | Gain |
|---|---|---|---|
| Beam model, joints of 3,000 N·m per radian (`src/triangle_test.py`) | 22.8 N/mm | 32.8 N/mm | 44 % |
| Solid model, perfect glue, tight shoulders (`src/global_triangle.py`) | 33.7 N/mm | 36.6 N/mm | 8 % |
| Solid model, shoulders open, only the glued tenons hold | 32.6 N/mm | 35.3 N/mm | 8 % |

**The direction of the claim is right in every model: the seat makes the frame stiffer sideways. The 44 % is not a firm number.** Two things decide how large the gain is:

- **The stiffness of the glued joints.** Sideways stiffness has two sources: the stiff corners of the frame, and the triangle. The stiffer the corners, the less there is left for the triangle to add. In the beam model the gain is 100 % with joints of 1,000 N·m per radian, 44 % at 3,000 and 20 % at 10,000. With the joint springs that were fitted to the solid model it is 21 %.
- **The stiffness of the tie between seat and side rails.** The tie runs through one glued loose tenon of 22 x 8 mm on each side, 14 mm deep in the rail. In the solid model this spot and the side rail around it give way. The beam model uses an assumed, much stiffer spring. If this spring is made ten times softer, the beam model gains 10 %, about the same as the solid model.

Real joints are softer than the glue-perfect solid model, so a real chair should gain more than 9 %. With the soft tie the beam model gives 20 % at 3,000 and 51 % at 1,000 N·m per radian. **A fair statement is: the triangle makes this chair about 10 to 50 % stiffer sideways, depending on the glued joints.** In the solid model the tie also lowers the moment in J02 under 800 N and a 100 N push from 31 to 27 N·m. All joint moments in this document already include the seat.

## 10. Checks of the model

| Check | Result |
|---|---|
| Sum of forces, applied against floor | relative error below 9e-10 in every case |
| Sum of moments | relative error below 0.01 % (weak centring springs under the feet) |
| Work of the loads against stored energy | relative error below 4e-10 in every case |
| Horizontal floor force without friction (S1, S3, U1, D2) | 0.0 N at every foot |
| Contact | every run ended with no point in the wrong state |
| Volume of the parts against the CAD | within about 1 % |
| Mass | 5.61 kg in the model, 5.59 kg in the CAD |
| CalculiX 2.21, case S5a, same coarser mesh (198,108 unknowns) in both programs, closed contacts as springs | largest difference of any point 0.000001 mm out of 9.8 mm; joint moments equal within 0.001 N·m |
| Contact state tested with the CalculiX movements | 2,115 points, none in the wrong state beyond print accuracy |
| Lean mechanism by hand (S1) | 61.7 N·m by hand; 61.7 N·m in the six rail ends and practically nothing in the seat ends of the model |
| Comparison with a real chair | **none** |

The CalculiX check covers elements, wood directions, assembly and stresses. It does not check the search for the contact state, which CalculiX was given.

![Mesh convergence](fig_global_convergence.png)

| Case | Unknowns | Largest movement, mm | Largest joint moment, N·m | Largest stress in a full section, N/mm² |
|---|---|---|---|---|
| S2 | 168,582 / 336,324 / 479,265 | 14.15 / 14.58 / 14.68 | 50.5 / 51.2 / 51.3 | 22.8 / 22.9 / 22.9 |
| S5a | 168,582 / 336,324 / 479,265 | 9.78 / 9.94 / 9.97 | 57.9 / 58.0 / 58.2 | 16.3 / 17.8 / 17.8 |

Three meshes: 11,023, 22,522 and 32,742 bricks, refined at the joints. From the middle to the finest mesh the largest movement changes by at most 0.7 %, the largest joint moment by at most 0.2 % and the stress by at most 0.1 %. The middle mesh is used for all other results. Only the two critical cases were run on all three meshes. For version 1 five cases were run, with changes of at most 1.8 %.

**Comparison with the beam model `frame3d.py`.**

![Solid model against beam models](fig_global_compare.png)

With its first joint springs (3,000 N·m per radian) the beam model moves 17 to 79 % more than the solid model, and it gives 33 instead of 58 N·m in J02 for S5a. With springs fitted to the solid model the movements agree within 13 % (S3: 26 %) and the average difference over all joints is 0.6 to 2.6 N·m per case. The largest moment is still 20 % lower in S5a (47 against 58) and 7 % higher in S2 (55 against 51), because a beam model has no finite joint size and no shoulders that open. `fea/demand.json` was made with the first springs. The strength judgement in this document uses the solid model.

By hand, the moment that the lean and the sideways push put on the rail ends can be compared with the model in six cases:

| Case | By hand, N·m | Six rail ends, N·m | Seat ends, N·m | Sum in the model, N·m |
|---|---|---|---|---|
| S1 | 61.7 | 61.7 | 0.0 | 61.7 |
| S3 | 61.7 | 61.9 | -0.2 | 61.7 |
| S5a | 150.4 | 137.4 | 13.3 | 150.7 |
| S5b | 88.8 | 58.7 | 30.5 | 89.2 |
| D2 | 29.1 | 34.3 | -5.2 | 29.1 |
| U1 | 51.2 | 51.2 | 0.0 | 51.2 |

The sums agree within 0.4 N·m.

## 11. Impact

![Impact force and joint moment over time](fig_global_impact.png)

A time-stepping calculation (`src/impact.py`) on the beam model with the fitted joint springs, the mass of every part, and feet that can lift off and land again. The chair gives way 1 mm per 1,880 N at the seat centre. Use means moment over estimated mean strength, bending alone, for the joint with the highest use. Pull, shear and twist are not included. In the static cases on the seat they add about 6 points at J03 (S1: 43 % with bending alone, 49 % with all forces).

**EN 1728 seat impact, 25 kg from 180 mm.** The impactor has a 17 kg body on springs (6.9 N/mm, 1040 N preload) above an 8 kg striking head. The stiffness of the sand-filled leather pad and the foam is not published. It decides the result:

| Pad and foam, N/mm (assumed) | Peak force, N | Largest joint moment, first hit | When the feet land again | Highest use |
|---|---|---|---|---|
| 100 | 2,518 | 31 N·m | 7 N·m | 101 % (J03) |
| **200 (base value)** | 3,106 | 44 N·m | 40 N·m | 139 % (J03) |
| 500 | 3,778 | 71 N·m | 82 N·m | 320 % (J03) |
| 1,000 | 4,553 | 91 N·m | 91 N·m | 341 % (J03) |

- At the second impact point the highest use is 123 % (100 mm behind the front edge, J01) and 116 % (80 mm from the lean-side edge of the seat, J03), both with the base value.
- **This test is not shown to be passed.** With the base value J03 is above its mean strength. With softer joints (1,000 N·m per radian) the highest use with the base value is 120 % (J03).
- The chair jumps after the hit. The landing on a perfectly hard floor is a worst case of the model.
- Wood and glue are somewhat stronger for a few milliseconds (about 10 % for one second, more for less, `research/03_material_ash.md`, section 2.6). This reserve is not counted.
- Halving the time step changes the peak moment by 0.1 %.

**A 110 kg person dropping onto the seat.** One mass (83 % of the body) on a spring and damper with values from seated-person vibration studies:

| Free fall, mm | Peak force, N | Times body weight | Largest joint moment, N·m | Highest use of the mean strength |
|---|---|---|---|---|
| 5 | 1,467 to 1,806 | 1.4 to 1.7 | 20 to 22 (J02) | 66 to 69 % (J03) |
| 10 | 1,751 to 2,088 | 1.6 to 1.9 | 26 to 27 (J02) | 79 to 90 % (J03) |
| 25 | 2,526 to 2,769 | 2.3 to 2.6 | 34 to 40 (J02) | 111 to 138 % (J03) |
| 50 | 3,459 to 3,621 | 3.2 to 3.4 | 45 to 55 (J02) | 139 to 191 % (J03) |
| 100 | 4,779 to 4,943 | 4.4 to 4.6 | 66 to 77 (J02) | 205 to 267 % (J03) |
| 200 | 6,646 to 6,821 | 6.2 to 6.3 | 99 to 108 (J02) | 325 to 375 % (J03) |

The two numbers come from two assumptions about the damping of soft tissue at first touch. Published measurements give about 1.6 times body weight for sitting down hard ([BIFMA study](https://cdn.ymaws.com/www.bifma.org/resource/resmgr/standards_overview/measuring_humans_for_heavy_d.pdf), read only as a search summary). That matches a free fall of 5 to 10 mm here and uses 66 to 90 % of the strength. With soft joints (1,000 N·m per radian) a fall of 25 mm uses 83 % and a fall of 50 mm 120 %. A real person slows the fall with their legs. A free fall of 25 mm or more happens when someone lets go too early, stumbles into the chair, or when children jump on it. **Then a joint can break, J03 first.** The estimate is on the hard side: stiff joints, no reserve for the short duration, no help from the legs.

## 12. What the result depends on

Beam model with random input, 3,000 simulated chairs (`src/sensitivity.py`). Joint strength scatter is harmonized directly with `SD2` from `fea/joint/calibration.json` (total log-sigma ~0.34 including per-joint scatter), and joint stiffness runs from 1,000 to 11,500 N·m per radian.

![Spread of joint use](fig_global_montecarlo.png)

![Which input matters](fig_global_tornado.png)

| Case | Largest joint moment, N·m: middle value (5 % to 95 %) | Share of chairs with an overloaded joint, **all joint forces** (solid only) | The same, bending only | Movement of the back, mm |
|---|---|---|---|---|
| S1 | 14 (12 to 16) | 8.3 % (3.4 %) | 1.0 % | 3.3 (2.1 to 5.4) |
| S2 | 45 (40 to 53) | **60.5 %** (58.2 %) | 45.8 % | 14.8 (9.4 to 29.5) |
| S3 | 21 (19 to 24) | 12.4 % (3.9 %) | 2.7 % | 2.5 (1.6 to 4.0) |
| S4 | 38 (31 to 43) | **34.7 %** (23.1 %) | 8.1 % | 10.2 (6.5 to 21.1) |
| S5a | 34 (21 to 48) | **58.5 %** (33.1 %) | 20.8 % | 12.9 (9.0 to 18.8) |
| S5b | 43 (41 to 45) | **67.1 %** (20.1 %) | 63.7 % | 5.4 (3.9 to 8.3) |
| D1, after 25,000 loads | 30 (27 to 35) | **65.2 %** (63.7 %) | 10.1 % | 9.6 (6.1 to 18.9) |
| D2, after 20,000 loads | 14 (7 to 20) | 10.9 % (10.8 %) | 0.3 % | 2.8 (1.7 to 4.6) |
| U1 | 12 (9 to 16) | 3.7 % (1.5 %) | 0.2 % | 2.7 (1.7 to 4.5) |
| U2 | 20 (17 to 24) | 6.4 % (5.3 %) | 3.0 % | 7.1 (4.4 to 13.9) |

- **The column "all joint forces" counts.** The same 2,000 chairs were judged twice. "Bending only" compares the bending moment with the bending strength. "All joint forces" starts from the use with bending, pull, shear and twist together (the larger of the solid and the beam model, `joints.md`, section 8) and lets the bending part vary as in the random study. The part from pull, shear and twist is kept constant. This is a simplification.
- The shares with all forces are higher, except in S5b. There the push of the rails into the post helps the corner J01/J08.
- With the forces of the solid model alone the shares are 66 % in S2, 12 % in S4, 25 % in S5a, 24 % in S5b and 72 % in D1.
- D1 and D2 are compared with the strength that is left after the load cycles, about 65 % (curve for solid wood, no data for glued joints).
- S2 and D1 use the careful back load of section 5.
- The spread of the estimate itself is not included: a factor of more than 2 between laboratories, see `joints.md`. If all strengths are too high or too low, all shares move together.
- Joint strength and joint stiffness decide almost everything. Both can only be measured on sample joints.
- Wood stiffness has a small effect. Density, 0.16 mm in the section and 0.25 degrees of lean have practically none.
- **Lean 9.5 instead of 10.0 degrees** (background only, 10.0 is confirmed) changes the joint use by at most 4 % of its value and the sway by 0.1 mm in the beam model. The solid model says the same: the moments above 30 N·m in S2 and S5a change by at most 2 %.
- Softer joints make the chair sway more but relieve J02 in the sideways test.
- With bending only, nearly all overloaded chairs in U2 and D2 are chairs that start to tip, because the random load position falls outside the feet on the lean side. Read them as a stability warning, not as joint failure. With all forces the 12 % in D2 come from J10, the front end of the right side rail.
- The beam model gives J01 39 N·m in S5b (solid model 35) and J02 42 N·m in S5a (solid model 58, perfect joints).
- The study uses 2,000 samples, so shares below 0.5 % are not reliable.

Mean strength of a type A joint at which at most 5 % of the simulated chairs are overloaded (all other joints raised by the same factor):

| Case | Factor on the estimated strength, all forces | Mean strength of a type A joint, all forces, N·m | The same, bending only, N·m |
|---|---|---|---|
| D1, after 25,000 loads | 1.74 | 120 | 96 |
| S2 | 1.69 | **116** | 94 |
| S4 | 1.34 | 92 | 64 |
| S5b | 1.30 | 89 | 98 |
| S5a | 1.28 | 88 | 69 |
| S1 | 0.79 | 54 | 41 |
| U2 | 0.82 | 56 | 43 |
| U1 | 0.70 | 48 | 35 |

### The other seat form (even board)

FRAMA's product photo shows an even seat board, measured about 27.5 to 28 mm thick. `chair_params.SEAT_FORM` = 'even' is an even board of 29.5 mm, so that its top stays flush with both side rails. The default is the wedge from FRAMA's 3D file (29.5 mm at the left end, 34.75 mm at the right). Only part P12 differs. The builder chooses. All results in this document are for the wedge.

**The solid model was not run with the even seat.** There are three reasons why the joint forces should hardly change:

- The loads of the tests and the weight of a person are the same. The seat itself becomes 0.21 kg lighter, which is 2 N out of 1000 N or more.
- The seat hangs at the same six points at the same height. Its loose tenons, the slots in the side rails and all glued joints of the frame are the same. The load goes into the side rails at the same places.
- The seat ties the two side rails together, and this tie gives way at its glued pair of loose tenons, not in the board (section 9). A thinner board changes almost nothing there.

A check with the beam model supports this (`src/global_seat_even.py`, board 29.5 mm instead of the mean 32.2 mm of the wedge). In all ten load cases no joint moment changes by more than 0.4 N·m. The largest moment of each case changes by at most 1.1 % (U2, J09).

The board itself works harder where it is thinner than the wedge. By bending theory its stress in S3 (3.4 N/mm² along the grain, 0.8 across) rises by up to about 40 % at the right end. That is still far below the strength of the wood. The thinnest wood beside the slots for the loose tenons is about 6 mm in both seat forms. Mass, centre of gravity and tipping are in `stability.md`, section 5.

### Workshop accuracy

- An angle error of 0.1 degrees in one joint locks up to 14 N·m into the frame if the glue-up is forced. The low stretchers and the side rails are the most sensitive (they are short and stiff). A dry fit must close without force. If a clamp is needed to close a shoulder, find the wrong part first.
- With angle errors of 0.05 degrees (standard deviation) the lean of the finished chair varies by 0.05 degrees. This is invisible.
- Rocking on a flat floor: gap of 0.5 mm or less in 95 % of chairs with a good jig, 0.9 mm with ordinary accuracy. See `stability.md`, section 7.
- **Seat gap.** The seat is flat-sawn and grows 1.27 mm per 1 % of wood moisture. Version 3 widens the front and rear gaps to **3.5 mm each** (7.0 mm total at 9 % moisture for European ash, or ~7 % for American white ash). The gaps stay open up to **14.5 % moisture** (~75 % summer RH), leaving at least 0.3 mm clear at the 14.0 % design maximum. If humidity rises above 14.5 % MC, each further 1 % presses the front and rear rails apart over the left-side seat/rail overlap with about 1,039 N and loads J08 with about 8.3 N·m (upper limit, no crushing or creep counted).

## 13. What this means for the build

No change to the visible design is proposed here.

1. **Test nine sample joints before building the chair**, three each of J09, J01 and J03. The limits for the samples and the reason for each number are in `joints.md`. The whole judgement of EN 12520 hangs on this strength.
2. The most loaded joints are **J07 with J03** (rear left leg; back test, and J03 when someone drops in), **J09** and **J13** (rear right leg; back test), **J02** (right end of the front rail; sideways test) and **J01 with J08** (front left leg; sideways test the other way). They need the best wood, tight shoulders and full glue cover on all faces of both tenons.
3. Tight shoulders on the pressed side are worth a lot. With the shoulders open the first frequency of the chair falls from 23 to 20 Hz, and the tenons alone carry the moment.
4. For a failure share of 5 % or less in S2, the mean strength of a type A joint would have to be about 116 N·m, with all joint forces and the other joints stronger by the same share. For sitting still in the middle 48 N·m is enough.
5. Three short tenons of 4 mm instead of two of 6 mm at J03 were calculated and **not taken**, because no test of a joint with three tenons exists. By calculation they would lower the use of the corner J07/J03 in S2 from 108 to 91 %. See `joints.md`, section 7.
6. Tell the user: sit in the middle, at most 60 mm off centre towards the lean side. Do not drop into the chair, do not tilt it on the rear legs, do not stand on it.

## 14. What is known and what is not

| Statement | Status |
|---|---|
| Geometry and joinery | verified against the CAD |
| Loads of EN 12520 and EN 1728 | verified in the sources given in `research/02_standards.md`; conversion of the back load to the rail is mine, 13 % on the careful side (section 5) |
| Elastic values of ash | from literature, not measured on the real wood |
| Joint moments for perfect joints | calculated, two programs agree |
| Real joint stiffness | unknown; range taken from published tests on single tenons, scaled |
| Real joint strength | **unknown**; joint model calibrated on published tests of other joints, not tested |
| Forces with the even seat board | solid model not run; the beam model shows changes of at most 0.4 N·m |
| Gain of twin tenons | model value reduced by 0.80 after one published comparison in beech |
| Impactor pad stiffness | assumed |
| Body spring and damper | from a secondary source (Wei and Griffin 1998), for small vibrations |
| Long-term creep, ageing of the glue, many seasons of moisture change | not calculated |

## 15. Files

| File | Purpose |
|---|---|
| `src/global_mesh.py`, `src/global_fe.py`, `src/global_run.py` | solid model, solver, load cases |
| `src/global_post.py` | stress at the mortises, tension across the grain, member table |
| `src/global_checks.py`, `src/global_ccx.py` | hand calculation, CalculiX comparison |
| `src/global_frame.py`, `src/global_calib.py` | fast beam model, fit of the joint springs |
| `src/global_dyn.py` | frequencies, racking and torsion |
| `src/global_triangle.py`, `src/triangle_test.py` | test of the triangle claim, solid and beam model |
| `src/joint_twin_combined.py`, `src/joint_report.py` | all forces together on the twin-tenon joints, strength table |
| `src/impact.py`, `src/sensitivity.py`, `src/sensitivity_need.py` | impact, random study (bending only and all forces), needed joint strength |
| `src/global_backload.py`, `src/global_seat_even.py` | effect of the lower back load; the even seat board |
| `src/global_figs.py`, `src/global_viewer.py`, `src/global_summary.py` | charts, data for the web manual (`fea/viewer/`, `fea/summary.json`) |
| `fea/global/*.json` | all numbers. `fea/global/v1/` keeps the results of version 1 |

Order: `global_run.py 10`, `global_run.py 30 S2 S5a`, `global_run.py 6 S2 S5a`, `global_run.py lean9.5`, `joint_twin_combined.py`, `joint_report.py`, `global_calib.py`, `global_checks.py`, `global_post.py 10`, `global_dyn.py 10`, `global_ccx.py S5a 30 springs`, `global_triangle.py 30`, `triangle_test.py`, `impact.py`, `sensitivity.py 2000`, `sensitivity_need.py`, `global_backload.py`, `global_backload.py joint`, `stability.py`, `global_seat_even.py`, `stability_figs.py`, `global_viewer.py 10`, `global_summary.py`, `joint_sample_chance.py`, `global_figs.py`.
