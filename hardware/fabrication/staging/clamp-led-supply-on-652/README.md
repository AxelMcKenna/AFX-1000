# Negative startup clamp LED supply

The shared clamp supply now reaches N_R4 pin 1 from the group containing N_U57 pin 6, N_C98 pin 1, N_R97 pin 1 and N_R11 pin 1. KiCad confirmed that this joins two physical groups and preserves every other pad group on revision 652, taking the layout from 267 opens to 266. The copper objects in the route file append immediately before the closing parenthesis of the parent board. File hashes identify both versions. [Exact edit and connectivity](route.json) · [Parent board](../two-board-disconnect-translator-inputs-652/power_protection.kicad_pcb)

The 140.56 mm branch uses 0.32 mm copper and six 0.60 mm vias with 0.30 mm drills. The smallest interior bend measures 138.3°. The minimum clearance to fixed copper is 0.210 mm across all eight layers. The minimum distance between a new drill edge and an existing pad opening is 0.381 mm. [Clearance measurements](clearance.json)

At 85 °C, 35 µm copper and 25 µm via plating, the estimated trace resistance is 0.272 Ω. Six full 1.6 mm barrel traversals bring the estimate to 0.280 Ω, corresponding to 2.80 mV at 10 mA. This is a branch estimate at an illustrative current. Final rail loading, copper refill, reference coverage and board-wide design-rule checks remain open.

Removing the source escape or the final transfer via in separate copies restores all original physical pad groups and 267 opens. [Independent cut checks](cuts.json)
