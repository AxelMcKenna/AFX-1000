# Fan-controller programming reset

F_J5 pin 5 now connects to the controller reset input at F_U1 pin 4. The 23.35 mm route uses F.Cu and In5.Cu. The adjacent programming-data route retains its endpoints and measures 22.56 mm. Both paths have continuous ground coverage outside their terminal antipads. A shared ground via bonds their two reference layers. Its distance from the data and reset transitions is 2.13 mm and 2.92 mm, respectively. [Layout](layout.json) · [Data return](ground-corridor-0.json) · [Reset return](ground-corridor-1.json) · [Crystal spacing](oscillator-spacing.json)

Opening the reset trace restores its original pad groups. KiCad reports 324 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [Cut test](monitor-cut-1.json) · [DRC](drc.json) · [Connectivity](connectivity.json)
