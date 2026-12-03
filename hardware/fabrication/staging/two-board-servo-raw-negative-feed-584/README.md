# Servo amplifier negative supply feed

P_U6 pin 4 and its local 100 nF bypass now connect to the negative converter output at P_L3 pin 2. Fourteen of the fifteen RAW_N22 pads share copper. P_C62 pin 1 remains open. The 0.40 mm branch uses the existing bypass via at the amplifier. The source tap has a dedicated ground via 0.99 mm away. [Layout](layout.json) · [Pad groups and branch resistance](servo-feed.json) · [Return paths](ground-corridor-0.json)

The 0.30 mm source drill leaves 0.90 mm of transverse copper in the 1.20 mm supply trace. Its ground clearance lies within the tap antipad. A two-dimensional sheet model at 20 °C estimates an added 0.1081 mΩ across this segment with 18 μm copper. The estimate excludes barrel conduction and temperature rise. Load and thermal qualification remain open. [Tap geometry and model](tap-copper.json)

KiCad reports 339 open connections and zero geometry or schematic-parity violations. Independent refill reproduced the saved copper. Removing the new supply via restored the previous RAW_N22 pad groups. The two existing ERC warnings concern the negative-source isolators. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Cut test](monitor-cut-0.json)
