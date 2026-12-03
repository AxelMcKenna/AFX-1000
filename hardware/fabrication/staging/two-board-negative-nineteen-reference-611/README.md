# Negative 19 V overvoltage reference

E_R62 pin 2 now reaches the comparator reference group containing E_R63 pin 2 and E_U9 pin 7. The 100.02 mm route has five layer transitions. Continuous ground covers the traces outside the terminal clearances. Each via shares a reference region or has a bonded ground connection within 3 mm. The closest screened switching conductor on the route layers or either neighboring layer is 5.36 mm away. Comparator noise margin and trip timing under load still require measurement. Removing a segment restores the previous pad groups. [Layout](layout.json) · [Switching clearance](switching-clearance.json) · [Ground coverage and transfers](ground-corridor-0.json) · [Cut test](monitor-cut-0.json)

Across both mesh pitches the largest modeled change in terminal resistance was 0.00 µΩ. The sampled widths preserve all previous whole-plane terminal connections. [Local widths](all-local-widths.json) · [Whole-plane widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 310 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Electrical and manufacturing qualification remain open. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
