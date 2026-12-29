# 03 Material data: European ash, white ash, friction, adhesives

Retrieval date for every URL: 2026-12-28. Machine-readable twin: `research/material_ash.json` (96 entries).

**Fact check 2026-12-28.** Every source S1 to S29 was opened a second time and the main numbers compared. Corrected: EN 338 values (the 2009 edition had been used, now 2016), the moisture content of the shear moduli, the static or sliding label of two concrete friction values, the origin of the Janka value, and the part of the chair the seat is fixed to. Each change is marked "corrected" where it stands.

## 1. How to read this file

- **verified**: the number was read in a document I opened, at the URL given. Many standards values come from opened secondary documents, not from the standard itself. This is stated each time.
- **inferred**: computed or chosen by me from verified numbers. The basis is stated.
- **unverified**: no reliable source opened.
- Reference condition is 12% moisture content (20 C, 65% RH). The German handbook values are for 12-15%.
- In the JSON, `low` and `high` are the spread over the sources, or a stated allowance. They are not confidence limits. Coefficients of variation and 5th percentiles have their own keys (`MOR_cov`, `MOR_p05` and so on).
- **Poisson convention: nu_ij, first index = load direction, second index = lateral strain direction** (USDA Wood Handbook). Symmetry is nu_ij/E_i = nu_ji/E_j. Clauss et al. use the reverse index order, so their nu_TL is nu_LT here. All values below are already converted.
- L = along the grain, R = radial, T = tangential.
- "Black ash" in the product description is taken to mean ash with a black finish (inferred). It should not be confused with the species black ash (*Fraxinus nigra*), which is weaker: MOR 87 MPa, MOE 11,000 MPa, SG 0.49 [S1].

## 2. Values to use

### 2.1 Elastic constants, 12% MC (shear moduli of the recommended row: 9% MC)

| | EL | ER | ET | GLR | GLT | GRT | nu_LR | nu_LT | nu_RT | nu_RL | nu_TL | nu_TR |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **Recommended** | 13,000 | 1,500 | 820 | 1,340 | 890 | 270 | 0.30 | 0.52 | 0.70 | 0.035 | 0.033 | 0.383 |
| Low bound, measured (Clauss, compression) | 9,196 | 838 | 578 | 1,468 | 1,234 | 302 | 0.30 | 0.21 | 0.58 | 0.027 | 0.013 | 0.400 |
| White ash cross-check | 13,200 | 1,650 | 1,056 | 1,439 | 1,016 | not given | 0.371 | 0.440 | 0.684 | 0.046 | 0.035 | 0.438 |

E and G in MPa. The last three columns are computed from symmetry in all rows.

- **Recommended row.** E and major Poisson ratios are Niemz 1993 (density 0.69 g/cm3, 12% MC). Shear moduli are Hearmon 1948 (0.67 g/cm3) **at 9% MC, not 12%** (corrected; the table in [S3] says so). They may be slightly high for 12% MC; 9% is close to the indoor service MC in section 2.4, so the values are kept (inferred). Both sets are tabulated in Clauss et al. [S3]. Combining the two sources is my choice (inferred). EL = 13,000 agrees with the DIN 68364-based tables [S5, S6].
- **Clauss row.** One trunk near Zurich, density 0.60 g/cm3. The authors say their EL is notably lower than the literature [S3]. Use it as the soft bound for deflection.
- **White ash row.** Bending MOE 12,000 MPa plus 10% for shear, times the published ratios ET/EL 0.080, ER/EL 0.125, GLR/EL 0.109, GLT/EL 0.077 [S1]. The handbook leaves GRT/EL blank for white ash.
- **Checks run.** All three sets satisfy symmetry to rounding and give a positive definite compliance matrix (GRT 270 MPa was assumed for white ash).

Range in the literature table of [S3]: EL 8,947-16,406; ER 1,500-1,875; ET 800-1,268; GLR 860-1,410; GLT 415-1,030; GRT 250-511 MPa. EL CoV is 22% between trees [S1] and 10-12% inside one trunk [S3]. EN 338 E0,05 is 10,900 MPa for D40, the same in the 2009 and 2016 editions [S9, S31].

### 2.2 Strength of small clear specimens, 12% MC

| Property | Mean | CoV | 5th percentile | White ash [S1] | Source of the mean |
|---|---|---|---|---|---|
| Bending MOR | 105 MPa | 16% | 80 MPa | 106 | [S6]; 102 in [S7] |
| Compression parallel | 50 MPa | 18% | 37 MPa | 51.1 | [S6]; 44 in [S7]; 33 measured in [S4], called low by its authors |
| Tension parallel | 130 MPa | 16% (borrowed from MOR) | 99 MPa | not listed | [S5], [S6] |
| Compression perpendicular, R / T, 2% strain | 8.0 / 7.1 MPa | 7.6 / 8.6% | 6.67 MPa (structural size) | 8.0 (proportional limit) | [S4]; [S8] |
| **Tension perpendicular, R / T** | 13.2 / 7.5 MPa | 10.4 / 28.3% | **3.4 MPa (structural size)** | 6.5 | [S4]; [S8] |
| Shear parallel | 13.0 MPa | 14% | 10 MPa | 13.2 | see below |
| Rolling shear | 3.5 MPa | none found | none found | none found | inferred, see below |

- CoV values are from Wood Handbook Table 5-6, which covers about 50 species tested green [S1], except where measured on ash.
- 5th percentiles of bending, compression, tension parallel and shear are my lognormal computations (inferred).
- **Tension perpendicular.** The 3.4 MPa is the characteristic value from 56 ash specimens of 45x180x70 mm [S8]. The lognormal 5th percentile of the small tangential specimens is about 4.6 MPa (inferred), so the two agree roughly. EN 338 allows only 0.6 MPa for graded timber [S9].
- **Shear parallel.** I found no strong primary source for European ash. 12.8 MPa comes from a weak consumer site [S20]; white ash gives 13.2 [S1]; glued ash blocks gave means of about 13-17 MPa [S16]. The 13.0 is my rounding (inferred).
- **Rolling shear.** The Wood Handbook rule is 18-28% of shear parallel [S1], which gives 2.4-3.7 MPa. Beech measured higher: 5.4-5.6 MPa in earlier studies and 4.5-7.0 MPa in a 2026 paper, depending on specimen size [S10]. For ash, 3.5 MPa is a cautious pick.

**Graded structural timber, EN 338:2016 (corrected; secondary sources [S30, S31]):**

| Class | fm,k | ft,0,k | ft,90,k | fc,0,k | fc,90,k | fv,k | E0,mean | E0,05 | G | rho_k |
|---|---|---|---|---|---|---|---|---|---|---|
| D40 | 40 | 24 | 0.6 | **27** | **5.5** | **4.2** | 13,000 | 10,900 | 810 | 550 |
| D50 | 50 | 30 | 0.6 | **30** | **6.2** | **4.5** | 14,000 | 11,800 | 880 | 620 |

- **Corrected.** This table first gave fc,0,k 26 / 29, fc,90,k 8.3 / 9.3 and fv,k 4.0 / 4.0 from [S9]. Those are EN 338:2009 values. EN 338:2016 supersedes that edition and lists a change of some characteristic values [S32]. Do not use 8.3 MPa across the grain.
- The D40 row agrees in [S30] and [S31]. The D50 row was read only in [S31]. The standard itself was not opened.
- [S30] also gives a characteristic rolling shear strength of 1.2 MPa for D40. The 3.5 MPa above is a mean for small clear wood, so do not use it as a design value.

Visually graded ash LS10 and better was found assignable to D40 [S11]. D40 allows for knots, sloping grain and checks. Hand-picked, straight-grained 30x30 mm stock should lie between D40 and the clear-wood 5th percentile (inferred).

### 2.3 Density, hardness, impact, fracture

| Property | Value | Range | Status and source |
|---|---|---|---|
| Density | 690 kg/m3 | 450-860 | verified [S5, S7] |
| Density CoV | 10% | | verified for specific gravity [S1] |
| Brinell, perpendicular / parallel | 38 / 65 N/mm2 | 28-41 / 64-65 | verified [S5, S6, S7] |
| Janka, side | 6.7 kN | 5.9-10.5 | [S7], marked there as **converted** from another hardness value, not measured (corrected); white ash 5.9 measured [S1] |
| Impact bending work | 68 kJ/m2 | 60-68 | verified [S5, S7] |
| KIc | 0.45 MPa m^0.5 | 0.22-0.55 | **not ash**: general range, red oak 0.41, sugar maple 0.48 [S1]; inferred |
| KIIc | 1.65 MPa m^0.5 | 1.65-2.40 | **not ash**: low end of the general range [S1]; inferred |
| Gf, mode I | 0.30 N/mm | 0.27-0.35 | **not ash**: oak, Reiterer 2002, quoted in [S12]; inferred. The JSON low of 0.20 is my allowance |

Ash fracture values do exist: Majano-Majano, Hughes and Fernandez-Cabo 2012, Wood Sci Technol 46:5-21, tested *F. excelsior* for KIc and Gf. I could open only the abstract, which gives no numbers.

### 2.4 Moisture and shrinkage

| Property | Radial | Tangential | Longitudinal | Source |
|---|---|---|---|---|
| Green to ovendry | 5.0% | 8.0% | 0.2% | [S5]; 4.5 / 7.0 in [S7]; white ash 4.9 / 7.8 [S2] |
| Per 1% MC | 0.21% | 0.38% | | [S5]; 0.17-0.21 / 0.27-0.38 in [S7] |

- Equilibrium MC at 21 C is 6.2% at 30% RH, 9.2% at 50% RH and 12.0% at 65% RH [S2, Table 4-2]. A heated flat therefore runs at roughly 6-12% over the year. The RH band is my assumption.
- **Effect on this chair (inferred).** The seat is 340 mm across the grain. It moves 0.7 mm (radial) to 1.3 mm (tangential) per 1% MC. Drying from 12% to 7% means 3.6 to 6.5 mm. The seat grain runs left to right, so this movement runs front to back, along the two seat side rails. The rails (corrected: not posts) hardly move along their own length, so the seat joint must allow for the difference or the glue line and the seat will be loaded across the grain. Order the timber at 8-10% MC.
- MOR changes with MC by Wood Handbook Eq. 5-3 (white ash Mp = 24%): factor 1.17 at 8% MC and 0.89 at 15% (inferred). The handbook says not to use this formula for tension perpendicular.

### 2.5 Grain angle

- MOR relative to straight grain: 0.96 at 1:25, 0.93 at 1:20, 0.89 at 1:15, 0.81 at 1:10, 0.55 at 1:5 [S1, Table 5-12]. A purchase limit of 1:20 costs 7% (inferred).
- Hankinson: N = P Q / (P sin^n + Q cos^n). Exponents n: tension 1.5-2, compression 2-2.5, bending 1.5-2, MOE 2 [S1]. For ash MOE, 2.5 (LT) and 2.25 (LR) [S3].

### 2.6 Duration of load, creep, fatigue

| Property | Value | Source |
|---|---|---|
| kmod, service class 1 and 2: permanent / long / medium / short / instantaneous | 0.60 / 0.70 / 0.80 / 0.90 / 1.10 | EN 1995-1-1 as reproduced in [S9, S13] |
| kdef, solid timber, SC1 / SC2 | 0.60 / 0.80 | EN 1995-1-1 as reproduced in [S13] |
| gamma_M, solid timber | 1.3 | EN 1995-1-1 as reproduced in [S13]; German annex not checked |
| Failure in 1 s against a test of about 5 min | about +10% | [S1] |
| 10 years of continuous bending | about 60% or less of short-term strength | [S1] |
| Added creep after several years at design load | about equal to the elastic deflection | [S1] |

**Fatigue, clear straight-grained wood, 12-15% MC, maximum stress as a share of static strength [S1, Table 5-17]. Not specific to ash.**

| Loading | Range ratio R | Max stress | Cycles |
|---|---|---|---|
| Bending, cantilever | 0.45 / 0 / -1 | 45% / 40% / 30% | 30 million |
| Bending, rotational | -1 | 28% | 30 million |
| Bending, third-point | 0.1 | 60% | 2 million |
| Same, with 1:12 grain slope / plus small knots | 0.1 | 50% / 40% | 2 million |
| Tension parallel | 0.1 | 50% | 30 million |
| Finger joint, tension | 0.1 | 40% | 30 million |
| Compression parallel | 0.1 | 75% | 3.5 million |
| Shear parallel, glulam | 0.1 | 45% | 30 million |

- **Straight-line S-N model (inferred).** S/S_static = 1 - k log10(N), with k = 0.080 for R = 0 and 0.094 for R = -1. It gives 0.60 / 0.53 at 100,000 cycles and 0.52 / 0.44 at 1 million. It is a line through two points, not a regression.
- **Beech, 3-point bending [S14].** Mean life 318,529 cycles at 80% of MOR, 628,844 at 70%, 854,190 at 60%, at least 1 million at 50%. The authors propose 50% of MOR as the allowable stress for beech furniture. These lives look long next to Table 5-17, so they should not be the only basis.
- No S-N data for ash was found.

## 3. Friction

| Pair | Static | Kinetic | Status and source |
|---|---|---|---|
| Hardwood on hardwood, MC below 20% | 0.48 (0.28-0.78) | 0.38 | verified, mean of 59 values [S15] |
| Same, EN 1995-2 design value, planed | 0.20 perpendicular, 0.17 parallel | | verified as quoted in [S15] |
| Chestnut end grain, two sliding directions | 0.45 / 0.39 (CoV 32-37%) | 0.32 / 0.25 | verified [S17] |
| Foot on oak parquet | **0.40 (0.20-0.60)** | 0.29 | inferred from the rows above; finish not covered |
| Foot on ceramic tile, dry | **0.35 (0.20-0.50)** | | inferred: smooth hard surfaces 0.3-0.5 kinetic [S2], wood on stone 0.2-0.4 [S18] |
| Foot on concrete | **0.55 (0.30-0.93)** | 0.30-0.60 dry, 0.30-0.50 wet [S21] | corrected to inferred. Static values: 0.62 clean and dry [S18]; 0.93 for spruce along the grain at 20-25% MC [S22]. 0.55 smooth and 0.7 rough are load-securing coefficients from EN 12195-1 for sawn timber, "dry or wet, swept clean", not labelled static or sliding [S19]. The [S21] table is headed sliding friction, so it moved to the kinetic column |
| Felt on wood | 0.35 (0.20-0.50) | | **unverified**: one vendor blog gives "~0.35" without a test method and without saying static or sliding [S23]; the range is my assumption |

- No measurement was found for wood on ceramic tile, wood on lacquered or oiled parquet, or felt on any floor.
- A foot that stands on one sharp edge was not covered by any source. All data are for flat contact.
- For stability work, run the low values as well as the mean: 0.20 can occur on a smooth, dusty or lacquered floor (inferred).

## 4. Adhesives

### 4.1 EN 204 minimum values, thin joint, beech (table reproduced in [S24])

| Conditioning | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| 7 days standard climate | 10 | 10 | 10 | 10 |
| 3 h water, re-dried | | 8 | | |
| 4 days water, tested wet | | | 2 | 4 |
| 4 days water, re-dried | | | 8 | |
| 6 h boiling, 2 h cold water, tested wet | | | | 4 |

N/mm2. EN 204 covers non-structural adhesives. EN 205 specimens are 5 mm beech lamellae, 700 +-50 kg/m3, with a thin joint of about 0.1 mm [S24]. D3 and D4 have the same dry strength requirement. The class describes water resistance only.

### 4.2 Measured shear strength, N/mm2

| Adhesive | Wood | Value | Test | Source |
|---|---|---|---|---|
| PVAc | beech / oak | 10.5 (SD 1.18, min 8.4) / 12.0 | EN 205 | [S25] |
| PU | beech / oak | 11.6 (SD 1.49, min 8.9) / 12.3 | EN 205 | [S25] |
| PVAc (Titebond III) | beech | about 12.2 | EN 205, read from a chart | [S26] |
| **Epoxy** | beech | about 10.4 (SD about 0.7) | EN 205, read from a chart | [S26] |
| 1C-PUR, structural | **ash** | about 12.9 | block shear, read from a chart | [S16] |
| PRF / MUF / EPI, structural | **ash** | about 13.8 / 13.4 / 16.8 | block shear, read from a chart | [S16] |
| Titebond III | hard maple | 27.6 (4,000 psi) | ASTM D-905, maker's sheet | [S27] |

- The test methods differ, so rows are only comparable within one method. Do not use the 27.6 N/mm2 for design.
- **For ash with PVAc or epoxy no test was found.** I use 10 N/mm2 mean and, from the beech data, a 5th percentile of 8.6 (both inferred). A good joint is then roughly as strong as the wood in shear, and tension perpendicular to grain is the weaker mode.
- Ash bonded with 1C-PUR did poorly in soak-dry delamination: 81% delamination planed, about 29% sanded [S16]. Indoors this matters little (inferred).
- PVAc joints "yield under continued stress", in the words of Wood Handbook Table 10-1 [S28]. Joints should not rely on the glue line alone for a permanent load (inferred).
- Plain end grain to side grain joints carry hardly any load. Dowels, tenons or similar are needed [S28].

### 4.3 Bond line and pressure

- **Target 0.1 mm.** Measured lines on planed hardwood were 0.06-0.15 mm at 1.2 N/mm2 [S16].
- **Fit of tenons in beech [S29].** Lines of 0.012, 0.063 and 0.095 mm gave 239, 250 and 247 N m with PVAc, so no loss. Phenol-resorcinol lost 28% and urea-formaldehyde 11%. The tenon was 40 mm wide, 20 mm long and about 10 mm thick.
- **Limit for PVAc 0.15 mm (inferred).** No source I opened tests thicker PVAc lines.
- **Gap filling.** Table 10-1 calls epoxy and polyurethane gap-filling but gives no limit in mm [S28].
- **Pressure.** 0.7 N/mm2 for light to 1.7 N/mm2 for the densest woods [S28]; 1.2 used for ash [S16]; at least 0.5 in EN 205 [S24]. On a 30x30 mm face, 1.2 N/mm2 is 1.1 kN of clamp force (inferred).

## 5. Points that need care

1. **EL is uncertain by a factor of two** (8,200 to 16,400 MPa). Check deflection at 13,000 and again at about 9,000. A simple bending test on the bought stock would remove most of this doubt.
2. **Tension perpendicular to grain governs the joints.** Use 3.4 MPa or less at a corner where members meet, not the 7.5 to 13 MPa small-specimen means.
3. **FE peak stresses at sharp corners are not material stresses.** Average them over a stated length before comparing with any value here.
4. **Fatigue, friction on floors and fracture values are not ash-specific.** Treat them as ranges.

## 6. Not found

- Fracture energy and KIc of ash (abstract only).
- Rolling shear strength of ash.
- S-N data for ash.
- A primary source for shear strength parallel to grain of European ash.
- CoV of tension parallel for ash.
- Friction: wood on ceramic tile, wood on finished parquet, felt on any floor, edge contact.
- PVAc and epoxy shear strength on ash.
- A numeric gap limit for epoxy or PVAc.
- Original texts of EN 204, EN 205, EN 338, EN 1995-1-1, EN 1995-2 and DIN 68364. Only opened secondary sources were used. For EN 338:2016 only the title and foreword pages were seen [S32].

Pages that refused access and were not used: fpl.fs.usda.gov (403), link.springer.com (503), meridian.allenpress.com and scielo.cl (bot check), klebstoffe.com guidance sheets (404).

## 7. Sources

| Ref | Document | URL |
|---|---|---|
| S1 | USDA Wood Handbook FPL-GTR-282 (2021), ch. 5 | https://research.fs.usda.gov/download/treesearch/62244.pdf |
| S2 | Same, ch. 4 | https://research.fs.usda.gov/download/treesearch/62243.pdf |
| S3 | Clauss, Pescatore, Niemz 2014, Holzforschung 68(8):941-949 | https://www.research-collection.ethz.ch/bitstreams/b10cb21e-11ff-4800-8d1f-0f0ddf2f2d07/download |
| S4 | Mueller et al. 2020, J. Renewable Materials 8(9):1091-1109 | https://www.techscience.com/jrm/v8n9/39620/20200803005552_29478.pdf |
| S5 | Grosser, LWF Wissen 34 | https://lwg.bayern.de/mam/cms04/forsttechnik-holz/dateien/w34_das_holz_der_esche-eigenschaften_und_verwendung.pdf |
| S6 | LWF Wissen 81, table after DIN 68364 | https://lwg.bayern.de/mam/cms04/forsttechnik-holz/dateien/w81_beitraege_edelkastanie.pdf |
| S7 | GD Holz Merkblatt 088 Esche | https://www.tischler-schreiner-campus.de/pluginfile.php/11213/mod_resource/content/1/088_Esche.pdf |
| S8 | Kovryga, Stapel, van de Kuilen 2016, INTER 49-10-1 | https://pure.tudelft.nl/ws/portalfiles/portal/26736033/inter2016.pdf |
| S9 | Blass, Sandhaas, Timber Engineering (KIT). Its EN 338 table is the superseded 2009 edition | https://publikationen.bibliothek.kit.edu/1000069616/4403123 |
| S10 | Binder et al. 2026, Constr. Build. Mater. 538:147142 | https://publikationen.bibliothek.kit.edu/1000194958/184470094 |
| S11 | Torno, van de Kuilen, LWF aktuell 77 | https://lfl.bayern.de/mam/cms04/forsttechnik/dateien/a77-esche-fuer-tragende-verwendungen.pdf |
| S12 | Rademaker, TU Delft thesis | https://repository.tudelft.nl/file/File_82266bbb-c98c-4300-9f0e-c235c9667aa2 |
| S13 | Design of timber structures vol. 2, Eurocode 5 rules | https://www.universityofgalway.ie/media/timberengineeringresearchgroup/Design-of-timber-structures_Volume2_Rules-and-formulas-according-to-Eurocode-5.pdf |
| S14 | Wood Research 60(4):679-686, 2015, beech fatigue | https://www.centrumdp.sk/wr/201504/16.pdf |
| S15 | Aurand, KIT thesis vol. 40, friction | https://publikationen.bibliothek.kit.edu/1000176783/157074319 |
| S16 | Jiang et al., TUM, bonding of hardwoods | https://mediatum.ub.tum.de/doc/1280081/1280081.pdf |
| S17 | Villar-Garcia et al. 2020, chestnut friction | https://agro.icm.edu.pl/agro/element/bwmeta1.element.agro-41b9ffaa-3fde-423f-97f0-fdd9a17f4a29/c/Determination_of_the.pdf |
| S18 | Engineering Toolbox, friction | https://engineeringtoolbox.com/friction-coefficients-d_778.html |
| S19 | BG BAU Baustein A 070 | https://www.bgbau.de/fileadmin/Medien-Objekte/Medien/Bausteine/a_070/a_070.pdf |
| S20 | Baubeaver, Eschenholz (weak) | https://baubeaver.de/eschenholz/ |
| S21 | Berding, load securing | https://www.berdingbeton.de/fileadmin/Kanalbauseiten/Download/Sicherheits_Einbauhinweise/Ladungssicherung.pdf |
| S22 | Moehler, Herroeder, KIT, friction of sawn spruce | https://publikationen.bibliothek.kit.edu/1000173142/154606710 |
| S23 | Qidi blog, TPU feet (weak, vendor) | https://us.qidi3d.com/blogs/print-lab/tpu-furniture-feet-stop-sliding |
| S24 | FNR final report 22004415, Tab. 7.2 | https://www.fnr.de/fileadmin/projektdatenbank/22004415.pdf |
| S25 | Kral, Klimek, Decky 2015, J. For. Sci. 61(5):189-192 | https://www.agriculturejournals.cz/publicFiles/95_2014-JFS.pdf |
| S26 | Materials 2024, 17, 6212, styrene-modified beech and alder (values used here: unmodified beech) | https://pmc.ncbi.nlm.nih.gov/articles/PMC11677072/ |
| S27 | Titebond III data sheet | https://ardec.ca:443/media/catalog/specs/tds-titebond-III-ultimate-wood-glue.pdf |
| S28 | USDA Wood Handbook, ch. 10 | https://research.fs.usda.gov/download/treesearch/62250.pdf |
| S29 | Tankut 2007, Wood Research 52(4):69-78 | https://www.woodresearch.sk/wr/200704/07.pdf |
| S30 | FH Bielefeld, Leporello 1, EC5 member design, 4 May 2020, table after DIN EN 338:2016-07 | https://www.fh-bielefeld.de/multimedia/Fachbereiche/Campus+Minden/%C3%9Cber+uns/Labore_+Lehrgebiete/Labore/Labor+konstruktiver+Ingenieurbau/Leporello/Leporello+1+_+Bemessung+von+Bauteilen+nach+EC5+_+2020+05+04-p-134198.pdf?download=1 |
| S31 | Blueprints (open-source Python package blue-prints 0.8.0), EN 338:2016 Table 3. Values read in the package code; the page describes the table | https://blueprints.readthedocs.io/en/stable/API%20reference/codes/eurocode/en_338_2016/chapter_5_classification_of_structural_timber/table_3/ |
| S32 | EN 338:2016, preview of the Slovak edition (supersedes 2009, list of changes) | https://normy.normoff.gov.sk/norma/123154/nahlad |
