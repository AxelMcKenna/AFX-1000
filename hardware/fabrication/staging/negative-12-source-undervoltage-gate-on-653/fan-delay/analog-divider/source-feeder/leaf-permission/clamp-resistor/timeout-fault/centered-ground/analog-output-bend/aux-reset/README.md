# Auxiliary supply supervisor reset

The reset output and its pull-up, E_U19 pin 6 and E_R135 pin 1, now reach E_U35 pin 3. KiCad reopens the board with 239 missing connections. Every other physical pad group matches the 240-open parent. [Editable project](power_protection.kicad_pro) · [Native connectivity](connectivity.json) · [Parent routing change](../README.md)

The edited reset traces total 65.061 mm and use five 0.60 mm through vias with 0.30 mm drills. The smallest included bend angle is 141.0°. Each layer change has a ground via bonded to its reference planes within 2.589 mm on the parent fill. The revised 2.5 V auxiliary supply branch stays 0.40 mm wide and measures 5.767 mm. [Copper edits](copper-edit.json) · [Route and return measurements](route-metrics.json)

The changed copper clears foreign lands, traces and vias by at least 0.200955 mm. The minimum edited drill-edge clearance to a pad opening is 0.121419 mm. All 2,100 through-via drills clear the surface-mount lands. Full-board refill, DRC and manufacturing checks are pending on this stage. [Local clearance](clearance.json) · [Via and land check](via-lands.json)
