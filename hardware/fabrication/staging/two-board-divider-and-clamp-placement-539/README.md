# Monitor divider and gate-clamp resistor placement

Each resistor now has a direct surface trace to its nearby circuit. The opposite terminal of each resistor remains open. Its distance to the nearest assigned pad on that net decreased in each case. [Pad groups](branch-connectivity.json) · [Placement measurements](component-placement.json)

| Resistor | Side | Connected pads | Trace length (mm) | Nearest modeled body clearance (mm) |
| --- | --- | --- | ---: | ---: |
| M_R99 | F.Cu | M_R99 pin 1 to M_R98:1 | 2.01 | 0.602 |
| M_R44 | B.Cu | M_R44 pin 1 to M_C34:1 | 1.48 | 0.352 |
| N_R7 | B.Cu | N_R7 pin 2 to N_U6:4 | 2.29 | 0.427 |

KiCad reproduced the copper fills and all named pad groups. The power board has 393 open connections, zero geometry or schematic-parity violations and two inherited isolated-reference ERC warnings. The adjacent ground planes cover all three traces, and the placements add no vias. [DRC](drc.json) · [ERC](erc.json) · [Ground coverage](trace-reference.json)

The assembly capture records both back-side placements, their height envelopes and clearance to the signal board. Supplier height tolerances and installed housing fit remain open. [Paired placement](placement.json)
