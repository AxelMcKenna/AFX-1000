# Negative 19 V hot-swap controller bias

A 46.57 mm long, 0.45 mm wide N19_VIN trace connects N_R57 to the input network of the LTC4261 controller N_U18. The two series bias resistors N_R56 and N_R57 are 402 Ω each. At 20 °C, assuming 18 µm copper, the new track adds 0.099 Ω before via and joint resistance. Opening it in a test copy restores the previous two pad groups. [Layout](layout.json) · [Trace estimate](bias-trace.json) · [Cut test](monitor-cut-0.json)

Three 0.30 mm drills connect the front, In5 and In2 sections. In6 backs the In5 section, and In1 backs the front and In2 sections. The nearest ground transfers at the two changes of reference lie within 2.79 mm. The closest screened switching conductor on the route layers or either neighboring layer is 2.24 mm away. [Return path](ground-corridor-0.json) · [Switching clearance](switching-clearance.json)

The via clearances remove 1.58 mm² from the back-layer N19 source pour. Both copper regions retain all their terminals. Across 64 terminal pairs, the largest modeled change in sheet resistance is 0.052 mΩ or less on both meshes, assuming 18 µm copper. [Source-plane comparison](affected-sheet-resistance.json)

KiCad reports 291 open connections, zero geometry and schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
