# Regulator overvoltage comparator feedback

M_R86 sits on the underside beside M_U4. Its two 0.26 mm traces connect the comparator output and overvoltage reference input to the feedback resistor. The two through vias carry those connections to the front of the board. [Routing](layout.json) · [Joined pad groups](branch-connectivity.json)

| Net | First group | Second group | Length (mm) | Vias |
| --- | --- | --- | ---: | ---: |
| /M_rail_monitor/V5_REG_OV_OK | M_R86:1 | M_U4:1 | 11.46 | 1 |
| /M_rail_monitor/V5_REG_OV_REF | M_R86:2 | M_C28:1 | 2.16 | 1 |

Both resistor lands and both branches have adjacent ground coverage outside terminal clearances. The resistor clears the modeled assembly envelopes and mounting hardware. [Component placement](component-placement.json) · [Land contacts](filter-lands.json) · [Ground coverage](trace-reference.json)

KiCad verified 429 remaining opens, zero physical and schematic-parity violations and two existing ERC warnings. Saved fills reproduce. The minimum via-drill clearance to plotted mask and paste openings is 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json) · [DC-input plane comparison](dc-plane-comparison.json)
