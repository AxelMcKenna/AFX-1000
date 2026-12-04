# Local +19 V feedback and module input routing

The +19 V feedback takes off at the original local SET capacitor via. Its new 28.893 mm sense trace reaches P_R20 pin 1 after three transfers. Together with the existing 4.125 mm regulator-pin-to-via conductor, the sense path is approximately 33.0 mm. Native reload connects P_U7 pin 4, the SET capacitor, the SET resistor and the upper feedback divider. P_R17 reaches the reference output group in 3.885 mm and the +12 V divider junction reaches its compensation capacitor in 4.557 mm.

G_C1 moves to (111.6, 168.6) with 0° native orientation. The capacitor clears the neighboring regulator and eFuse bodies by 0.250 mm and their courtyards by 0.260 mm. Four 0.8 mm F.Cu tracks recover the six-pad module input group and the five-pad module return group. The TVS-to-capacitor connections measure 3.452 mm and 4.322 mm. All added module trace ends land on copper, with at least 0.7556 mm to existing foreign front metal.

The exact incremental patch applies to the corrected parent board. Independent reload verified all newly routed net assignments and the expected pad groups, with 336 unrefilled opens. The redundant zero-length 5 V segment at (41.75, 146.75) is also removed. The two dedicated divider-return pickups, +12 V divider bottom connection, copper refill, supply and ground returns, and full native DRC remain under evaluation.
