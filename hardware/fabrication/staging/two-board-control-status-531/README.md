# Protection and supply status connections

The following board connections now reach their intended pads. Native connectivity checks verified every new via and reproduced the saved fills. [Connected pad groups](branch-connectivity.json) · [Editable route geometry](layout.json)

| Net | From | To | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| PWR_E28_NOT_FAULT | N_J1:15 | E_U27:13 | 88.62 | 3 |
| /E_rail_disconnect/E28_NOT_RUN | E_U28:2 | E_U23:1 | 33.73 | 4 |
| /E_rail_disconnect/E28_USER_AUX | E_U24:11 | E_U25:1 | 28.84 | 3 |
| /F_fan_health_protection/LED_K | F_R2:2 | F_U15:3 | 39.36 | 3 |
| /N_negative_startup_protection/N19_CLAMPS_RELEASE | N_U4:2 | N_J1:22 | 54.35 | 2 |
| /F_fan_health_protection/RAW_CLEAR_FAST | F_U10:4 | F_U8:6 | 77.44 | 3 |

Five existing tracks lose small areas of adjacent ground at via clearances. At 1 µm sampling, the minimum ground width across each affected span matches its previous minimum. Two spans already contain cross-sections with no directly underlying ground. The largest local reduction is less than 0.044 mm over a span shorter than 0.030 mm. The refills introduce less than 1 nm of new ground gap along any of the five trace centerlines, within the resolution of the board coordinates. The DC input pours are unchanged. [Before and after cross-sections](return-width.json) · [Affected copper](reference-overlap.json)

KiCad recorded 411 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. The ground planes cover the new traces outside their terminal clearances. The 1,666 through vias clear the plotted mask and paste openings by at least 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Trace references](trace-reference.json) · [Plane changes](plane-review.json) · [DC plane comparison](dc-plane-comparison.json) · [Paired placement](placement.json)
