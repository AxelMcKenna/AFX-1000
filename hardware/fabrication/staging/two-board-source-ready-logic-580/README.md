# Power-source ready signal

The E_J9 pin 2 group connects to the E_U28 pin 11 group on PWR_P03_SOURCES_READY. The 6.67 mm route uses In3 between two back-layer connections. Both signal vias have a plated ground connection within 3 mm. The adjacent ground copper covers the added trace outside the two terminal antipads. The first antipad also interrupts the reference under up to 0.97 mm of the existing source-ready tracks, with a ground connection 0.82 mm away. The second clips the edge of E_U28 pin 11, which retains over 96% ground coverage. [Terminal copper](terminal-metal.json) [Layout](layout.json) · [Ground coverage](ground-corridor-0.json) · [Cut test](monitor-cut-0.json)

KiCad reports 343 open connections and zero geometry or schematic-parity violations. An independent refill reproduced the saved board copper. The two existing ERC warnings concern the negative-source isolators. [DRC](drc.json) · [ERC](erc.json) · [Connectivity](connectivity.json)
