# 04 Joinery research: concealed joints for the 30 x 30 mm ash frame

> **Update, 28 December 2026.** This note overrides older text below. The research itself is unchanged.
> - **Joinery version 2 uses twin tenons.** Every frame joint now has two thin tenons side by side, 6 mm or 5 mm thick, instead of one 10 mm tenon as recommended in sections 1, 7 and 9. Reason: with the joint model calibrated on published tests, the single tenon reached only about 48 N·m, against a calculated demand of up to 56.5 N·m in joint J02. Two thin tenons double the glued cheek area in the same 30 mm section. The only published tests of twin tenons found (Hajdarevic et al. 2020, cited in section 3) gave 1.5 to 1.7 times the strength of a single tenon. The model promises more, so only 0.80 of its value is used. Nobody has tested this exact joint: the nine sample joints decide.
> - Sizes: normal joints 2 x 6 x 26 x 23 mm, open leg ends 2 x 6 x 20 x 23 mm with 7 mm of wood above, long pair at a shared corner 2 x 5 x 26 (or 20) x 23 mm, short pair 2 x 6 x 26 (or 20) x 9 mm. Source of truth: `src/chair_params.py`. Drawing: sheet C95-18.
> - The loose tenons 10 x 50 or 8 x 50 are no longer an equal alternative. The fallback without CNC is two 6 x 40 loose tenons side by side, for the normal joints and open leg ends only. It is weaker and not calculated in detail.
> - **Lean:** 10.0°, as in the 3D file.
> - **Seat:** flat-sawn boards with arched grain on top. The gap to the front and rear rail is 1.5 mm each at 9 % wood moisture. The advice in section 9 (e) to prefer quarter-sawn boards no longer applies.

Retrieval date for all web sources: 2026-12-28.

**How to read the labels**
- **[V]** verified: I opened the linked source and read the figure there.
- **[I]** inferred: my own calculation or scaling from verified inputs. It is not a test result.
- **[U]** unverified: general knowledge, a search snippet, or a second-hand quotation.

No source was found that describes the joints inside the real FRAMA 9.5° Chair. Everything below is a proposal for this copy, not a description of the original.

---

## 1. Result in short

1. **Use blind mortise and tenon joints throughout, 10 mm thick, round-ended, 23 mm long in a 24 mm deep mortise.** The equivalent for a shop without CNC is a loose tenon (Festool Domino 10x50 or 8x50, 25 mm deep each side).
2. **The left-right rails are the critical joints.** The 10° lean turns every vertical load into a sideways load. Expected mean strength of one such joint in 30 x 30 ash is about **50 N·m by formula, 50-80 N·m by scaled tests** [I]. The static sideways test in the standards file asks for roughly 32-49 N·m per joint if the load is shared evenly [I]. **That margin is thin. The engineering step must check it with a frame model.**
3. **Three-way corner:** give the front rail the full-depth tenon, moved towards the front face. The side rail gets a 15 mm tenon that stops just before it. A CNC shop can instead interlock the two tenons with fingers inside the leg.
4. **Open leg ends (three of them):** move the tenon down so that 8 mm of solid wood stays above the mortise.
5. **Seat:** hang it between the side rails. Glue it only in the middle 70 mm; let the outer tenons slide front to back. European ash moves **2.9 mm (quarter-sawn) to 5.3 mm (flat-sawn)** over 340 mm between 35 and 60 % humidity [I]. Gluing the full width risks a split seat.
6. **All left-right tenons, including those of the seat, must point in the same direction** (square to the leaning side frames). Otherwise the chair cannot be closed.
7. **Break three sample joints before cutting the chair.** No published test uses 30 x 30 mm ash.

---

## 2. Geometry that decides the joints

Taken from FRAMA’s 3D file [I, own extraction]. Left and right are as seen from the front.

| Place | What meets there | Open leg end? | Mortises collide? |
|---|---|---|---|
| Front-left leg, top | Front rail + left side rail, same level, flush with leg end | **Yes** | **Yes** |
| Rear-left post, seat level | Rear rail + left side rail, same level | No, post continues | **Yes** |
| Front-right leg, top | Right side rail flush with leg end; front rail enters about 65 mm lower | **Yes** (side rail) | No, about 35 mm apart |
| Rear-right post, seat level | Side rail and rear rail at different levels | No | No, about 35 mm apart |
| Rear-left post, top | Top back rail flush with post end | **Yes** | No |
| Rear-right post, near top | Top back rail about 65 mm below post end | No | No |
| Low side stretchers | One rail per leg, 265 to 295 mm up the leg (centre 280 mm, measured along the leg) | No | No |

Three consequences:

- **Every frame joint is square.** Left-right rails are perpendicular to the legs, and front-back rails are too. Only the seat ends need an angled cut.
- **The seat hangs only on the two side rails.** The front and rear rails lie outside its 340 mm depth.
- **The seat is exactly as deep (340 mm) as the side rails are long.** In the model it touches the front and rear rails with no gap.

The product photos `frama_2.jpg` and `frama_4.png` show plain butt lines at the corners. I saw no mitre, finger joint, plug or screw in them [I].

---

## 3. Published strength data

### 3.1 Test results

"Compression" closes the corner, "tension" opens it. Values are mean ultimate moments.

| Joint | Wood | Rail section, tenon (W x L x T, mm) | Moment, N·m | Source |
|---|---|---|---|---|
| Loose tenon, PVAc, shoulders not glued | Beech | W30, L25 in rail, T8; shoulder 18.5 / 10 / 5 / 1.5 mm | 145 / 112 / 83 / 72 | [Derikvand, Ebrahimi, Eckelman 2014](https://wfs.swst.org/index.php/wfs/article/view/668) [V] |
| Same | Beech | W30, shoulder 18.5; L15 / 20 / 25 | 75 / 101 / 146 | same [V] |
| Integral tenon, L-joint, shoulders not glued | Beech, members 60 x 21 | W30 x L30, T7, PVAc | 123 compression, 140 tension | [Kasal et al. 2015](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2016/06/BioRes_10_4_7009_Kasal_EHEY_Bending_Moment_Capacity_L_shaped_Mortise_7410.pdf) [V] |
| Same, PU glue | Beech | W30 x L30 | 157 compression, 104 tension | same [V] |
| **Stretcher T-joint**, shoulders not glued, PVAc | Beech | **Rail 30 wide x 21 thick**, tenon 30 x 30 x 7 (full rail width, no edge shoulders; Table 1 of the paper) | **65** | [Kasal et al. 2016, chairs](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2016/10/BioRes_11_4_9359_Kasal_KEHE_Static_Loading_Capac_Chairs_Chair_Joint_Strength_10176.pdf) [V] |
| Integral tenon, shoulders tight (glue only on tenon and mortise walls) | Loblolly pine 38 x 38 | W30 x T12; L 25 / 38 / 50 | about 110 / 145 / 214 (Table 3; the paper's own Table 2 averages 110 / 154 / 200) | [Likos et al. 2012](https://wfs.swst.org/index.php/wfs/article/view/1484) [V] |
| Factory-made corner, 10 mm wood above mortise, interference fit | European beech 50 x 30 | W30 x T10; L20 / L30 | 201-232 / 245-314, tested **closing only**, 3 samples per glue | [Hajdarevic et al. 2020](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2020/09/BioRes_15_4_8249_Hajdarevic_OMM_Strength_Stiffness_Analys_Standard_Double_Mortise_Tenon_Joints_17584.pdf) [V] |
| **Domino 8x40**, 15 mm in post, 25 mm in rail | Beech 42 x 22 | 22 x 40 x 8 | 108 compression, 85 tension; with unglued shoulders 88 / 91 | [Bas, Denes, Csiha 2024](https://www.mdpi.com/1999-4907/15/2/343) [V] |
| Festool detachable connector | Same | - | 53 compression, 45 tension | same [V] |
| Tenon, T-joint | Red oak, white oak, rail 22 x 63.5 | 38 x 32 x 9.5 | 353, 358 | [Eckelman, Uysal, Haviarova 2016](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2016/08/BioRes_11_3_7162_Eckelman_UH_Statistical_Tolerance-Limits_Rectangular_Mortise_Tenan_Joints_9771.pdf) [V] |
| Tenon against dowels, same members | Beech 60 x 20 | 40 x 30 x 10 tenon; 10 mm dowels, 25 mm deep | 204 tenon, 154 dowels | [Uysal 2024](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2024/07/BioRes_19_3_6120_Uysal_Reliability_Measurement_Furnitur_Frame_Joint_Types_23680.pdf) [V] |
| **Dowels 8 x 50 in European ash** (heat-treated) | Ash 70 x 30 | D4 PVAc | 58-71 compression, 113-137 tension | [Bedelean, Cociș 2021](https://webbut.unitbv.ro/index.php/Series_II/article/download/666/602) [V] |

Most tests use rails 42-70 mm deep. Do not copy those numbers to a 30 mm rail.

### 3.2 What the tests agree on

- **Tenon length matters most** in small sections. Derikvand 2014 found strength proportional to embedment [V].
- **Shoulder width matters.** Cutting the shoulder from 18.5 to 1.5 mm halved the strength (same paper) [V].
- **Shoulder contact matters.** Likos 2012: joints with the shoulder seated were 58 % stronger than joints left with a **12.7 mm gap** between shoulder and post [V]. The paper calls these "tight" and "loose", but it did not test shoulders that are only slightly open. Bas 2024: gluing the shoulder added about 20 %, but only when the corner closes [V].
- **One-third rule.** Domino joints with a tenon of one third of the member thickness were much stiffer than those with one half: about 1300-1400 against 420-500 N·m/rad ([Záborský et al. 2018](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2018/02/BioRes_13_2_2424_Zaborsky_BKG_Selected-Factors_Domino-Joint_Stiffness_13369.pdf)) [V]. For 30 mm this gives 10 mm. **This holds for beech with PVAc only.** With PU glue the same paper found 521-792 (one third) against 399-894 (one half), so no clear advantage. Scatter was large (coefficient of variation about 50 % for the one-third PVAc joints).
- **Tenon wood.** Beech gave the best loose tenons (Derikvand 2014) [V].
- **Design levels.** Kasal 2015 suggests 70 % of the predicted strength as a working level [V], although its weakest group reached only 66 %. For repeated loads, [Ratnasingam et al. 2010](https://scialert.net/fulltext/?doi=jas.2010.2869.2874) recommend 20 % of static strength, meant to survive 200,000 load cycles [V, original read]. They tested oil palm and Malaysian timbers, not ash, and quote 15-30 % from earlier studies. EN 12520 asks for 25,000 cycles at most, so 20 % is on the safe side here. Kasal 2016 quotes a finding that whole chairs held 56 % of static load in cyclic tests [V as a quotation].

### 3.3 Joint stiffness for the frame model

| Joint | Stiffness, N·m/rad | Source |
|---|---|---|
| L-joint, beech, 60 mm rails | 927-1526 | [Kasal et al. 2016, numerical](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2016/07/BioRes_11_3_6836_Kasal_SKE_Numerical_Analysis_Various_Sizes_Mortise_Tenon_Joints_9903.pdf) [V] |
| T-joint, beech, 60 mm rails | 1868-3086 | same [V] |
| 38 x 38 pine, tight shoulders | about 1090 (from 9.2e-4 rad per N·m) | Likos 2012 [V] |
| Domino 8 mm, beech 45 mm rails, PVAc | 1301-1397 | Záborský 2018 [V] |
| Same, PU glue | 521-792 | same [V] |

Suggested range for 30 x 30 ash: **500-1200 N·m/rad**. This is my judgement, not a measurement [I].

---

## 4. Formulas

### 4.1 Loose tenon in bending (Derikvand et al. 2014) [V]

`M = 0.10 · (W^0.71 · L) · (W^0.71 + Sh^0.92) · (St^0.63 + Sr)`, in N·cm

- W tenon width, L embedment in the rail, Sh shoulder width on the compression side; all mm.
- St, Sr shear strength of tenon and rail wood, N/mm².
- Tested range: W 20-40, L 15-35, Sh 1.5-18.5 mm; 8 mm thick tenons, shoulders not glued.
- **Limit:** L is the depth in the **rail**. In the tests the tenon always sat 38 mm deep in the post. Our legs allow only 23-25 mm, so the formula does not prove the leg side. Bas 2024 reached 88 N·m or more with only 15 mm in the post, which suggests the leg side is not the weaker one [I].
- Second check: for the 30 mm wide stretcher joint in Kasal 2016 the formula gives about 55 N·m against 65 measured [I; zero edge shoulder, so just outside the tested range].
- Check: my calculation gives 14 098 N·cm; the paper's table gives 14 100.

This is the best fit to our case. It is probably conservative: for the Bas 2024 Domino joint it gives 45 N·m (using the 15 mm side) to 76 N·m (using the 25 mm side), against 88-91 measured with unglued shoulders [I].

### 4.2 Integral tenon, L-joint (Kasal et al. 2015, eq. 5) [V]

`M = 0.00227 · W · L · (0.229·W + d) · S^0.42 · k1 · k2`, in N·m

- W, L tenon width and length, d shoulder width, mm; S shear strength, N/mm².
- k1 = 1.0 opening, 1.066 closing. k2 = 1.0 PU, 0.85 PVAc.
- Tested with 7 mm thick tenons at least 30 x 30 mm. Our joint is outside that range.

### 4.3 Older rectangular tenon formula (Erdil et al. 2005, quoted in Kasal 2016) [V as a quotation]

`M = a · (0.25·W + 0.50·D) · L^0.8 · S`, in lb·in with inches and psi. D is rail width; a = 1.00 for PVAc with 65 % solids.

**Do not use it here.** It gives 394 N·m for the 2016 red oak joint (353 measured), but about 285 for a 30 x 30 mm tenon in 21 mm beech (123-140 measured with PVAc), and about 160-175 for our joint [I].

### 4.4 Dowel withdrawal (Eckelman 1969, quoted in [Chen et al. 2019](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2019/10/BioRes_14_4_9214_Chen_XTQZ_Withdrawal_Force_Capacity_Wood_Dowels_Furniture_Appl_16052.pdf)) [V as a quotation]

- Side grain: `F = 0.834 · D · L^0.89 · (0.95·S1 + S2) · a · b · c`, in N
- End grain: `F = 0.834 · D · L^0.89 · (S1 + S2) · a · b · c`
- D, L in mm; S1 member and S2 dowel shear strength, N/mm².
- a = 0.9 for PVAc below 60 % solids; c = 0.9 for spiral or multi-groove dowels; b = 1 - 17.1·d for PVAc, where d is the hole clearance as printed in the paper.

### 4.5 Round tenon shoulder factor (Eckelman et al. 2006, quoted in Kasal 2016) [V as a quotation]

`Fs = 0.934 · (2w / D^1.66) · Fns`, inches. w is the distance from the tenon axis to the lower rail edge, D the tenon diameter. Not needed for the proposed scheme.

### 4.6 Results for this chair [I]

Inputs: ash shear 13.2 and beech 14.19 N/mm²; ash value from the [Wood Handbook 1999, ch. 4](https://webarchive.library.unt.edu/eot2008/20081204200315mp_/http://www.fpl.fs.fed.us/documnts/fplgtr/fplgtr113/ch04.pdf) (US white ash) [V].

| Joint in 30 x 30 ash | Formula 4.1 | Formula 4.2 |
|---|---|---|
| Centred 22 x 23 mm tenon, 4 mm shoulders | 48 N·m | 26-33 |
| Offset 20 x 23 mm, 8 mm shoulder on the compression side | 54 | 33-41 |
| Same, load reversed (2 mm shoulder) | 37 | 17-22 |
| Left side rail to rear-left post, 22 x 15 mm centred | 31 | 17-21 |
| Left side rail to front-left leg, 20 x 15 mm, cover 8: 8 mm shoulder in compression (chair pushed backwards) | 35 | 22-27 |
| **Same, 2 mm lower shoulder in compression (chair pushed forwards)** | **24** | 11-14 |
| Domino 8x40, 20 mm deep | 42 | 23-28 |
| Domino 8x50, 25 mm deep | 52 | 28-36 |
| Two 8 mm dowels, 22 mm deep, 14 mm apart | 32-50 (from 4.4, 2.26 kN per dowel) | - |

Scaling real tests down to 30 mm gives higher values:
- Domino 42 mm: 43-77 N·m.
- Factory beech corner 50 mm: 72-84 N·m.
- 30 x 21 mm stretcher joint: 65 N·m as tested, but with a 30 mm long tenon. Scaled to our 23 mm: about 50 N·m.

**Working value for the first calculation: 50 N·m mean ultimate for a full-depth joint, 30 N·m for the 15 mm side rail tenon at the rear-left post, and 24 N·m for the 15 mm tenon at the front-left leg when the lower shoulder is in compression.** Replace all of them with your own test results.

---

## 5. What the joints must carry

Rough estimates only, with rail height 0.41 m. The method (sum of joint moments = load x height) follows the chair equation tested in Kasal 2016, where measured and calculated chair strength agreed within 0.78-1.33. Loads are from `research/02_standards.md`.

| Case | Total racking moment | Per joint if shared evenly |
|---|---|---|
| 1300 N on the seat, lean effect only | 93 N·m | 15 (6 joints) to 23 (4 joints) |
| **1000 N on the seat + 300 N sideways towards the lean** | **194 N·m** | **32 (6 joints) to 49 (4 joints)** |
| Same, pushed against the lean | about 52 N·m, reversed | 9-13 |
| 450 N on the back, front to back | 184 N·m | 23 (8 joints) |
| 400 N forwards at seat level (leg forward test) | 164 N·m | 21 (8 joints) |

**Findings [I]**
- The sideways test uses 65-100 % of the 50 N·m working value. Real load sharing will be uneven, so single joints may see more.
- **The front-left side rail joint is the tightest case front to back.** Pushed forwards, its 2 mm lower shoulder is in compression: about 24 N·m by formula against about 21 N·m average demand. The 450 N back load works on the 8 mm shoulder instead (35 against 23).
- The 20 % rule for repeated loads gives only 10 N·m per joint. The lean effect alone exceeds this at full test load.
- The seat helps: it ties both side rails together. A 10 x 20 mm tenon can pass about 6.5 N·m of twist through its own section, so the four side rail tenons add up to about 26 N·m. **Round single dowels would lose this help.**
- Pull-out is not the problem. Scaled from Bas 2024 (6838 N for 15 mm depth), a 20 x 15 mm tenon should hold about 6 kN.

---

## 6. Fit, walls and glue gap

| Item | Recommendation | Basis |
|---|---|---|
| Tenon thickness | 10 mm; 8 mm for the front and rear rail at shared corners | One-third rule, section 3.2 |
| Side walls | 10 mm; at least 6 mm at shared corners | [I] |
| Blind wall at the mortise bottom | 6 mm; 5 mm with a Domino at 25 mm | [I]. No published minimum found |
| Wood above a mortise at an open leg end | **8 mm**; 6 mm is the lower limit | [I], section 7.4. Hajdarevic 2020 used about 10 mm |
| Tenon thickness fit | Total clearance **0.05-0.15 mm** | Kasal 2015 used 0.076 ± 0.025 mm [V] |
| Mortise deeper than tenon | **1 mm**. A 50 mm Domino in 25 + 25 mm slots has **no** spare depth: shorten the tenon by 1-2 mm | Eckelman warns that a dowel touching the hole bottom can split a shrinking leg ([FNR-163](https://www.extension.purdue.edu/extmedia/FNR/FNR-163.pdf)) [V] |
| Glue line | 0.05-0.15 mm | Wood Handbook ch. 9: 0.076-0.152 mm for structural adhesives, weaker above ([ch. 9](https://webarchive.library.unt.edu/eot2008/20081204200315mp_/http://www.fpl.fs.fed.us/documnts/fplgtr/fplgtr113/ch09.pdf)) [V]. The other Kasal 2016 paper ([numerical analysis](https://bioresources.cnr.ncsu.edu/wp-content/uploads/2016/07/BioRes_11_3_6836_Kasal_SKE_Numerical_Analysis_Various_Sizes_Mortise_Tenon_Joints_9903.pdf)) quotes Derikvand and Eckelman 2015: best result at 0.05 mm, for 45 mm wide grooved beech tenons [V as a quotation] |
| Shoulders | Square, closed all round, glued | Likos 2012, Bas 2024 |
| Glue application | Mortise and tenon | Aman et al., quoted in Bas 2024 [V as a quotation] |

A dry tenon should slide in by hand pressure for about two thirds of its length. Eckelman 2016 describes the same fit [V]. If it falls out, the joint is too loose for PVAc glue.

Glue types: PU was about 16 % stronger than PVAc on average in Kasal 2015 [V]. **Not in every case:** for the smallest beech tenon (30 x 30 mm) loaded in opening, PU gave 104 N·m and PVAc 140 [V]. One-third-thick Domino joints were also less stiff with PU than with PVAc (section 3.3). The adhesive choice belongs to the materials file.

---

## 7. Comparison of joint types

| Joint | Fits 30 x 30? | Strength here | Invisible? | Verdict |
|---|---|---|---|---|
| **Integral blind tenon, 10 mm, round ends** | Yes | 50-80 N·m [I] | Yes | **First choice** |
| **Loose tenon / Domino 10x50, 8x50, 8x40** | Yes, up to 25 mm deep per side | 42-77 N·m [I] | Yes | **Equal alternative**; limited at open leg ends |
| Mitred tenons inside a shared corner | Yes, but shortens both | Loses depth, see 7.3 | Yes | Second choice at two corners |
| Interlocking finger tenons **inside** the leg | Yes, with CNC or careful handwork | Not tested | Yes | Upgrade for the two shared corners |
| Two 8 mm dowels | Just: 4 mm to the edge | 32-50 N·m [I] | Yes | Fallback only |
| Two 10 mm dowels | Too tight for two in 30 mm | - | Yes | Rejected |
| Single dowel | Yes | Turns under load | Yes | Rejected |
| Glued-in threaded rod, hanger bolt | Poor: edge distance | Not shown for this size | Yes | Rejected as main joint, see 7.1 |
| Visible finger or bridle joint | Yes | High | **No** | Rejected: changes the design |
| Lamello biscuit | No. 0, 10, 20 are 47-56 mm long | Low | Slot would break out | Rejected |
| Lamello Invis Mx2 | Yes: connector in the rail end, 14 mm stud in the leg | One round fitting per joint; pull-out up to 3280 N in beech, no bending strength published | Yes | Rejected |
| Hidden screws under the seat | Yes, in slotted holes | Holds the seat down only | From below only | Optional extra |

Sources for the geometry limits:
- Biscuit sizes: No. 0 is 47 x 15 x 4 mm ([Axminster](https://www.axminstertools.com/lamello-biscuits-ax21609)) [V]; No. 20 is 56 x 23 x 4 mm ([Lamello](https://lamello.com/products/lamello-system/wooden-biscuit)) [V].
- Invis Mx2: the connector needs a 12 mm hole, 37 mm deep, in wood at least 18 mm thick. That hole runs **along** the rail, so it fits. The 14 mm stud needs at least 15 mm of wood, so it fits in the leg. The 30 mm stud needs a 32 mm deep hole and does not fit ([Lamello brochure, pages 37 and 46](https://lamello.com/fileadmin/Downloads/Broschueren/Bohr-System/PDF/Bohr-System_Broschuere_EN.pdf)) [V]. The reason to reject it is the single round fitting: nothing but friction resists twist, and Lamello gives no bending strength.
- Dowels: DIN 68150-1:2016-09 is the current dowel standard and now includes ash ([DIN](https://din.de/en/getting-involved/standards-committees/nhm/wdc-beuth:din21:255360046), [DIN Media](https://dinmedia.de/en/standard/din-68150-1/255360046)) [V]. The dimensions and tolerances are behind a paywall. I did not read them.

### 7.1 Why not glued-in rods

The design document [EOTA TR 070](https://www.eota.eu/sites/default/files/uploads/Technical%20reports/TR%20070_design%20glued%20in%20rods_Oct2019.pdf) asks for these distances [V]:

| Case | Required | Available in 30 mm |
|---|---|---|
| Rod under pull, distance to edge | 2.5 d = 20 mm for M8 | 15 mm |
| Rod loaded sideways across the grain, distance to a loaded end | the larger of 7 d and 80 mm | 15 mm at the open leg ends |

By the edge rule alone, only an M6 rod fits. But TR 070 (equation 4.4) also asks for a bond length of at least 10 d, which is 60 mm for M6. A 30 mm leg has at most about 25 mm. **So no rod across the leg meets TR 070.** TR 070 covers timber structures, so it is a guide here and not a rule for furniture. A single round rod also gives no resistance to twist.

### 7.2 Domino details

From the [Festool Domino book](https://www.sitebox.ltd.uk/docs/FESTOOL_DF500Q_PLUS100Y/Festool%20DOMINO%20System%20User%20Manual.pdf) [V]:
- DF 500 depths: 12, 15, 20, 25, 28 mm. Uneven depths are allowed.
- DF 500 slot widths: 13, 19 or 23 mm plus the cutter diameter. The last two leave 6 and 10 mm of clearance.
- Beech sizes include 8 x 40 (494940), 8 x 50 (494941) and 10 x 50 (494942). Rod stock 750 mm long also exists.
- Festool describes the tool as suitable for very small spindles and narrow frame rails.

- Real tenon sizes on Festool's own pages: [8 x 40 x 21.9 mm](https://www.festool.co.uk/accessory/joining/accessories-for-joining/dominos/494940---d-8x40130-bu), [8 x 50 x 21.9 mm](https://www.festool.co.uk/accessory/joining/accessories-for-joining/dominos/494941---d-8x50100-bu), [10 x 50 x 23.9 mm](https://www.festool.co.uk/accessory/joining/accessories-for-joining/dominos/494942---d-10x5085-bu).

**Depth 25 mm in the leg is the maximum** (5 mm blind wall). Depth 28 leaves only 2 mm.

**Limit at open leg ends:** the book gives 21 mm for the narrowest 8 mm slot, but the tenon itself is 21.9 mm wide. Plan with 22 mm (24 mm for the 10 mm tenon) and measure a test slot. With 8 mm of cover above, the slot would end exactly at the lower rail edge. With a Domino, reduce the cover to 6 mm and accept a lower shoulder of about 2 mm.

### 7.3 Shared corners

| Solution | Front rail depth | Side rail depth | Note |
|---|---|---|---|
| Both 10 mm tenons centred, one shortened | 23 mm | 9-10 mm | Side joint weak |
| Both centred and mitred | 10-20 mm, 15 on average | same | Both weak |
| Both moved outwards and mitred | about 20 mm on average | same | Better, both reduced |
| **Front tenon 8 mm thick, moved to the front; side tenon stops at it** | **23 mm** | **15 mm** | **Recommended** |
| Full depth, fingers interlocked inside | 23 mm | 23 mm, part height | Best on paper, no test data |

[Fine Woodworking](https://www.finewoodworking.com/2012/04/03/where-tenons-meet-box-joint-fingers-add-strength) says mitring is possible, but that full-length tenons with interlocking fingers are stronger in very narrow legs. It gives no test data [V].

### 7.4 Short grain at the open leg end

The risk: under load the tenon pushes a small block of wood out of the leg end. In Kasal 2015 the wood at the top of the mortise failed in many corner joints, mostly those with 40-50 mm tenons; joints with 30 mm tenons mostly failed in the glue line [V]. Hajdarevic 2020, with 10 mm of cover, reports a mix of glue line, tenon and member failures and no typical pattern [V]. So this area is a known weak point, but not always the first to fail.

Two shear planes, 23-24 mm deep [I]:

| Cover above the mortise | Breaking force | At 20 % |
|---|---|---|
| 4 mm (centred 22 mm tenon) | 2.5 kN | 0.5 kN |
| 6 mm | 3.8 kN | 0.75 kN |
| **8 mm** | **5.1 kN** | **1.0 kN** |

The lean helps here. Under seat load, the joints at the left ends of the rails open at the bottom. The tenon tip then presses down, away from the short grain. The 8 mm upper shoulder also gives the longer lever arm [I]. A push against the lean reverses this, but with a smaller load (section 5).

---

## 8. How factories make such chairs

- **Machines.** A [UNIDO paper on chair production](https://downloads.unido.org/ot/46/90/4690079/00001-10000_08018.pdf) (1970s) describes tenons with rounded edges for chair joints, cut on a tenoning machine with rounding attachment, for a tight fit and good strength. It also describes multi-spindle boring for dowels [V].
- **Today.** SCM sells the [connexus tn](https://www.scmgroup.com/en/scmwood/products/tenoners-and-mortisers.c56879/tenoners-mortisers.56881/connexus-tn.226409), a CNC tenoner for straight or round-end tenons at any inclination, for chairs and tables [V]. SCM's old Balestrini Pico links now redirect to this page or to a regional home page.
- **Denmark.** Carl Hansen & Søn states that the [CH24 chair](https://www.carlhansen.com/en/en/designers/hans-j-wegner/behind-an-icon-ch24) uses mortise and tenon joints, glued and assembled by hand [V].
- **Lithuania.** The component maker [UMP](https://www.interiordaily.com/article/9813470/ump-positions-itself-as-a-long-term-manufacturing-partner-building-durable-products-and-durable-relationships/) produces legs, stretchers and CNC parts to customer drawings [V]. The article names no joint type and has no link to FRAMA.

**Not found:** the maker of the 9.5° Chair, its joints, or any Baltic source on three-way corners in 30 mm frames. A round-end tenon is the most likely factory joint, but that is an inference.

---

## 9. Recommended scheme

All sizes in mm. "Cover" is the solid wood between the leg end and the mortise. Tenon ends are rounded with a 5 mm radius (4 mm for 8 mm tenons). Mortise depth is always 1 mm more than tenon length.

| Joint | Tenon T x W x L | Position | Domino version |
|---|---|---|---|
| **(a)** Front rail to front-right leg | 10 x 22 x 23 | Centred | 10x50, 25 + 25 |
| **(a)** Rear rail to rear-right post | 10 x 22 x 23 | Centred | 10x50, 25 + 25 |
| **(b)** Front rail to front-left leg | 8 x 20 x 23 | 6 from the front face, cover 8, lower shoulder 2 | 8x50, 25 + 25, cover 6 |
| **(b)** Left side rail to front-left leg | 10 x 20 x 15 | Centred in thickness, cover 8 | 8x40, 15 in leg + 25 in rail, cover 6 |
| **(b)** Rear rail to rear-left post | 8 x 22 x 23 | 6 from the rear face | 8x50, 25 + 25 |
| **(b)** Left side rail to rear-left post | 10 x 22 x 15 | Centred | 8x40, 15 in post + 25 in rail |
| Right side rail to front-right leg | 10 x 20 x 23 | Cover 8, lower shoulder 2 | 8x50, 25 + 25, cover 6 |
| Right side rail to rear-right post | 10 x 22 x 23 | Centred | 10x50, 25 + 25 |
| **(c)** Four stretcher joints | 10 x 22 x 23 | Centred | 10x50 or 8x50, 25 + 25 |
| **(d)** Top rail to rear-left post (open end) | 10 x 20 x 23 | Cover 8, lower shoulder 2 | 8x50, 25 + 25, cover 6 |
| **(d)** Top rail to rear-right post | 10 x 22 x 23 | Centred | 10x50, 25 + 25 |

### (a) Left-right rails

These joints carry the sway. Do not shorten them. Cut the shoulders square and flat, because the shoulder carries the compression half of the moment.

### (b) Shared corners

The front rail mortise lies 6-14 mm from the front face (16-24 mm from the rear face). The side rail mortise is 16 mm deep from the rear face, so the two just meet. Glue the side frame first and clean squeezed-out glue from the front mortise before it sets.

The 8x40 Domino at 15 + 25 mm is exactly the layout tested by Bas 2024, but in 42 mm wide beech.

**Weak spot to check:** the 15 mm side rail tenons at the two left corners. By formula [I]:

- Rear-left post: about 31 N·m against about 23 N·m average demand from the 450 N back load.
- Front-left leg: about 35 N·m pushed backwards, but only **about 24 N·m pushed forwards**, against about 21 N·m average demand from the 400 N leg forward test.

If the frame model shows more demand, use interlocked fingers.

### (c) Low side stretchers

No collision and no open end. They share the front-back load with the side rails, so keep the full depth.

### (d) Top back rail

The open corner is at the rear-left post. Cut the mortise while the post is still 20-30 mm too long. Then cut the post to length in the shop. This protects the short grain during machining. Do not leave the extra length for home, because trimming it flush beside a finished rail can mark the visible faces.

### (e) Seat

**Movement.** Values per 1 % change in wood moisture:

| Wood | Radial | Tangential | Source |
|---|---|---|---|
| **European ash** | **0.21 %** | **0.38 %** | [LWF Bavaria, table 3, after DIN 68364](https://lwg.bayern.de/mam/cms04/forsttechnik-holz/dateien/w34_das_holz_der_esche-eigenschaften_und_verwendung.pdf) [V] |
| US white ash | 0.169 % | 0.274 % | [Wood Handbook ch. 12](https://webarchive.library.unt.edu/eot2008/20081204200315mp_/http://www.fpl.fs.fed.us/documnts/fplgtr/fplgtr113/ch12.pdf) [V] |

Wood moisture at about 21 °C: 6.2 % at 30 % humidity, 6.9 at 35, 8.5 at 45, 11.0 at 60, 12.0 at 65 ([Wood Handbook ch. 3](https://webarchive.library.unt.edu/eot2008/20081204200315mp_/http://www.fpl.fs.fed.us/documnts/fplgtr/fplgtr113/ch03.pdf)) [V].

Change over 340 mm, European ash [I]:

| Room humidity | Quarter-sawn | Flat-sawn |
|---|---|---|
| 35 to 60 % | 2.9 mm | 5.3 mm |
| 30 to 60 % | 3.4 mm | 6.2 mm |
| Built at 8.5 %, dried to 6.9 % | -1.1 mm | -2.1 mm |
| Built at 8.5 %, damp at 12 % | +2.5 mm | +4.5 mm |

The humidity range is my assumption for a heated flat. The finish slows the change but does not stop it [U].

**Why not glue the whole width.** The side rails do not change in length, because their grain runs front to back. A fully held flat-sawn seat that dries from 8.5 to 6.9 % would see about 6.4 N/mm² across the grain. White ash breaks at about 6.5 N/mm². Drying to 6.2 % gives 9.2 N/mm² [I, elastic upper limit; the rails give a little and wood relaxes]. Eckelman's furniture guide says panels should be fixed near the centre and float at the edges, and that solid seats do split from glue stress ([FNR-163](https://www.extension.purdue.edu/extmedia/FNR/FNR-163.pdf)) [V].

**Recommended seat connection, each side:**

1. Three loose tenons, 8 mm thick, 25 mm deep in the seat and 15 mm deep in the side rail.
2. **Centre tenon:** tight fit, glued on both sides. Glue the end face only over the middle 70 mm.
3. **Outer tenons,** about 120 mm in front of and behind the centre: glued in the seat, **dry in the rail**, in a slot 6 mm wider than the tenon. From 8.5 % wood moisture, the movement there is at most about 1.6 mm outwards and 1.1 mm inwards (flat-sawn).
4. **Gap to the front and rear rail:** 1.5 mm each with quarter-sawn wood, 2.5 mm with flat-sawn wood. The model has no gap, so this is the one small visible departure. Quarter-sawn or rift-sawn boards keep it smallest.
5. Machine the seat at 8-9 % wood moisture.
6. Optional: one screw per side from below in a front-back slot, near the outer tenons, to hold the seat down.

**Direction.** Cut the seat slots square to the angled end face, not parallel to the seat top. They then point the same way as the rail tenons. Over 25 mm the slot drifts 4.4 mm in height, which leaves about 6-7 mm of wood on the thin side [I].

**CNC alternative:** a stopped tongue about 10 mm thick and 12 mm long in a stopped groove, 3 mm longer than the tongue at each end, glued only in the middle 70 mm. It supports the seat over its full depth. The groove takes about 14 % of the side rail section.

**Trade-off.** A floating seat stiffens the frame less than a fully glued one. In the frame model, count only the glued centre tenon as rigid.

---

## 10. Machining and assembly notes

These are my recommendations [I].

1. Machine all mortises from the same reference faces (outer and front).
2. Cut the test joints from the same boards.
3. Glue the two side frames first. They are flat and square.
4. Let them cure, then clean the open mortises.
5. Do a full dry run of the second stage: front rail, rear rail, top rail and seat between the side frames.
6. Glue the second stage in one go. Clamp **along the left-right rails**, not horizontally. The leg faces are then square to the clamps.
7. Check that the diagonals match the drawing before the glue sets. The leaning frame gives no visual cue.

**Test joints.** Make at least three copies of the front rail corner. Clamp the leg, load the rail 300 mm from the joint, and note the load at failure. 50 N·m equals about 167 N (17 kg) at 300 mm. A mean below 50 N·m means the scheme needs a rethink.

---

## 11. If the margin is too small

None of these changes the look. All need checking by the engineering step [I]:

- Interlocked finger tenons at the two shared corners.
- PU or epoxy glue instead of PVAc. Test it first: PU was weaker than PVAc for a 30 x 30 mm tenon in opening, and less stiff (sections 3.3 and 6).
- A second glued seat tenon close to the centre one, to pass more twist into the side rails.
- A thin steel plate under the seat, screwed to both side rails in slotted holes, to stiffen the seat plane. Visible only from below.

---

## 12. Gaps

- No test data for 30 x 30 mm ash, or for any three-way corner with offset, mitred or finger tenons.
- No published minimum for the blind wall or for the cover at an open leg end in furniture.
- Nothing found on how FRAMA or its maker joins this chair.
- DIN 68150 dowel dimensions and tolerances were not readable.
- Shear and cross-grain strength are for US white ash. The European source gives neither.
- The formulas do not cover a 23-25 mm deep mortise in the leg directly (section 4.1).
- Several papers were blocked (Forest Products Journal, core.ac.uk, Springer). Formulas from Eckelman 1969, Eckelman 2006 and Erdil 2005 are quoted from later open papers, not from the originals.
- The load sharing in section 5 is a hand estimate. It does not replace a frame calculation.
