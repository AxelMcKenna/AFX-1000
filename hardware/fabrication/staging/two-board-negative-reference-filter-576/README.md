# Negative reference filter

A 66.49 mm trace on In5 connects the P_C33 film capacitor and P_R19 to the two P_U6 non-inverting inputs on NREF_FILTER. The route uses existing terminals and adds no vias. In6 provides a connected ground reference along the trace outside its terminal clearances. The nearest checked switching copper on In4, In5 and In6 is 4.08 mm away. [Route geometry](layout.json) · [Ground coverage](ground-corridor-0.json) · [Switching copper](switching-clearance.json)

Removing one segment restores the previous pad groups. KiCad reports 348 open connections, zero geometry or schematic parity violations and the two existing negative-source isolator ERC warnings. The saved copper passes the independent refill check. Analog performance and manufacturing qualification remain open. [Cut test](monitor-cut-0.json) · [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
