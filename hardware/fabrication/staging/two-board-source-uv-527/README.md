# Negative 19 V source undervoltage sense

The 0.24 mm sense trace connects the comparator input at N_U14 pin 3 to N_R36 pin 2. These are the two assigned pads on N19_SOURCE_UV_SENSE. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/N19_SOURCE_UV_SENSE | N_U14:3 | N_R36:2 | 28.06 | 2 |

The front-layer section transitions to In5.Cu near a ground via that connects the two reference planes. The back-layer section uses the same In6.Cu ground reference as the inner section. [Bends and spacing](routing-geometry.json)

Native KiCad connectivity improved from 424 to 423 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and the adjacent reference planes retain their region counts. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 0.00 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
