# Local timing and sense connections

The five relocated passives connect the timing capacitor to P_U201, the 19 V set capacitor to its programming resistor, and the sense dividers to their local nodes. The ten traces are on the component layers. They use existing ground returns.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /P_power_supply/AX03_SOURCE_CT | P_C403:1 to P_U201:5 | 3.25 |
| PWR_AGND | Retained pad group | 1.50 |
| /P_power_supply/P19_SET | P_C35:1 to P_R20:1 | 4.06 |
| PWR_AGND | Retained pad group | 2.66 |
| /E_rail_disconnect/P12_OV_SENSE | E_R66:1 to E_R65:2 | 1.67 |
| PWR_AGND | Retained pad group | 0.60 |
| /E_rail_disconnect/E28_DIG_SRC_SENSE | E_R127:1 to E_R126:2 | 1.05 |
| PWR_AGND | Retained pad group | 0.97 |
| /M_rail_monitor/V5_COARSE_SENSE | M_R111:1 to M_U7:5 | 1.65 |
| PWR_AGND | Retained pad group | 1.22 |

KiCad verified the five pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 625 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
