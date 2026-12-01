# Negative-rail monitor filter placement

M_C7 now connects to M_R19 on the front layer through 1.55 mm of copper, completing the −19 V overvoltage sense net through comparator M_U1. M_C24 connects to M_R70 through 1.27 mm of front-layer copper. Its right-bias reference net still has one open connection. Both capacitors have local ground returns. These four connections use zero new vias. [Pad connectivity](branch-connectivity.json) · [Land contacts](filter-lands.json) · [Routing](layout.json)

The moved capacitors clear the modeled bodies and connector tails. M_C7 and M_C24 clear the nearest mounting-hole edges by 25.41 mm and 21.26 mm respectively. The four lands and both signal traces have continuous ground coverage on In1.Cu. The DC input sheet model compares 253 port pairs on each sheet at two mesh pitches. The largest resistance change was 0.00 µΩ. [Placement](component-placement.json) · [Ground coverage](trace-reference.json) · [DC-input model](dc-plane-comparison.json)

KiCad reports 449 opens, zero geometry or schematic-parity violations, and two inherited isolated-reference ERC warnings. The saved fills reproduce. All plotted mask and paste openings clear every via drill by at least 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired board check](placement.json)
