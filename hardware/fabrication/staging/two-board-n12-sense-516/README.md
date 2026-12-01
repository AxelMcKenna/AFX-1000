# Negative 12 V overvoltage sense

Comparator E_U9 pin 10 now reaches capacitor E_C28 pin 1 and resistor E_R55 pin 2 through a 37.67 mm branch with two vias. The branch preserves the capacitor’s local connection to its divider. Two further connections remain open on PWR_N12_OV_SENSE. [Connected pads](branch-connectivity.json) · [Routing](layout.json)

All three trace sections have ground coverage outside the terminal via clearances. The inner segment runs parallel to PWR_PROTECT_REF for 5.27 mm at 0.492 mm edge clearance. The return via connecting In1.Cu and In6.Cu is 2.10 mm from the signal transition. Both DC-input sheets retained their copper geometry and modeled resistance at both mesh pitches. [Ground coverage](trace-reference.json) · [Adjacent copper](adjacency.json) · [DC-input comparison](dc-plane-comparison.json)

KiCad reports 448 open connections, zero geometry or schematic-parity violations, and two inherited isolated-reference ERC warnings. The saved zone fills reproduce. All through-via drills clear the plotted mask and paste openings by at least 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired board check](placement.json)
