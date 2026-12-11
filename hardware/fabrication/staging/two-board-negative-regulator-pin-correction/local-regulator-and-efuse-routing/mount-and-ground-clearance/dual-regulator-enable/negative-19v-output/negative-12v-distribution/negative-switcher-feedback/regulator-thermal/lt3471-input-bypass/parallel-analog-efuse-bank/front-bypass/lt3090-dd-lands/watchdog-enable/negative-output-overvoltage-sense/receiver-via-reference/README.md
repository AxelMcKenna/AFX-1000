# Receiver via and watchdog return

The comparator-end via moves 0.074 mm. Two traces follow the via to its new center. The −19 V overvoltage input retains the same 207-connection pad groups. Removing this via still restores every original 208-stage group. The measured loss of reference along the edges of two adjacent watchdog conductors falls from 0.002043 to 0.000249 mm² per segment relative to the 208 board. Their centerlines remain fully backed. The remaining edge difference lies 0.50–0.52 mm from the center of their existing transition via. The complete comparator signal width now has adjacent copper outside the via antipads. [Editable project](power_protection.kicad_pro) · [Pad groups and cut](native.json) · [Native geometry](ledger.json) · [Three-object adjustment](incremental.json)

Local changed fixed copper clears foreign copper by at least 0.209 mm. The closest changed drill edge is 0.165 mm from a component mask or stencil opening. The global minimum hole-edge gap to mask or stencil openings measures 0.12000 mm on the front and 0.10500 mm on the back.  The new comparator route has complete adjacent ground outside its signal terminals. [Reference fields](selective-reference.json) · [Fixed copper](clearance.json) · [Plotted openings](openings.json) · [Excellon comparison](drill-export.json)

[Negative 19 V undervoltage sense](undervoltage-sense/README.md) records the next verified comparator geometry.

## Complete native refill

KiCad reopened the fully refilled board with 207 remaining connections and the same physical pad groups. DRC records 0 geometry findings and zero schematic-parity mismatches. The parent comparison found no new geometry findings. The previously measured narrow reference edges remain documented in the field comparison. [Refill identity](refill.json) · [Refilled copper](native-refill.patch.gz) · [Full DRC](full-drc.json) · [Refilled references](full-reference.json)
