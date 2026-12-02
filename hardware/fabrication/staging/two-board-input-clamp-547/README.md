# Module input reverse clamp

P_D103 pin 1 reaches the module-feed plane on In2.Cu through a 9.81 mm long, 1.20 mm wide trace on the back of the board. A 0.85 mm wide branch connects two 0.65 mm vias with 0.30 mm drills. Removing either via in a copy of the layout preserves the connection to P_C103 pin 1. Removing both opens that connection. P_D103 pin 2 retains its analog ground connection in all four cases. [Route geometry](layout.json) · [Via removal checks](clamp-cut.json)

The adjacent In6.Cu ground covers the trace outside the two via clearances. A dedicated ground via connects In6.Cu to In1.Cu. It sits 2.86 mm from one feed via and 3.50 mm from the other. The existing supply pours retain their copper area. [Route reference](trace-reference.json) · [Plane comparison](plane-review.json) · [Ground via contact](local-return.json) · [Ground connections](plane-bonds.json)

KiCad reproduced the saved fills and verified one new pad-group join. The power board has 383 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. The placement matches the assembly capture. Reverse-fault current and temperature still require electrical qualification. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Mask and paste](openings.json)
