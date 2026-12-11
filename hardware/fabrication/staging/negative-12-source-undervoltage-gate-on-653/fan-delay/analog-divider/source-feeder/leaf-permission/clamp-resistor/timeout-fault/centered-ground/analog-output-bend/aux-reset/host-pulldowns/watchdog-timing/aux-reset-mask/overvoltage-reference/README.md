# Positive 19 V overvoltage comparator reference

E_R59 and E_R60 now sit on the back of the power board near comparator E_U9. Their reference node connects to E_U9 pin 5 with 18.26 mm of total routed copper. The former E_R60 branch and an unused ground via from the earlier host pull-down placement were removed.

KiCad reopened the editable board with 235 unconnected items. The comparator input joined the two-resistor reference node and every other previously connected land group was preserved. The nearest moved courtyard clears by 0.39 mm. The minimum fixed-copper clearance on edited objects is 0.2133 mm. The plotted mask and paste openings clear every via drill by at least 0.1050 mm. The drill export matched all 2,310 holes.

Full refill and board-wide design-rule verification are pending. [Editable project](power_protection.kicad_pro) · [Parent project](../power_protection.kicad_pro) · [Changed copper](candidate.json) · [Placement](placement.json) · [Copper clearance](clearance.json) · [Mask and paste](openings.json) · [Drills](drill-export.json)
