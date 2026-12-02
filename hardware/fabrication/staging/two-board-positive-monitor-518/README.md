# Positive 19 V overvoltage status

The P19_OV_OK trace joins E_U36 pin 1 and E_U9 pin 2 to E_R60 pin 1 and E_R61 pin 2. All four pads are connected. The 78.79 mm route uses three through vias. [Connectivity](branch-connectivity.json) · [Routing](layout.json)

The adjacent ground planes cover all four trace sections outside the terminal clearances. The inner section clears the long parallel E28_ANA_FOLLOW trace by 0.98 mm until its final approach to the via. It runs parallel to PWR_RUN_AFTER_FAN for 3.82 mm at 0.373 mm edge clearance. The DC-input plane geometry and modeled resistance were unchanged. [Adjacent copper](adjacency.json) · [Ground coverage](trace-reference.json) · [DC-input comparison](dc-plane-comparison.json)

KiCad reports 445 open connections, zero geometry and schematic-parity violations, and two inherited ERC warnings. The saved copper fills reproduce. The minimum via-drill clearance to plotted mask and paste openings is 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
