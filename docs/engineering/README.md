# Engineering: overview

**What was calculated.** The strength, stiffness and stability of the chair with the confirmed lean of 10.0 degrees, flat-cut 10.0 degree floor-parallel feet, and concealed milled ash loose twin tenons (`H02` to `H07`) bonded with slow-set structural toughened epoxy (joinery version 3). A solid model of the whole chair gives the forces in every joint for ten load cases from EN 12520, EN 1728 and daily use (with the backrest push applied on the true seat centreline). A second model gives the strength of the joints. Its cohesive strength baseline was fitted to 37 published slip-fit test series and compared with 20 more, with epoxy bondline stiffness modelled explicitly. Stability was calculated against EN 1022. No part of the chair and no joint has been tested. This is not a certificate.

**The five most important results**

1. **The chair fails two stability cases of EN 1022 by calculation**, both towards the side it leans to: seen from the front the right side, for the person sitting in it the **left** side (short by 12.1 and 3.1 N·m). Better joints and flat-cut feet do not remove the overhang. Sit in the middle, at most 60 mm off centre towards that side. Do not perch or push down on that edge.
2. **Careful sitting is covered for an average joint. A weak joint is not covered.** A weak joint (1 in 20) at the left corners or at J09 could fail within days of use by a 110 kg person:

   | Daily use, share of the joint strength | Joint | Average joint | Weak joint (1 in 20) |
   |---|---|---|---|
   | 110 kg, sitting still in the middle | J01 with J08 | 48 % | 84 % |
   | 110 kg, sitting down normally | J01 with J08 | 57 % | **101 %** |
   | 110 kg, 60 mm off centre, leaning back | J03 with J07 | 54 % | 95 % |
   | 110 kg, sitting down hard | J01 with J08 | 76 % | **135 %** |
   | 80 kg, sitting down hard | J01 with J08 | 56 % | 98 % |

3. **EN 12520 strength is not shown to be met.** In the seat and back test S2 (328 N on the back rail at the seat centreline) the rear left corner (J03 with J07) is at 108 % and J09 at 82 % of the estimated mean strength; in the sideways test away from the lean (S5b) the calibrated beam model puts J01 with J08 at 113 % (solid model 72 %). After 25,000 load cycles of D1 the rear left corner J03/J07 is at 113 % of what remains. In a random study of 3,000 simulated chairs with all joint forces, 61 % overload a joint in S2 (58 % solid model only) and 65 % in D1. EN 12520 Test 13 (backward fall impact) is not dynamically simulated and must be checked on a physical prototype.
4. **Do not drop into the chair.** A free fall of 25 mm with 110 kg uses 111 to 138 % of J03, the joint with the short tenons (83 % with soft joints).
5. **Version 3 loose twin tenons match twin-tenon strength while fixing manufacturability and seat details.** Type A mean strength rises from 48 N·m (version 1) to 65 N·m without any unmachinable narrow end-grain slots or PVAc open-time risk. The six beech 8 x 40 seat Dominos and the 5.9 mm ash lip above/below the slots were checked explicitly (peak 584 N in S3, lip shear 1.98 MPa, 22 % of 5th-percentile wood shear strength). Flat-cut feet reduce floor contact stress to 1.2 MPa under 970 N, well below the 8 MPa oak floor limit.

**What is not known.** The real strength of your own joints. Published tests from different laboratories differ by a factor of up to 2.7 for the same joint size, because of fit and gluing, and structural toughened epoxy is conservatively kept at the lower Kasal slip-fit baseline here. **Break nine sample joints first**, three of each type. To count as "as strong as calculated", J09 needs a mean of 64 N·m with no sample below 52, J01 35 and 27, J03 25 and 20 (`joints.md`, section 12). Nothing in this test shows that the chair passes EN 12520. Also unknown: the strength of the 9 mm tenons of J03 and J08, because none of the published tests we found has tenons that short; fatigue of epoxy-bonded wood joints, long-term creep, and the exact stiffness of the test pads in the impact test.

| Document | Content |
|---|---|
| `joints.md` | joint strength, comparison with tests, use of each joint, sample tests |
| `structure.md` | the whole chair: forces, stress, seat Dominos, movement, impact, spread, version 1 against version 3 |
| `stability.md` | tipping, EN 1022, flat-cut feet, safe use |
| `fea/summary.json` | the main numbers in one file |

The seat is calculated as the wedge from FRAMA's 3D file, with 3.5 mm front and rear movement gaps (7.0 mm total, sized for 14.0 % wood moisture / ~75 % RH). With the even board from FRAMA's product photo the chair is 0.21 kg lighter, the stability result is the same, and the joint forces change by at most 0.25 N·m (`stability.md`, section 5, and `structure.md`, section 12).
