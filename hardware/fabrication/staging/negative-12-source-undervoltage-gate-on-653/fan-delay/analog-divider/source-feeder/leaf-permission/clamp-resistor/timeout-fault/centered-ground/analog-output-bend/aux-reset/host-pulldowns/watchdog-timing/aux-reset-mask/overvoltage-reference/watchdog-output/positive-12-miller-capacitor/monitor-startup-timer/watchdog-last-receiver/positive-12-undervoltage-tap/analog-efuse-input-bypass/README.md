# Analog eFuse input bypass

E_C40, a 1 µF X7R capacitor on the analog 5 V input bank, now sits on the same face as E_U32. Its 2.55 mm supply trace connects to the eFuse input pin group. A 0.53 mm return trace reaches a ground via bonded to both inner ground layers. The two regions of ground copper beneath the supply trace connect to the ground planes through stitches 1.01 mm and 2.83 mm from the trace. The capacitor clears the closest same-face courtyard by 0.426 mm.

KiCad reopened the editable board with 229 open connections and preserved every previously connected pad group. Minimum clearance from the edited copper to other nets is 0.2304 mm. All 2,334 Excellon holes match the native PCB. Plotted via drill edges clear the mask and paste openings by at least 0.1050 mm. KiCad refilled all 542 zones and reloaded the board with the same physical pad groups. Full DRC returned 229 unconnected items, 2 other findings, 0 schematic differences and 0 ignored checks. [Refill](native-refill.json) · [DRC](full-drc.json) · [Ground reference after refill](refilled-return.json).

[Editable project](power_protection.kicad_pro) · [Parent](../README.md) · [Connectivity](candidate.json) · [Cut and reinsertion](cut.json) · [Placement](placement.json) · [Return path](design-return.json) · [Copper clearance](clearance.json) · [Plotted openings](openings.json) · [Drill export](drill-export.json)
