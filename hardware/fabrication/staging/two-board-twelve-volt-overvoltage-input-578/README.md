# 12 V overvoltage comparator input

The M_C11 pin 1 group reaches M_U2 pin 6 on P12_OV_SENSE. The 43.63 mm route crosses In5 between front-layer connections with a plated ground stitch near each signal via. The two DC input planes and the 5 V source plane retain all previously connected port pairs at each measured width from 0.5 mm to 8 mm. [Ground region comparison](native-ground-topology.json) · [Local inner-layer Gerber comparison](local-ground-film.json) · [Route geometry](layout.json) · [Ground coverage](ground-corridor-0.json) · [Supply plane widths](all-supply-widths.json)

KiCad reports 346 open connections, zero geometry or schematic parity violations and two existing negative-source isolator ERC warnings. Independent refill reproduced the saved copper. Removing one signal via restores the previous pad groups. Loaded performance and manufacturing qualification remain open. [Cut test](monitor-cut-0.json) · [DRC](drc.json) · [ERC](erc.json)
