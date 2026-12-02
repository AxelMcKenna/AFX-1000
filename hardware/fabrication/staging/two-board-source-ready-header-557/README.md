# Source-ready indication at the power header

P_R316 pin 2 connects to P_J22 pin 1 through 130.84 mm of 0.26 mm copper. The signal travels on In5.Cu and B.Cu. Removing its single new via separates P_R316 from the header. [Route](layout.json) · [Via removal test](bias-cut.json)

Both sections use the same In6.Cu ground reference. A 1.20 mm long, 0.60 mm wide ground track joins two adjacent pours directly beneath the signal. The new via creates a local plane clearance at its own terminal track. [Terminal clearance review](terminal-reference.json) A plated ground connection sits 1.93 mm from the signal via. [Ground coverage](ground-corridor.json) · [Plane comparison](plane-review.json)

KiCad reproduced the saved fills. The power board has 372 open connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Plotted mask and paste](openings.json)
