# Rail monitor thresholds and negative-rail limit

Five 0.26 mm routes connect sensing, reference and limit circuits on the power board. KiCad confirms the five intended joins and reproduces the saved zone fill. [Native connectivity](connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| N12_MCAP1_LIMIT | E_C14:1 to E_R30:2 | 22.42 mm |
| P19_OV_REF_BASE | M_R9:2 to M_R10:1 | 30.84 mm |
| N19_UV_REF | M_U1:8 to M_R15:2 | 31.49 mm |
| P19_OV_SENSE | M_C3:1 to M_U1:6 | 33.20 mm |
| REF_2V5 | M_R15:1 to M_R3:1 | 40.74 mm |

The ten signal vias have continuous adjacent ground along their incoming and outgoing traces outside the via antipads. Two new ground vias connect the reference planes at the N19_UV_REF transitions. The maximum spacing from a signal via to a ground via where the reference changes is 2.05 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 184.31 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 493 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
