# Left bias-rail overvoltage filtering

M_C19 and M_C20 now sit on the back of the power board near comparator M_U3. A 6.54 mm, 0.26 mm trace connects M_C19 pin 1 to the overvoltage sense input through one 0.65 mm via with a 0.30 mm drill. The sense net still needs its connection to M_R56. M_C20 pin 1 lands directly on existing reference copper, completing the overvoltage reference net. Both capacitors have local ground returns. [Pad connectivity](branch-connectivity.json) · [Land contacts](filter-lands.json) · [Routing](layout.json)

The updated component envelopes clear the other modeled bodies, connector tails and mounting holes. Their nearest mounting-hole edges are 9.81 mm and 14.41 mm away. Both capacitor lands and the new sense trace have ground reference outside the via clearance. The DC-input sheets remain contiguous. Across 253 port pairs on each sheet at both mesh pitches, the modeled resistance changed by at most 31.32 µΩ (0.055%). [Placement](component-placement.json) · [Ground coverage](trace-reference.json) · [DC-input model](dc-plane-comparison.json)

KiCad reports 451 open connections, zero geometry or schematic-parity violations and two inherited isolated-reference ERC warnings. The saved fills reproduce. All plotted mask and paste openings clear the via drills by at least 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired board check](placement.json)
