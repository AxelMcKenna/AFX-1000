# Negative supply soft-start pull-up

The 0.26 mm trace connects P_R7 pin 1 to the existing digital 5 V source group containing P_C30. P_R7 supplies the RAW_N_SS soft-start node through 4.7 kΩ. [Connected pad groups](branch-connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| PWR_5V_DIG_SRC | P_R7:1 to P_C30:1 | 62.20 mm |

Ground covers the trace outside its via antipads. Three signal vias and one new ground stitching via serve the layer transitions. The maximum spacing from a signal via to a ground via where the reference changes is 2.14 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 0.00 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 475 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
