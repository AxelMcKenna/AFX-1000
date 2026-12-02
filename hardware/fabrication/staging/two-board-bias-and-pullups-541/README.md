# Negative controller input and monitor pull-ups

N_R74 and N_R75 now share their N12_VIN connection. The monitor branch joins the 3.3 V pull-ups at M_R94 and M_R50. [Connected components and remaining pad groups](branch-connectivity.json)

| Net | First pad group | Second pad group | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/N12_VIN | N_R74:2 | N_R75:1 | 24.38 | 2 |
| /M_rail_monitor/V3V3_IO | M_R94:1 | M_R50:1 | 52.27 | 2 |

The new traces have ground coverage outside terminal clearances. The DC supply pours remain unchanged. [Ground coverage](trace-reference.json) · [Reference width](return-width.json) · [DC input comparison](dc-plane-comparison.json)

KiCad reproduced the fills and named pad groups. The power board has 390 open connections, zero geometry or schematic-parity violations and two inherited isolated-reference ERC warnings. The smallest power-board drill clearance to a plotted mask or paste opening is 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
