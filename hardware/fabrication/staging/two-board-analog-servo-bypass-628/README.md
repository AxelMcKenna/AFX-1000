# Analog supply controller bypass

The 100 nF capacitor P_C255 sits beside the OPA2192 controller P_U24 on F.Cu. A 3.02 mm trace connects the capacitor to supply pin 8. Its ground land has a 0.51 mm trace to a 0.30 mm drill. The new drill passes through an In2 supply pour. A two-grid sheet-resistance estimate compares its plated contacts before and after the change. [Supply pour resistance](module-resistance.json)

Both traces are 0.30 mm wide and have continuous ground copper beneath them on In1. The same refilled ground region connects the capacitor via to the return from pin 4. [Placement](component-placement.json) · [Return path](servo-return.json) · [Supply and ground traces](bulk-loop.json)

The nearest modeled component body is 0.225 mm away. The switching-conductor screen found no conductor within its 12 mm search distance. The positive land also contacts existing rail copper. Removing only the new branch in a test copy leaves the rail connected. [Courtyard clearance](courtyard-proof.json) · [Cut test](monitor-cut-0.json)

KiCad reports 293 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
