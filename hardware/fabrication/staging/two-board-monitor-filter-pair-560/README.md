# Regulated 5 V undervoltage reference filter

M_R77 and M_C26 share the back of the board with M_R76 beside comparator M_U4. The pad-to-pad distance from M_C26 to the comparator input decreases from 79.78 mm to 13.67 mm. All four pads assigned to the reference net are connected. Cutting the new signal trace leaves the capacitor and resistor connected to each other and separates them from the comparator. Both ground pads connect to the regulator ground. [Layout](layout.json) · [Connectivity test](filter-cut.json) · [Pad distances and switching clearance](filter-environment.json)

An In6.Cu ground extension under the filter connects to an existing ground via. The nearest measured body clearance is 0.35 mm, and the nearest board edge is 1.20 mm away. [Ground coverage](reference.json) · [Component placement](component-placement.json) · [Courtyard and hole clearances](courtyard-proof.json) · [Plane comparison](plane-review.json)

KiCad reproduced the saved fills and reported 369 open power-board connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Via clearances](openings.json)
