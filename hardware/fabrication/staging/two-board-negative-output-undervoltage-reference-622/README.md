# Negative 19 V output undervoltage reference

A 2.74 mm, 0.22 mm front-layer trace connects comparator N_U15 pin 4 to the N_R26 and N_R27 divider. Removing this trace restores the previous two pad groups. The closest screened switching conductor on the route layers or either neighboring layer is 2.38 mm away. [Layout](layout.json) · [Comparator cut test](monitor-cut-0.json) · [Switching clearances](switching-clearance.json)

The watchdog signal leaves the front layer through its existing via beside N_U35. Its replacement branch uses 15.35 mm of 0.20 mm copper and one additional 0.60 mm via with a 0.30 mm drill. Both sections reference In1 ground. Removing the replacement branch separates the same watchdog pads as removing the former branch. [Watchdog cut test](donor-cut.json) · [Watchdog return](ground-corridor-1.json) · [Comparator return](ground-corridor-0.json)

KiCad reports 299 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Supply-plane width checks](all-supply-widths.json) · [Mask and paste](openings.json)
