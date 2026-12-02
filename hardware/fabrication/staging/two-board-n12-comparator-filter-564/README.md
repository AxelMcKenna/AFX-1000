# Negative 12 V undervoltage comparator filter

M_C14 and M_R41 now sit on the back of the power board. The distance from the capacitor pad to comparator M_U2 pin 8 falls from 121.01 mm to 23.86 mm. The nearest courtyard is 0.36 mm away. [Placement](component-placement.json) · [Courtyards](courtyard-proof.json) · [Pad distances](filter-environment.json)

The new 0.21 mm reference trace measures 23.19 mm. Its ground stitch is 1.35 mm from the signal via. Opening the signal via separates the comparator from the filter. Both filter ground pads reach regulator ground. One In6.Cu fill edge shifted by at most 5 µm outside the predicted drill clearance, affecting 0.000293 mm². The nearest existing non-ground copper on an adjacent layer is 0.22 mm from that area. [Fill edge measurement](fringe-review.json) [Layout](layout.json) · [Ground coverage](ground-corridor.json) · [Connectivity tests](filter-cut.json) · [Plane review](plane-review.json)

KiCad reproduced the saved fills and reported 365 open power-board connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Via clearances](openings.json)
