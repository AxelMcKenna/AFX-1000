# Negative regulator feedback and rail monitoring inputs

The negative 19 V feedback resistor connects locally to P_U6. Six protection-network passives connect the 19 V and 12 V sense signals, status logic, and the analog and digital source monitors. Five additional passives connect the monitoring reference and sense filters. All twenty-four traces stay on the component layers. A 0.84 mm wide ground connection under the 12 V overvoltage reference trace joins its local pour to the existing ground plane.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /P_power_supply/N19_FB | P_R36:1 to P_U6:2 | 0.14 |
| PWR_AGND | Retained pad group | 1.99 |
| /E_rail_disconnect/P19_OV_SENSE | E_R58:1 to E_U9:4 | 2.45 |
| PWR_AGND | Retained pad group | 1.66 |
| /E_rail_disconnect/V5_REG_OV_OK | E_R77:2 to E_R76:1 | 3.25 |
| PWR_V2V5_AUX | Retained pad group | 6.90 |
| PWR_N12_OV_SENSE | E_C28:1 to E_R55:2 | 1.13 |
| PWR_AGND | Retained pad group | 5.20 |
| PWR_N19_OV_OK | E_R64:2 to E_U36:3 | 1.42 |
| PWR_V2V5_AUX | Retained pad group | 2.60 |
| /E_rail_disconnect/E28_DIG_SRC_SENSE | E_C54:1 to E_R126:2 | 3.29 |
| PWR_AGND | Retained pad group | 1.06 |
| /E_rail_disconnect/E28_ANA_SRC_SENSE | E_R124:1 to E_R123:2 | 1.09 |
| PWR_AGND | Retained pad group | 0.70 |
| /M_rail_monitor/N12_UV_SENSE | M_C13:1 to M_R39:2 | 5.30 |
| PWR_AGND | Retained pad group | 0.87 |
| /M_rail_monitor/N12_OV_REF | M_C16:1 to M_R48:2 | 2.44 |
| PWR_AGND | Retained pad group | 5.18 |
| /M_rail_monitor/V5_REG_UV_REF | M_R77:1 to M_C26:1 | 1.07 |
| PWR_AGND | Retained pad group | 1.01 |
| /M_rail_monitor/N19_OV_REF | M_C8:1 to M_R23:2 | 6.69 |
| PWR_AGND | Retained pad group | 0.52 |
| /M_rail_monitor/5V_DIG_OV_SENSE | M_C31:1 to M_R95:2 | 1.03 |
| PWR_AGND | Retained pad group | 0.71 |

KiCad verified all 12 pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 601 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
