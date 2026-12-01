# Voltage monitor resistor branches

The N19_OV_REF trace joins the M_R22 reference resistor to M_C8 and the M_R23 hysteresis resistor. The N12_INV trace connects the existing M_U5 output and feedback group to the M_R39 divider branch. [Connected pad groups](branch-connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| N19_OV_REF | M_C8:1 to M_R22:2 | 24.86 mm |
| N12_INV | M_C34:1 to M_R39:1 | 60.26 mm |

Ground covers the traces outside their via antipads. 6 signal vias and 2 ground stitching vias serve the layer transitions. The maximum spacing from a signal via to a ground via where the reference changes is 1.74 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 40.68 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 476 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
