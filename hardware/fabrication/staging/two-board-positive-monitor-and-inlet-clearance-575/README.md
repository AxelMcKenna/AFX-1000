# Positive 19 V overvoltage status and DC input clearance

M_U1 pin 1 now reaches M_U9 pin 2 on P19_OV_OK. The 181.23 mm route uses In5 between short front-face connections. Ground covers the full trace outside its terminal antipads. The two signal vias are within 3 mm of a plated ground connection. [Layout](layout.json) · [Return path](ground-corridor-0.json) · [Cut test](monitor-cut-0.json)

Moving the ground via near M_U1 restores the DC input path on In2 and In3 from 1.17 mm to 2.44 mm across the same local measurement ports. The narrow In5 ground region keeps both plated connections. The vias are 4.02 mm apart and reach the same ground region on In1, In5 and In6. [Copper width and ground contacts](inlet-neck.json) · [Whole-sheet widths](global-widths.json)

KiCad reports 349 open connections and zero geometry or schematic parity violations. An independent refill reproduced the copper. Two existing ERC warnings remain on the negative-source isolators. Routing, loaded performance and manufacturing qualification remain open. [Design rules](drc.json) · [Electrical rules](erc.json) · [Connectivity](connectivity.json)
