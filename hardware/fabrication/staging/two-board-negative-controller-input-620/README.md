# Negative 12 V controller supply input

N_R74 now feeds the N_U23 controller input and its local bypass capacitor N_C33. All five N12_VIN pads share one connection. Removing a segment in the new branch separates the resistor network from the controller and leaves the capacitor connected to N_U23 pin 21. [Route geometry](layout.json) · [Cut test](monitor-cut-0.json)

The 63.04 mm path uses 0.22 mm copper on In2.Cu, 0.65 mm on B.Cu and 0.80 mm on In3.Cu. The two new vias have plated ground connections between their respective reference layers 2.85 mm and 2.62 mm away. Ground covers all three trace sections outside the terminal antipads. The closest screened switching conductor on the route layers or either neighboring layer is 1.16 mm away. [Ground return](ground-corridor-0.json) · [Switching clearances](switching-clearance.json) · [Supply plane widths](all-supply-widths.json)

KiCad reports 301 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. A separate refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
