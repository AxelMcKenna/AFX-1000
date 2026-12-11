# Fan controller health output

F_U1 pin 6 now reaches F_R3 pin 1 and F_U12 pin 1. The 0.20 mm health trace runs 14.70 mm across the front, In5 and In2 layers, with two 0.60 mm vias. Ground vias connect the adjacent reference layers 1.77 mm and 3.46 mm from the two signal vias. The In4 reference-status trace moves locally to clear the new fan-controller escape and gains 0.045 mm in length.

KiCad reopened the board with 225 open connections and preserved every other physical pad group. The edited copper clears other nets by at least 0.2174 mm. The two signal drills clear nearby pad openings by at least 0.2973 mm. All 2,344 exported drill hits match the board. Across the board, via drill edges clear the mask and paste openings by at least 0.1050 mm.

The existing ground fill covers the health trace outside the signal vias’ clearance openings. The native refill retained every connected pad group across 546 zones. Full-board DRC reported 225 open connections, 0 additional findings, 0 schematic-parity findings and 0 ignored checks. The largest uncovered health-trace centerline outside the signal vias’ clearance openings measured 0.000000 mm. The local plane comparison identified 0 unchanged trace segments with more than 0.001 mm of newly lost adjacent ground coverage where the opposite layer supplies no ground.

The +19 V force-path model at 85 °C and 0.03 mm mesh gives 0.490 mΩ nominal and 0.625 mΩ under the mixed-process assumptions. [Full-board DRC](full-drc.json) · [Refill and pad groups](native-refill.json) · [Return paths](refilled-reference.json) · [Local copper changes](refill-effects.json) · [Force-path geometry](positive-copper.json) · [Resistance model](positive-current.json)

[Editable project](power_protection.kicad_pro) · [Parent](../README.md) · [Connectivity](candidate.json) · [Cut and restoration checks](cut.json) · [Routing geometry](plan.json) · [Reference copper](design-reference.json) · [Copper clearance](clearance.json) · [Mask and paste](openings.json) · [Drill export](drill-export.json)
