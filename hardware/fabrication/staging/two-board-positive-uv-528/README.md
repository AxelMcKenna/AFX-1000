# Positive 12 V undervoltage monitor

The reference divider at M_R27 and M_R28 now reaches pin 4 of M_U2. A separate trace connects M_R26 to filter capacitor M_C9. One reference connection and two sense connections remain open. [All connected pads](branch-connectivity.json) · [Trace geometry](layout.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /M_rail_monitor/P12_UV_REF | M_R27:2 | M_U2:4 | 30.19 | 2 |
| /M_rail_monitor/P12_UV_SENSE | M_R26:1 | M_C9:1 | 25.23 | 2 |

Both 0.24 mm routes use F.Cu and In2.Cu with a continuous In1.Cu return outside the via clearances. The three local pours add 46.09 mm² of ground. The closest parallel control trace is E28_DIG_FOLLOW2, with 3.86 mm of projected overlap at 0.230 mm spacing. Comparator threshold and noise performance still need bench verification. [Ground extension](reference-extension.json) · [Adjacent traces](adjacency.json) · [Bends and spacing](routing-geometry.json)

Native KiCad connectivity improved from 423 to 421 opens. Saved fills reproduce, ground covers the added traces outside terminal clearances, and the adjacent reference planes retain their region counts. The largest modeled DC-input resistance change across both plane layers, 253 port pairs and two mesh pitches was 0.00 µΩ. [Plane geometry](plane-review.json) · [Reference coverage](trace-reference.json) · [Resistance comparison](dc-plane-comparison.json)

KiCad reports zero geometry and schematic-parity violations and two inherited ERC warnings. The smallest through-via drill clearance to plotted mask or paste openings is 0.120 mm. Paired component placements match the assembly capture. Routing and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
