# Dual-rail regulator feeds and load-return pickups

This intermediate power-board patch starts from the exact native board in the parent directory. It preserves the schematic and the external connector footprints. On reopening the candidate in KiCad 10, the power board has 327 unconnected items, down from 336 on its staged parent. The seven imported input, output and local regulator connections all have the intended net and physical pad group. None of their new conductor endpoints dangle.

The 0.8 mm rectifier feed extends 208.03 mm from the regulator input group to the existing RAW_P17 source group. The route uses seven 0.60 mm vias with 0.30 mm drills. Both ends land on the center of existing conductors. The source-side verification reloaded all 79 segments and seven vias in the same group as P_D3 pin 1, P_C41 pin 1, and P_U8 pins 4 and 5. Its minimum clearance to the screened foreign metal is 0.30 mm. The captured ground fills cover all but 2.45 mm of centerline on an adjacent layer. At a calculated 156.27 mA, forward drop is 13.19 mV with the reference copper and 16.82 mV under the conditional mixed-copper assumption. The calculation covers the supply conductor and its barrels. Recheck reference coverage after a final zone refill.

Ground traces join the original +19 V divider, +12 V divider and reference to connector E_J3 pin 2. Their routed lengths are 37.06, 43.12 and 41.14 mm respectively. Native connectivity confirms the three endpoints join the connector group. Dedicated Kelvin behavior requires a post-refill check that cutting the terminal leads disconnects each source from ground everywhere else.

The +12 V lower divider still requires a feedback pickup. The op-amp bypass needs a placement and return correction. The alternative fan tachometer transfer via intersected a Kelvin-return trace on In6 and was omitted. This layout remains a placement and routing study.

Apply the binary patch after reconstructing the parent board at the release path embedded in the patch. The patch record gives the SHA-256 hashes for forward and reverse reconstruction.
