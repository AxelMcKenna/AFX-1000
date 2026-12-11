# Analog 5 V rail preload

P_R245, the 2.21 kΩ rail preload, sits beside the regulated 5 V source. A 2.33 mm trace reaches the existing supply via. A 1.17 mm ground trace reaches a via bonded to both inner ground layers. The ground plane backs the supply trace up to the destination via’s clearance opening. P_C15 retains its original ground via at the former preload site through a direct connection.

KiCad reopened the board with 227 open connections. Removing and restoring the preload supply trace reproduces the parent and candidate pad groups respectively. The closest modeled component body clears P_R245 by 1.02 mm and its nearest same-side courtyard clears by 1.03 mm. The supply escape clears other nets by at least 0.3134 mm across all changed copper. All 2,340 Excellon holes match the native PCB. The minimum plotted clearance from via drill edges to mask and paste openings is 0.1050 mm.

This is a routing milestone. Full-board refill, design-rule and manufacturing sign-off are pending.

[Editable project](power_protection.kicad_pro) · [Parent](../README.md) · [Connectivity](candidate.json) · [Cut and reinsertion](cut.json) · [Placement](placement.json) · [Return path](design-return.json) · [Copper clearance](clearance.json) · [Plotted openings](openings.json) · [Drill export](drill-export.json)
