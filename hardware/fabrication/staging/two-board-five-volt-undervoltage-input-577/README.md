# Regulated 5 V undervoltage comparator input

M_U4 pin 5 now reaches the M_R78 pin 2 group on V5_REG_UV_SENSE. A 27.58 mm trace uses In5 between short front-layer connections and adds two signal vias. One new ground via provides the return path at the M_U4 transition. [Layout](layout.json) · [Ground coverage and transitions](ground-corridor-0.json) · [Cut test](monitor-cut-0.json)

The DC input and 5 V source pours retain the local and whole-board paths at the sampled copper widths. KiCad reports 347 open connections and zero geometry or schematic parity violations. Independent refill reproduced the copper. The two existing ERC warnings concern the negative-source isolators. Loaded performance and manufacturing qualification remain open. [Copper widths](all-supply-widths.json) · [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
