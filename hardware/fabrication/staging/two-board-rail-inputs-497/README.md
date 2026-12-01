# Voltage monitor resistor branches

Seven 0.26 mm traces connect high-impedance monitoring branches on the digital 5 V source, protection reference, positive 19 V and 12 V sources, regulated 5 V, negative 12 V and positive 19 V nets. The table identifies the pad groups joined by each branch. [Connected pad groups](branch-connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| PWR_5V_DIG_SRC | E_R126:1 to F_C10:1 | 34.82 mm |
| PWR_PROTECT_REF | E_R59:1 to E_R67:1 | 39.15 mm |
| PWR_P19_SRC | E_J1:1 to E_R6:1 | 40.19 mm |
| PWR_V5_REG | M_R73:1 to M_R80:1 | 45.93 mm |
| PWR_P19 | M_J2:1 to M_R7:1 | 64.55 mm |
| PWR_P12_SRC | E_J1:4 to E_R22:1 | 56.60 mm |
| PWR_N12 | E_C16:2 to E_R31:1 | 72.16 mm |

Ground covers the traces outside their via antipads. 19 signal vias and 3 ground stitching vias serve the layer transitions. The maximum spacing from a signal via to a ground via where the reference changes is 2.38 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

On In1.Cu, refill removed 0.0000171 mm² at two ground edges outside the new via clearances. The local ground regions retained their contacts and connectivity. Both DC-input layers retained copper contact with all 23 original lands. [Plane measurements](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 30.26 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 478 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
