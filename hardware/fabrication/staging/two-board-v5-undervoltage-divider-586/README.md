# 5 V undervoltage sense divider

M_R74 pin 2 now connects to the 5 V undervoltage comparator sense node over a 0.59 mm bottom-layer trace. The trace uses the existing sense via and its In6 reference plane. Pin 1 still needs its connection to M_R73. [Layout](layout.json) · [Return path](ground-corridor-0.json)

The closest component body clears M_R74 by 0.270 mm and the nearest courtyard clears it by 0.280 mm. [Placement](component-placement.json) · [Courtyard check](courtyard-proof.json)

KiCad reports 337 open connections, zero geometry violations and zero schematic-parity violations. An independent refill reproduced the saved copper. Removing the new trace restores the previous pad groups. The two existing ERC warnings concern the negative-source isolators. [Connectivity](connectivity.json) · [DRC](drc.json) · [Trace cut](monitor-cut-0.json)
