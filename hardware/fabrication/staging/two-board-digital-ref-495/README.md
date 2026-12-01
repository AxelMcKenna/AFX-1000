# Digital 5 V overvoltage reference

The 0.26 mm 5V_DIG_OV_REF trace connects the digital rail overvoltage reference pad groups. KiCad confirms the connection and reproduces the saved zone fill. [Native connectivity](connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| 5V_DIG_OV_REF | E_R81:2 to E_R80:2 | 28.25 mm |

Ground covers the trace outside its via antipads. Three signal vias serve the layer transitions. The maximum spacing from a signal via to a ground via where the reference changes is 1.92 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

On In1.Cu, refill removed 0.000184 mm² at an existing ground edge. The three local copper regions stayed connected as before, with the closest ground land 0.778 mm away and the closest signal copper using this plane 0.978 mm away. [Ground edge measurements](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 0.00 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 488 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
