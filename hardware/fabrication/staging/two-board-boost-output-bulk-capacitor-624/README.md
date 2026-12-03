# Boost output bulk capacitor

The 22 µF output capacitor P_C5 sits beside P_C6 on the back of the board. A 1.62 mm, 0.80 mm wide trace connects their positive lands. The positive land also overlaps the existing RAW_P22 trunk by 0.735 mm². Removing the new branch in a test copy leaves the capacitor connected through that trunk. [Placement](component-placement.json) · [Rail cut test](monitor-cut-0.json)

The ground land connects to an existing plated ground via through 0.97 mm of 0.80 mm copper. On In6, a 2.27 mm ground trace bonds that via to the ground region underneath the supply branch. The In6 Gerber contains a continuous 0.75 mm copper path along this connection. The nearest modeled body is 0.300 mm away. [Current return](bulk-loop.json) · [Inner-layer film](ground-link-film.json) · [Courtyard clearance](courtyard-proof.json)

KiCad reports 297 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. A separate refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
