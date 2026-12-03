# 17 V output capacitor

The 22 µF capacitor P_C64 sits beside P_C66 on the front of the power board. A 1.78 mm long, 0.80 mm wide trace joins their positive lands on RAW_P17. The positive land also contacts existing rail copper. Removing only the new branch in a test copy leaves the rail connected. [Placement](component-placement.json) · [Rail cut test](monitor-cut-0.json)

A 2.39 mm long, 0.80 mm wide trace connects the capacitor ground to P_C71 pin 2. From that land an existing 1.35 mm long, 0.60 mm wide trace reaches the ground via. The via connects to the same continuous In1 copper region that runs underneath the supply branch. The nearest modeled component body is 0.270 mm away. [Return path](bulk-loop.json) · [Courtyard clearance](courtyard-proof.json)

KiCad reports 296 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
