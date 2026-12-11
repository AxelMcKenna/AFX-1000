# Negative-bias filter placement review

On the 197-open eFuse input layout, M_U3 pin 10 joins the filter at M_R67 pin 2 and M_C23 pin 1. Removing the comparator escape via restores every parent pad group. Reinstalling it restores the 196-open candidate. The resistor and capacitor keep their pad UUIDs and schematic nets.

The ledger records the complete KiCad source objects before and after moving the two footprints, changing their traces and adding two local ground regions. The parent and candidate layout hashes appear in the verification record. KiCad refilled all 605 zones and preserved the 196-open pad groups after reopening the layout. The full-board rule check found zero other violations, schematic parity findings or ignored checks. In the filter region all 10 changed routes retain adjacent ground over their full width outside their own via clearances. No neighboring trace lost ground coverage there. The drill export reproduced 2,420 holes. The smallest drill-edge clearance to a mask or paste opening was 0.105 mm. The outstanding feeder return and thermal findings from the parent remain under review.

[Connectivity check](native.json) · [Changed routes and placement](delta.json) · [Board object changes](ledger.json)

[Editable project](power_protection.kicad_pro) · [DRC](drc.json) · [Ground coverage](whole-reference.json) · [Drills](drill-export.json) · [Mask and paste](openings.json)
