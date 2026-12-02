# Protection and supply status connections

The following board connections now reach their intended pads. Native connectivity checks verified every new via and reproduced the saved fills. [Connected pad groups](branch-connectivity.json) · [Editable route geometry](layout.json)

| Net | From | To | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| PWR_E28_NATIVE_FAULT_REQUEST | N_J1:13 | N_U46:4 | 64.48 | 3 |
| PWR_P03_SOURCES_READY | E_R142:1 | E_J9:2 | 121.20 | 3 |

KiCad recorded 417 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. The ground planes cover the new traces outside their terminal clearances. The 1,648 through vias clear the plotted mask and paste openings by at least 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Trace references](trace-reference.json) · [Plane changes](plane-review.json) · [DC plane comparison](dc-plane-comparison.json) · [Paired placement](placement.json)
