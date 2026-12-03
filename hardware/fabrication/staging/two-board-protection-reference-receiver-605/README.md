# Protection reference at the rail-disconnect receiver

A 11.55 mm, 0.25 mm wide back-layer trace joins the protection-reference groups containing E_U18 pin 4 and E_C26 pin 1. In6.Cu supplies continuous ground beneath the trace. Removing one reference segment restores the previous pad groups. [Routing](layout.json) · [Cut test](monitor-cut-0.json) · [Reference coverage](ground-corridor-0.json)

The adjacent ANA_SOURCE_OK status trace takes a 21.98 mm path with two layer changes. Each signal via has a bonded ground return within 2.87 mm. [Ground transfers](ground-corridor-1.json) · [Switching clearances](switching-clearance.json) · [Mask and paste inspection](openings.json)

KiCad reports 316 open connections, zero geometry violations, zero schematic-parity issues, and two existing ERC warnings. [DRC](drc.json) · [Connectivity and refill](connectivity.json) · [Supply-plane comparison](dc-plane-comparison.json)
