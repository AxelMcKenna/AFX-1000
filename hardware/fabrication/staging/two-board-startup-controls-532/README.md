# Negative rail startup and status connections

The following board connections now reach their intended pads. Native connectivity checks verified every new via and reproduced the saved fills. [Connected pad groups](branch-connectivity.json) · [Editable route geometry](layout.json)

| Net | From | To | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/N12_CONTROLLER_ON | N_U23:2 | N_R77:1 | 114.38 | 3 |
| /N_negative_startup_protection/N12_CLAMP_LED_K | N_R99:2 | N_U10:4 | 62.94 | 3 |
| /N_negative_startup_protection/N12_SAFE | N_U40:5 | N_U47:9 | 83.29 | 3 |

Ground clearances locally change the reference copper under one existing track. The largest measured local change in projected width is 0.0637 mm. At 1 µm sampling the minimum ground width across each affected span is preserved. The affected span on the 0.55 mm supply track measures 0.0404 mm and its centerline retains the previous ground coverage. Two reference layers also lose identical slivers, each 0.0000264 mm² and less than 3 µm wide. In4.Cu ground changes from three connected regions to two. The DC input pours are unchanged. [Refill coordinates](refill-fringe.json) · [Before and after cross-sections](return-width.json) · [Affected copper](reference-overlap.json)

KiCad recorded 408 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. The ground planes cover the new traces outside their terminal clearances. The 1,675 through vias clear the plotted mask and paste openings by at least 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Trace references](trace-reference.json) · [Plane changes](plane-review.json) · [DC plane comparison](dc-plane-comparison.json) · [Paired placement](placement.json)
