# Rail-disconnect and negative-startup ready signals

The 0.26 mm E28_OUT_READY trace completes the four-pad net. The N19_READY trace joins two gate groups, leaving one open on that net. The endpoints identify the two previously separate pad groups. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /E_rail_disconnect/E28_OUT_READY | E_U22:11 | E_U24:6 | 78.26 | 3 |
| /N_negative_startup_protection/N19_READY | N_U43:3 | N_U47:3 | 82.03 | 4 |

The smallest internal bend is 126.05° and the closest trace on another net is 0.421 mm away. Refilling In5.Cu changed 0.000115 mm² outside the route clearances, all within 0.05 mm of the prior pour boundary. No retained trace lost adjacent ground coverage. [Bends and spacing](routing-geometry.json) · [Boundary review](edge-rounding.json)

Native KiCad connectivity improved from 429 to 427 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and the adjacent reference planes retain their region counts. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 0.00 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
