# Fan supervisor timing capacitor

F_U2 pin 7 reaches timing capacitor F_C3 pin 1 on the opposite face. The two 0.21 mm traces span 3.83 mm in total and share one 0.60 mm via with a 0.30 mm drill. Both footprints retain their previous positions. KiCad reopened the board with 245 opens, down from 246, and preserved every other physical pad group. The edited copper clears foreign fixed copper by 0.225 mm. The via drill edge clears pad openings by at least 0.225 mm.

On the parent fill, the trace widths have continuous adjacent ground and the nearest plated ground via bonded to both reference planes is 3.14 mm from the signal via. The copper objects in the route report can be appended before the final parenthesis of the parent PCB to reproduce the new layout. [Parent board and patch](../aux-sense/README.md) · [Copper and pad groups](route.json) · [Clearances](clearance.json) · [Ground return](return-path.json)

Open the [editable 245-open KiCad project](power_protection.kicad_pro) to inspect the routed copper and capacitor placement. The board hash matches the native connectivity report.

KiCad refilled all 540 copper zones and reopened the saved board with 245 opens. Every physical pad group matched the board before refill. [Independent refill report](native-refill.json)

The full-board design-rule check on the refilled board found 245 opens, zero other violations, zero schematic differences and zero ignored checks. [Native DRC](full-drc.json)
