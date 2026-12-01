# Voltage monitor resistor branches

Three 0.26 mm traces connect three voltage-monitor resistor branches. N_R82 (10 kΩ) taps the negative 12 V source for VIN-valid sensing. E_R67 (10 kΩ) feeds the positive 12 V overvoltage reference divider. M_R31 (91 kΩ) joins the positive 12 V overvoltage sense divider to the existing E_C12 and E_R24 branch. The positive 12 V distribution still has open connections. [Connected pad groups](branch-connectivity.json) KiCad confirms the three joins and reproduces the saved zone fill. [Native connectivity](connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| PWR_N12_SOURCE | N_C32:2 to N_R82:2 | 6.66 mm |
| PWR_PROTECT_REF | E_C26:1 to E_R67:1 | 13.97 mm |
| PWR_P12 | E_C12:1 to M_R31:1 | 19.31 mm |

Ground covers all three traces outside their via antipads. Seven signal vias and two new ground stitching vias serve the layer transitions. The maximum spacing from a signal via to a ground via where the reference changes is 2.20 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Refill changed 0.000055 mm² at an In5.Cu ground edge beyond the new trace and drill clearances. The local ground region stayed continuous and retained its contacts. [Ground-edge measurements](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 0.00 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 485 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
