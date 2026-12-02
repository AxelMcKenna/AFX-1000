# Negative rail permit and fan reset

The −12 V permit input now joins N_U40 pin 8, N_U51 pin 10 and N_U7 pin 2. The fan reset branch joins F_R10 pin 2 to F_U9 pin 6. One RAW_CLEAR_N connection remains open. [Native pad groups](branch-connectivity.json)

| Net | From | To | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/N12_PERMIT_D | N_U51:10 | N_U40:8 | 121.72 | 5 |
| /F_fan_health_protection/RAW_CLEAR_N | F_U9:6 | F_R10:2 | 109.42 | 4 |

The adjacent ground planes cover both routes outside terminal clearances and retain their coverage under existing copper. The DC input pours are unchanged. [Trace geometry](routing-geometry.json) · [Return paths](trace-reference.json) · [Plane comparison](plane-review.json)

KiCad reproduced the saved fills. The power board has 402 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. All 1,700 via drills clear the plotted mask and paste openings by at least 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
