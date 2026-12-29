# Engineering: overview

**What was calculated.** The strength, stiffness and stability of the chair with the confirmed lean of 10.0 degrees and the hidden twin tenon joints (joinery version 2). A solid model of the whole chair gives the forces in every joint for ten load cases from EN 12520, EN 1728 and daily use. A second model gives the strength of the joints. Its glue values were fitted to 37 published test series and compared with 20 more. Stability was calculated against EN 1022. No part of the chair and no joint has been tested. This is not a certificate.

**The five most important results**

1. **The chair fails two stability cases of EN 1022 by calculation**, both towards the side it leans to: seen from the front the right side, for the person sitting in it the **left** side (short by 12.6 and 3.3 N·m). Better joints do not change that. Sit in the middle, at most 60 mm off centre towards that side. Do not perch or push down on that edge.
2. **Careful sitting is covered for an average joint. A weak joint is not covered.** A weak joint (1 in 20) at the left corners or at J09 could fail within days of use by a 110 kg person:

   | Daily use, share of the joint strength | Joint | Average joint | Weak joint (1 in 20) |
   |---|---|---|---|
   | 110 kg, sitting still in the middle | J03 with J07 | 41 % | 72 % |
   | 110 kg, sitting down normally | J03 with J07 | 49 % | 86 % |
   | 110 kg, 60 mm off centre, leaning back | J09 | 51 % | 90 % |
   | 110 kg, sitting down hard | J03 with J07 | 65 % | **115 %** |
   | 80 kg, sitting down hard | J03 with J07 | 47 % | 84 % |

3. **EN 12520 strength is not shown to be met.** In the seat and back test the rear left corner (J03 with J07) is at 108 % and J09 at 97 % of the estimated mean strength. After 25,000 load cycles both are at or above 100 % of what remains. In a random study with all joint forces about three of four simulated chairs overload a joint in this test.
4. **Do not drop into the chair.** A free fall of 25 mm with 110 kg already uses 97 to 124 % of J03, the joint with the short tenons.
5. **Twin tenons helped the main joints** (type A from 48 to 68 N·m), but J03 and J08 became slightly weaker.

**What is not known.** The real strength of your own joints. Published tests from different laboratories differ by a factor of up to 2.7 for the same joint size, because of fit and gluing. **Break nine sample joints first**, three of each type. To count as "as strong as calculated", J09 needs a mean of 67 N·m with no sample below 53, J01 41 and 32, J03 24 and 19 (`joints.md`, section 12). The expected values lie close to these limits, so the middle outcome is likely. Nothing in this test shows that the chair passes EN 12520. Also unknown: the strength of the 9 mm tenons of J03 and J08, because none of the published tests we found has tenons that short; fatigue of glued joints, long-term creep, and the exact stiffness of the test pads in the impact test.

| Document | Content |
|---|---|
| `joints.md` | joint strength, comparison with tests, use of each joint, sample tests |
| `structure.md` | the whole chair: forces, stress, movement, impact, spread, version 1 against version 2 |
| `stability.md` | tipping, EN 1022, safe use |
| `fea/summary.json` | the main numbers in one file |

The seat is calculated as the wedge from FRAMA's 3D file. With the even board from FRAMA's product photo the chair is 0.21 kg lighter, the stability result is the same, and the joint forces hardly change (`stability.md`, section 5, and `structure.md`, section 12).
