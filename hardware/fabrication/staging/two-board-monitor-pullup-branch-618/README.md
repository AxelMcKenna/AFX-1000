# Rail monitor 3.3 V pull-up branch

M_R30, M_R50, M_R87 and M_R94 now share a 3.3 V branch. All four pull-ups are 10 kΩ ±1%. This branch still needs a connection to the main V3V3_IO group. The 23.38 mm route uses 0.50 mm traces on In5.Cu and F.Cu with one plated via. At 3.3 V, four 9.9 kΩ pull-ups draw at most 1.34 mA in total when their outputs are low. Opening the added link restores the original two groups. [Trace geometry](layout.json) · [Cut test](monitor-cut-0.json)

Ground covers the new traces outside terminal antipads. The ground connection between their reference planes is 0.85 mm from the signal via. The closest screened switching conductor on the route layers or either neighboring layer is 6.12 mm away. The input-plane edge changes beyond the 5 mm review area lie within 5 µm of the refilled edge, the project’s polygon approximation tolerance. [Plane edge measurements](plane-edge-changes.json) · [Ground return](ground-corridor-0.json) · [Supply plane widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 303 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. A separate refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
