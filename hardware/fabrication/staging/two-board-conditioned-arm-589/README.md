# Negative-rail conditioned arm signal

The N12_ARM_CONDITIONED connection joins N_J1 pin 24 to the group containing N_U30 pin 4. The In4.Cu ground extends to the existing ground via near the first transition. The 75.81 mm trace uses two 0.30 mm through drills. Their nearest ground connections are 2.95 mm and 2.72 mm away. The adjacent planes cover the route outside the terminal antipads. [Route](layout.json) · [Ground coverage](ground-corridor-0.json)

KiCad reports 332 open connections, zero geometry violations and zero schematic-parity violations. An independent refill reproduced the saved copper. Cutting the new trace restores the previous pad groups. All 230 auxiliary supply pads remain connected. Two existing ERC warnings concern the negative-source isolators. [Previous supply verification](../two-board-auxiliary-supply-and-fan-run-588/logic-loads.json) [KiCad design checks](drc.json) · [Connectivity](connectivity.json) · [Trace cut](monitor-cut-0.json)
