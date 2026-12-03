# 12 V regulator input capacitor

The 10 µF capacitor P_C41 is on the back of the board beside P_C65 at the input of regulator P_U8. A 4.07 mm long, 0.80 mm wide RAW_P17 trace connects their positive lands. Removing this branch in a test copy reproduces the parent rail connectivity. [Placement](component-placement.json) · [Rail cut test](monitor-cut-0.json)

A 0.82 mm long, 0.80 mm wide trace connects P_C41 to a 0.30 mm ground drill. The via bonds to both inner ground planes. On In6 the same ground region covers the entire width of the supply trace. P_C41 is rotated 45°. Its rotated envelope clears the nearest modeled body by 0.695 mm and contains the entire native KiCad courtyard. The maximum boundary offset is 0.007 mm. The axis-aligned bounding box overlaps P_C70. The placement record includes the four corners for mechanical checks that account for rotation. [Return path](bulk-loop.json) · [Courtyard clearance](courtyard-proof.json)

KiCad reports 295 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
