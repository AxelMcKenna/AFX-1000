# Negative rail and fan status

N_J1 pin 10 now connects to E_R71 pin 1, E_R72 pin 2, E_U37 pin 1 and E_U9 pin 13 on PWR_N12_OV_OK. The fan MCU_HEALTH branch connects F_R3 pin 1 to F_U12 pin 1. Each net has one remaining open connection. [Connected pads](branch-connectivity.json)

| Net | First pad group | Second pad group | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| PWR_N12_OV_OK | E_R71:1 | N_J1:10 | 172.25 | 4 |
| /F_fan_health_protection/MCU_HEALTH | F_R3:1 | F_U12:1 | 138.66 | 4 |

Ground covers the new routes outside terminal clearances. The existing 1.2 mm digital supply track retains continuous ground along the affected centerline. The largest sampled change in its reference width is below 0.000001 mm. The DC input pours are unchanged. [Ground coverage](trace-reference.json) · [Reference width](return-width.json) · [DC input comparison](dc-plane-comparison.json)

KiCad reproduced the saved fills and found 396 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. All 1,723 power-board via drills clear the plotted mask and paste openings by at least 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
