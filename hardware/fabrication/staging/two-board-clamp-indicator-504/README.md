# Negative startup clamp indicator routing

All four pads on N12_CLAMP_LED_MID now share one copper connection. A 0.30 mm trace runs 112.25 mm on In5.Cu between the existing through-hole terminals of N_U11 and N_U12. Each terminal already connects to its local resistor. Adjacent In6.Cu ground covers the route between terminal clearances. The nearest other-net trace is NF_NO_FAULT at 0.210 mm edge to edge. [Pad groups](branch-connectivity.json) · [Trace and clearance measurements](trace-reference.json)

The added trace removes 5.36 mm² from the secondary In5.Cu ground pour. Both original ground regions retain continuity. The plane comparison finds no lost ground reference underneath retained traces, and the four DC-input mesh comparisons retain their original port resistances. [Ground review](plane-review.json) · [DC-input models](dc-plane-comparison.json)

KiCad reports 469 open connections, zero geometry or schematic parity violations, and two inherited isolated-reference ERC warnings. The board still requires routing, operating checks and manufacturing qualification. [Connectivity and refill](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Assembly placement](placement.json)

## Negative 19 V shunt feed

The reported connectivity on PWR_N19_SOURCE includes the 0.44 mm controller-reference trace at the element-facing edge of N_R69 pin 1. Removing its first segment in an in-memory copy of this layout isolates that shunt pad from the return pads of ramp capacitors N_C26 and N_C27. The source connector P_J2 pin 3 is already separate. A connector-to-capacitor trace alone would therefore leave the controller-reference trace as the only route to the shunt terminal. The independent load feed at the outer edge of the shunt remains open. [KiCad pad groups before and after the cut](n19-force-path.json) · [Controller-reference layout](../two-board-controller-reference-501/layout.json)
