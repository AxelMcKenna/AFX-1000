# Negative startup control

A 0.26 mm trace on In5.Cu connects the N_R21 pin 1 group to N_J1 pin 25. The existing 0.20 mm trace is split at the branch junction. [Connected pad groups](branch-connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| N12_START | N_R21:1 to N_J1:25 | 46.37 mm |

In6.Cu ground covers the route up to the clearance around the connector's plated through-hole. The route uses zero new vias. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 0.00 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 474 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal layout paired with this power revision at the time had 21 opens. The [updated paired placement](../../../cad/signal_completion/native-routes-109/placement.json) uses the 20-open signal layout. [DRC](drc.json) · [ERC](erc.json)
