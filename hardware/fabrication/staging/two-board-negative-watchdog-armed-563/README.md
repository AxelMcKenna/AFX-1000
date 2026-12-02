# Negative 12 V watchdog arm signal

N_R9 pin 2 now connects to N_U9 pin 8 on N12_WD_ARMED. Cutting any one of the two signal vias separates the two previously separate pad groups. The 0.21 mm route measures 182.84 mm. [Layout](layout.json) · [Connectivity test](status-cut.json)

The ground contacts for the two layer changes are 0.98, 0.92 mm from the signal vias. The adjacent ground regions cover the trace sections outside their own terminal clearances. The nearest switching or clock conductor is 5.91 mm away. [Ground coverage](ground-corridor.json) · [Switching conductors](switching-adjacency.json) · [Plane review](plane-review.json)

KiCad reproduced the saved fills and reported 366 open power-board connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Via clearances](openings.json)
