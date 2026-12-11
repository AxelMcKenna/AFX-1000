# Protected positive 12 V undervoltage sensing tap

The [editable KiCad project](power_protection.kicad_pro) has 230 open connections. M_R25 pad 1 now connects to the protected 12 V branch containing the overvoltage divider M_R31, E_C12, E_R23, E_R24 and E_J3 pin 4. The routing adds the undervoltage sensing input while keeping the load-current path separate. KiCad recorded one pad-group join and zero splits relative to the [231-open watchdog board](../README.md). [Physical pad groups](connectivity.json)

The 0.25 mm sensing trace runs 55.11 mm and uses 4 through vias with 0.60 mm lands and 0.30 mm drills. A local ground zone on In1.Cu extends from the existing ground via beside M_R25 to the underside of the input land. Its outline overlaps 0.874 mm² of existing ground copper and clears the nearest foreign copper by 2.041 mm. Native measurement of the added signal copper found 0.275 mm minimum foreign clearance and 0.272 mm minimum drill-to-pad-opening clearance. [Route and ground zone](route.json) · [Copper and opening measurements](clearance.json)

The previous E_R22 source-tap via at (47.1375, 152.096) mm had both connected traces on In2.Cu. Removing it preserved the existing connections. The combined layout carries the positive comparator-reference repair, startup timing resistor, both watchdog receiving branches, and the E_R22 Miller-capacitor connection.

Full-zone refill, verification of the filled reference under M_R25, whole-board DRC and fabrication export checks are pending for this authored board.
