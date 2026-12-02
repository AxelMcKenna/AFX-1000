# 28 V rail fault logic

E_U27 pin 13 now connects to N_R22 pin 1 on PWR_E28_NOT_FAULT. Cutting any one of the three signal vias separates the two previously separate pad groups. The 0.21 mm route measures 173.81 mm. [Layout](layout.json) · [Connectivity test](status-cut.json)

The ground contacts for the three layer changes are 0.85, 1.37, 0.92 mm from the signal vias. The adjacent ground regions cover the trace sections outside their own terminal clearances. The nearest switching or clock conductor is 4.93 mm away. [Ground coverage](ground-corridor.json) · [Switching conductors](switching-adjacency.json) · [Plane review](plane-review.json)

KiCad reproduced the saved fills and reported 367 open power-board connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Via clearances](openings.json)
