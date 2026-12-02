# Power-board resistor branches

These 0.32 mm traces connect regulator, monitor and protection resistor branches. The endpoints identify the two previously separate pad groups. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| PWR_5V_DIG_SRC | P_C30:1 | P_R49:1 | 15.70 | 1 |
| PWR_N19 | N_J1:23 | N_R23:1 | 17.44 | 1 |
| PWR_PROTECT_REF | N_R25:1 | N_R42:1 | 17.92 | 2 |
| PWR_P19 | E_C4:1 | E_R7:1 | 20.03 | 2 |
| PWR_N12 | N_J1:29 | N_R40:1 | 29.59 | 2 |
| /M_rail_monitor/V3V3_IO | M_R13:1 | M_R61:1 | 34.80 | 2 |

Native KiCad connectivity improved from 441 to 435 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and the adjacent reference planes retain their region counts. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 19.85 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
