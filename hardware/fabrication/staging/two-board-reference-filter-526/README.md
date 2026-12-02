# Negative reference filter

A 0.24 mm trace connects pins 3 and 5 of P_U6 on NREF_FILTER. It uses B.Cu and In5.Cu, which share In6.Cu as their reference. A local ground pour on In6.Cu adds 5.86 mm² and joins two ground regions. The capacitor and resistor group at P_C33 and P_R19 still needs a connection to P_U6. [Ground extension](reference-extension.json) [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /P_power_supply/NREF_FILTER | P_U6:3 | P_U6:5 | 4.51 | 2 |

The route uses two through vias and three straight copper segments. [Bends and spacing](routing-geometry.json)

Native KiCad connectivity improved from 425 to 424 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and each existing ground region stays connected. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 0.00 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
