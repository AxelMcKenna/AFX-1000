# Analog eFuse input feeder

E_J10 pin 1 now connects to the analog eFuse bank at E_U13 pin 5. The feeder uses inner-layer copper and seven tracks inside the stud land. It includes the gate pull-down return and the parallel capacitor-ground connection. KiCad refilled the 36 zones in the input region and reopened the saved board with 197 open connections. Comparing named pad groups before and after shows exactly the intended stud-to-bank join after accounting for the small E_R100 position change. [Editable KiCad project](power_protection.kicad_pro) · [Connectivity](input-groups.json) · [Reversible source edit](input-feeder-source-delta.json)

All 2,416 drilled holes match the native board. The four solder mask and paste films have at least 0.105 mm of drill-edge clearance. Full-board DRC and the output-side eFuse impedance and current-sharing assessment remain open. The upstream monitor feeder also needs its documented ground-return correction. The separate monitor bypass migration is under review. [Assembly films](openings.json) · [Drills](drill-export.json) · [Inherited feeder review](../../refill-fields.json)

KiCad refilled all 603 zones on the 197-open board. The connected pad groups matched before refill, after refill and after reopening the saved layout. [Full-board connectivity check](native-refill.json)

Strict KiCad DRC on the fully refilled layout reports 197 unconnected items, 0 other violations, 0 schematic parity findings and 0 ignored checks. [DRC report](full-drc.json)
