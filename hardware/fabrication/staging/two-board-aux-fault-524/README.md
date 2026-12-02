# Negative-startup auxiliary fault signal

The 0.26 mm ABS_AUX_FAULT trace joins the existing via on the N_R17 branch to the receiving connector group. The endpoints identify the two previously separate pad groups. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/ABS_AUX_FAULT | N_R17:1 | N_J1:7 | 80.10 | 2 |

The route uses an existing through via on the source branch and two new through vias. [Bends and spacing](routing-geometry.json)

Native KiCad connectivity improved from 427 to 426 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and the adjacent reference planes retain their region counts. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 0.00 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
