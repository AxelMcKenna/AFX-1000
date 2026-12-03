# Negative 12 V overvoltage reference

E_U9 pin 11 now reaches the group containing E_R70 pin 2. The 52.36 mm route has three layer transitions. Continuous ground covers the traces outside the terminal clearances. Each via shares a reference region or has a bonded ground connection within 3 mm. Removing a segment restores the previous pad groups. [Layout](layout.json) · [Ground coverage and transfers](ground-corridor-0.json) · [Cut test](monitor-cut-0.json)

Across both mesh pitches the largest modeled change in terminal resistance was 0.00 µΩ. The sampled widths preserve all previous whole-plane terminal connections. [Local widths](all-local-widths.json) · [Whole-plane widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 312 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Electrical and manufacturing qualification remain open. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
