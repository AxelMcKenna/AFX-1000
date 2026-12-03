# Qualified negative-rail output

N12_OUTPUT_QUALIFIED connects the pad groups containing N_U44 pin 11 and N_U48 pin 5. The In4.Cu ground provides the reference along the inner-layer portion. The 85.11 mm trace uses two 0.30 mm through drills. Their nearest ground connections are 2.99 mm and 2.54 mm away. The adjacent planes cover the route outside the terminal antipads. [Route](layout.json) · [Ground coverage](ground-corridor-0.json)

KiCad reports 331 open connections, zero geometry violations and zero schematic-parity violations. An independent refill reproduced the saved copper. Cutting the new trace restores the previous pad groups. All 230 auxiliary supply pads remain connected. Two existing ERC warnings concern the negative-source isolators. [Previous supply verification](../two-board-auxiliary-supply-and-fan-run-588/logic-loads.json) · [KiCad design checks](drc.json) · [Connectivity](connectivity.json) · [Trace cut](monitor-cut-0.json)
