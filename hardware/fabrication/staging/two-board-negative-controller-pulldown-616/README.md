# Negative 19 V controller enable pulldown

N_R60 now connects N19_CONTROLLER_ON to PWR_N19_SOURCE through its 47 kΩ resistance. Its 5.37 mm enable trace reaches the controller through one via. The 3.63 mm source trace enters the existing back-layer rail pour and terminates at a through-via in the same copper region. The nearest modeled body is 0.41 mm away. [Placement](component-placement.json) · [Layout](layout.json) · [Via contact](source-branch.json) · [Pour contact](source-zones.json)

Removing the enable trace restores the previous pad groups. Cutting the source trace at the resistor pad isolates only N_R60 pin 2. The enable transition has a bonded ground via 1.89 mm away. Both routes retain ground coverage outside terminal antipads. The source pour retains its copper contacts in all four regions. [Enable cut](monitor-cut-0.json) · [Source cut](bias-supply-cut.json) · [Ground coverage](ground-corridor-0.json) · [Source pour](rail-pour.json)

KiCad reports 305 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Controller sequencing, housing fit and manufacturing qualification still require verification. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
