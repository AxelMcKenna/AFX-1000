# Rail monitor reference inputs

Three 0.26 mm routes connect reference inputs in the positive 19 V, regulated 5 V and left bias rail monitor circuits. KiCad confirms the three intended connections and reproduces the saved zone fill. [Native connectivity](connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| P19_UV_REF | M_C2:1 to M_R3:2 | 18.38 mm |
| V5_REG_OV_REF | M_C28:1 to M_R85:2 | 29.78 mm |
| NBIAS_L_OV_REF | M_U3:7 to M_R59:2 | 32.00 mm |

All three traces have continuous adjacent ground outside their via antipads. Six signal vias and five ground stitching vias serve their layer transitions. The maximum spacing from a signal via to a ground via where the reference changes is 0.99 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 135.23 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 489 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
