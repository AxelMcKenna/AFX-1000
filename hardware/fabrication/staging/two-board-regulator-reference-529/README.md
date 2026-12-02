# Positive 12 V feedback and negative 19 V setpoint

The positive 12 V feedback divider at P_R26 and P_R27 now connects to P_U5 pin 6 and P_C39. The negative 19 V regulator setpoint at P_U10 pin 4 now connects to P_C50, P_R34 and P_R37. Both four-pad nets are fully routed. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /P_power_supply/P12_FB | P_C39:2 | P_R26:2 | 30.24 | 3 |
| /P_power_supply/N19_SET | P_U10:4 | P_C50:1 | 28.20 | 1 |

Both routes use 0.24 mm copper. The minimum same-layer spacing to the surveyed switching, gate and clock nets is 2.90 mm for P12_FB and 1.77 mm for N19_SET. Bench verification of regulator stability and noise remains open. [Spacing measurements](switch-spacing.json) · [Ground extensions](reference-extension.json) · [Bends and spacing](routing-geometry.json)

Native KiCad connectivity improved from 421 to 419 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and existing reference regions remain connected. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 0.00 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
