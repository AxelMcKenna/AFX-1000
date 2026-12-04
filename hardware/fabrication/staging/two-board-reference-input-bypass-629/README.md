# Voltage reference input bypass

P_C253, the 1 µF input capacitor, sits on the back of the board beside the ADR4550 voltage reference P_U21. Its positive land connects to VIN pin 2 through 0.63 mm of 0.40 mm back copper, a 0.30 mm drill and 2.18 mm of 0.50 mm front copper. The capacitor ground trace runs 0.56 mm to a via bonded to In1 and In6. The centers of the supply and ground vias are 1.33 mm apart. A local In1 ground fill covers the front trace near pin 2. [Bypass loop](bypass-loop.json) · [Ground continuity](ground-corridor-0.json) · [Plotted copper](fabrication-copper.json)

The nearest modeled component body clears P_C253 by 0.314 mm. Opening the new supply trace restores the two previous pad groups. The switching-conductor screen found no conductor within its 12 mm search distance. [Placement](component-placement.json) · [Courtyard clearance](courtyard-proof.json) · [Cut test](monitor-cut-0.json)

KiCad reports 292 open connections, zero geometry and schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [Connectivity](connectivity.json) · [DRC](drc.json) · [Mask and paste](openings.json)
