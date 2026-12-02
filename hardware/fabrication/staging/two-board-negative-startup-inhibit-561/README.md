# Negative 12 V startup inhibit

N_U39 pin 2 now connects to N_U47 pin 8 on N12_NOT_SAFE. Cutting any one of the three signal vias separates the two logic pins. The 0.21 mm route measures 126.10 mm. [Layout](layout.json) · [Connectivity test](status-cut.json)

The ground contacts for the three layer changes are 2.23, 0.92, 1.14 mm from the signal vias. The adjacent ground regions cover the trace sections outside their own terminal clearances. On In3.Cu the minimum edge spacing to PWR_N19_BANK_GATE is 0.36 mm and 1.52 mm of the inhibit route is within 0.5 mm of that gate net. [Ground coverage](ground-corridor.json) · [Switching conductors](switching-adjacency.json) · [Plane review](plane-review.json)

KiCad reproduced the saved fills and reported 368 open power-board connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Via clearances](openings.json)
