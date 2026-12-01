# Rail monitoring and protection routes

Five 0.26 mm routes connect control and sensing points on the power board. KiCad confirms the five intended joins and reproduces the saved zone fill. [Native connectivity](connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| P12_TT | E_U3:2 to E_R19:1 | 5.79 mm |
| REF_2V5 | M_R45:1 to M_R15:1 | 8.24 mm |
| P19_UV_REF | M_C2:1 to M_U1:4 | 9.15 mm |
| N19_FEED_MID | N_R56:2 to N_R57:1 | 11.61 mm |
| P19_SET | P_U7:4 to P_C35:1 | 14.13 mm |

The ten signal vias have continuous adjacent ground along their incoming and outgoing traces outside the via antipads. Five additional ground vias connect reference planes at layer changes. The maximum spacing from a signal via to a ground via where the reference changes is 2.03 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 164.53 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 499 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
