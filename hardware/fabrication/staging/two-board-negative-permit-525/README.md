# Negative 19 V permit signal

The 0.26 mm N19_PERMIT trace completes the three-pad connection between N_U1, N_U16 and N_U38. The endpoints identify the two previously separate pad groups. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/N19_PERMIT | N_U1:5 | N_U16:2 | 89.75 | 4 |

The route uses four through vias. Its smallest internal bend measures 116.57°. [Bends and spacing](routing-geometry.json)

Native KiCad connectivity improved from 426 to 425 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and the adjacent reference planes retain their region counts. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 0.00 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
