# Auxiliary supply supervisor reset

The reset output and its pull-up, E_U19 pin 6 and E_R135 pin 1, now reach E_U35 pin 3. KiCad reopens the board with 239 missing connections. Every other physical pad group matches the 240-open parent. [Editable project](power_protection.kicad_pro) · [Native connectivity](connectivity.json) · [Parent routing change](../README.md)

The edited reset traces total 65.061 mm and use five 0.60 mm through vias with 0.30 mm drills. The smallest included bend angle is 141.0°. Each layer change has a ground via bonded to its reference planes within 2.589 mm on the parent fill. The revised 2.5 V auxiliary supply branch stays 0.40 mm wide and measures 5.767 mm. [Copper edits](copper-edit.json) · [Route and return measurements](route-metrics.json)

The changed copper clears foreign lands, traces and vias by at least 0.200955 mm. The minimum edited drill-edge clearance to a pad opening is 0.121419 mm. All 2,100 through-via drills clear the surface-mount lands. [Local clearance](clearance.json) · [Via and land check](via-lands.json)

All 540 copper zones were refilled. KiCad 10.0.8 reported 239 missing connections, zero other DRC findings and zero schematic parity findings. The physical pad groups matched through refill and reload. Removing any one of the five new reset vias restored the parent’s 240 missing connections and every original pad group. Schematic ERC retained the ground-pin warnings on N_U19 and N_U24. [Refill](native-refill.json) · [Full DRC](full-drc.json) · [Via cut tests](cuts.json) · [ERC](erc.json)

The Excellon export reproduced 2,306 holes, including all 2,100 vias. Via drills cleared all surface-mount lands and both faces’ plotted mask and paste openings. The smallest plotted drill-edge clearance was 0.071 mm. [Drills](drill-export.json) · [Plotted film openings](openings.json) · [Refilled via lands](refilled-lands.json)

The refilled ground planes cover each edited trace centerline outside the signal via clearances, allowing 0.005 mm for the polygonized clearance edges. Two reset legs retain 0.004515 mm² of combined trace-edge area outside this coverage. The E28_OUT_READY trace lost 0.002982 mm² of reference at one edge, with its centerline still covered there. The aggregate retained-trace centerline change in the review window measured less than 0.000003 mm. Each of the five return vias contacts each reference plane listed in the report over at least 0.2120 mm² per plane. The compared supply-plane fills matched throughout the window. [Refilled reference measurements](filled-reference.json)
