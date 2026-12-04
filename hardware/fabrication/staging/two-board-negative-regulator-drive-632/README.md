# Negative 19 V regulator drive

The 57.91 mm, 0.22 mm drive trace connects the P_U6 pin 1 and P_C49 compensation node to P_R37 pin 1. The back-layer trace branches at a plated via on its original centerline. Removing a segment of the new route restores the two original pad groups. [Layout](layout.json) · [Cut test](monitor-cut-0.json)

Two 0.30 mm drills connect the back layer to In2. In6 provides the back-layer ground reference and In1 backs the In2 section. Ground transfers lie within 2.16 mm of the signal vias. The closest screened switching conductor on the route layers or either neighboring layer is 10.34 mm away. [Return paths](ground-corridor-0.json) · [Switching clearance](switching-clearance.json)

KiCad reports 289 open connections, zero geometry and schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
