# Rail-disconnect output qualification

DIG_OUTPUT_OK now joins E_U18 pin 13, E_U39 pin 6 and E_R134 pin 2. V5_REG_OV_OK now joins E_U10 pin 2 to E_R76 pin 1 and E_R77 pin 2. E_U37 pin 3 remains on a separate V5_REG_OV_OK branch. [Pad groups](branch-connectivity.json) · [Routed copper](layout.json)

| Net | First pad group | Second pad group | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| /E_rail_disconnect/V5_REG_OV_OK | E_U10:2 | E_R76:1 | 86.96 | 4 |
| /E_rail_disconnect/DIG_OUTPUT_OK | E_U18:13 | E_R134:2 | 50.73 | 3 |

The adjacent ground planes cover both new routes outside terminal clearances. The reference comparison found no measurable loss under the existing signal traces. The DC input pours are unchanged. [Trace references](trace-reference.json) · [Ground pours](plane-review.json) · [Input sheets](dc-plane-comparison.json)

KiCad reproduced the saved fills. It reports 398 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. All 1,715 power-board via drills clear the plotted mask and paste openings by at least 0.1200 mm. Paired placement uses signal revision 121. [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
