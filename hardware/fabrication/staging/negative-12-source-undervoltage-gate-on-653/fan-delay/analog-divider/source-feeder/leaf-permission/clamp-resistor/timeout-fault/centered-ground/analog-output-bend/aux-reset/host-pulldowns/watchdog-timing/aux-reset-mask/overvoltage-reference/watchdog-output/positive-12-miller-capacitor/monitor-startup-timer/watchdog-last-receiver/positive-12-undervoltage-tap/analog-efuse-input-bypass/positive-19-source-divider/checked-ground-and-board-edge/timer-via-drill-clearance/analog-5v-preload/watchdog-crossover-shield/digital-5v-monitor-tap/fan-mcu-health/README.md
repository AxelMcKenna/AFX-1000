# Fan controller health output

F_U1 pin 6 now reaches F_R3 pin 1 and F_U12 pin 1. The 0.20 mm health trace runs 14.70 mm across the front, In5 and In2 layers, with two 0.60 mm vias. Ground vias connect the adjacent reference layers 1.77 mm and 3.46 mm from the two signal vias. The In4 reference-status trace moves locally to clear the new fan-controller escape and gains 0.045 mm in length.

KiCad reopened the board with 225 open connections and preserved every other physical pad group. The edited copper clears other nets by at least 0.2174 mm. The two signal drills clear nearby pad openings by at least 0.2973 mm. All 2,344 exported drill hits match the board. Across the board, via drill edges clear the mask and paste openings by at least 0.1050 mm.

The existing ground fill covers the health trace outside the signal vias’ clearance openings. Full-board refill, design-rule checks and the effect of the In4 edit on the adjacent +19 V power copper remain under review.

[Editable project](power_protection.kicad_pro) · [Parent](../README.md) · [Connectivity](candidate.json) · [Cut and restoration checks](cut.json) · [Routing geometry](plan.json) · [Reference copper](design-reference.json) · [Copper clearance](clearance.json) · [Mask and paste](openings.json) · [Drill export](drill-export.json)
