# Positive and negative 19 V undervoltage monitor routing

M_R15 pin 2 now reaches M_C6 pin 1 on the negative-rail undervoltage reference. The positive-rail undervoltage sense connects M_R1 pin 2 to M_C1 pin 1. The 0.26 mm traces measure 43.38 mm and 41.96 mm respectively. The reference changes layers once and the sense line twice. The three vias use 0.65 mm lands and 0.30 mm drills. [Pad connectivity](branch-connectivity.json) · [Layout](layout.json)

Ground covers the routes outside their terminal clearances. The nearest ground vias connecting the reference layers are within 5.02 mm of all three signal vias. The longest near-parallel run beside the NBIAS_R_INV trace is 3.10 mm with 0.456 mm edge clearance. Both DC-input planes remain contiguous. Across 253 port pairs on each plane and two mesh pitches, the modeled resistance change was at most 51.78 µΩ (0.095%). At a 4 A test current, this would change the modeled drop by at most 0.21 mV. [Ground reference](trace-reference.json) · [DC-input comparison](dc-plane-comparison.json)

KiCad reports 456 open connections, zero geometry and schematic-parity violations, and two inherited isolated-reference ERC warnings. The saved zone fills reproduce. All through-via drills clear the plotted mask and paste openings by at least 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement check](placement.json)
