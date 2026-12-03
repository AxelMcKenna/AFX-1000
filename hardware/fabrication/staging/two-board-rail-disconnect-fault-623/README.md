# Rail-disconnect fault signal

A 12.45 mm trace on the back of the board connects the E28_FAULT copper at E_J9 pin 4 to E_U28 pin 5. Cutting this trace restores the previous pad groups. The new branch shares its In6 ground reference with the existing In5 trace at the fault signal via. The switching-conductor screen found no conductor within its 12 mm search distance. [Layout](layout.json) · [Fault-signal cut test](monitor-cut-0.json) · [Ground return](ground-corridor-0.json)

E28_NOT_RUN uses 3.15 mm of replacement copper on B.Cu and In5.Cu. Both sections reference In6 ground. The former via would connect only two In5 traces after rerouting. Moving the 0.60 mm via to the new layer transition keeps the drill count unchanged. Opening the replacement branch separates the same pads as opening the original branch. [Control-net cut test](donor-cut.json) · [Control-net return](ground-corridor-1.json) · [Existing via references](existing-reference.json)

KiCad reports 298 open connections, zero geometry or schematic-parity violations and two existing ERC warnings. An independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Supply-plane width checks](all-supply-widths.json) · [Mask and paste](openings.json)
