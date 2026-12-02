# Startup, switch and regulator supply branches

These 0.32 mm traces connect regulator, monitor and protection resistor branches. The endpoints identify the two previously separate pad groups. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/N12_VIN | N_R81:1 | N_R74:2 | 30.17 | 3 |
| PWR_SWITCH_SUPPLY | P_J104:1 | P_R113:2 | 33.58 | 2 |
| PWR_V5_REG_SRC | E_C50:1 | E_R73:1 | 37.17 | 3 |
| PWR_V5_REG | M_C38:1 | M_R110:1 | 53.71 | 2 |

Native KiCad connectivity improved from 435 to 431 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and the adjacent reference planes retain their region counts. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 58.81 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
