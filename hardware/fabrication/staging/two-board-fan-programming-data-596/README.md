# Fan-controller programming data

F_J5 pin 4 now connects to F_U1 pin 7 on the programming-data net. The added route measures 21.61 mm across F.Cu and In5.Cu. Its reference planes are connected by a ground via 2.05 mm from the signal via. Each trace section has a continuous ground return outside its terminal antipads. [Routing](layout.json) · [Ground return](ground-corridor-0.json)

Removing one segment restores the original programming-data pad groups. KiCad reports 325 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [Cut test](monitor-cut-0.json) · [DRC](drc.json) · [Connectivity and refill](connectivity.json)
