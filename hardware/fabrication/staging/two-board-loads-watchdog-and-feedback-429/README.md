# Negative regulator feedback and watchdog logic

P_R41 connects to the negative 12 V feedback node. M_R41 connects to its 100 pF reference filter, M_R114 pulls the output at M_J4 low, and N_R9 connects to the watchdog logic at N_U40. The two 47 kΩ bleed resistors connect to the protected digital rail and the module input. Each has a local ground return via. The negative 19 V and 12 V regulators connect to their 9.09 kΩ and 5.62 kΩ minimum loads. The negative startup circuit connects to its 10 kΩ discharge resistor. All eighteen traces stay on their component layers.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /M_rail_monitor/N12_UV_REF | M_R41:1 to M_C14:1 | 1.07 |
| PWR_AGND | Retained pad group | 1.07 |
| /M_rail_monitor/PRE_ANALOG_OK | M_R114:1 to M_J4:2 | 0.72 |
| PWR_AGND | Retained pad group | 0.72 |
| /N_negative_startup_protection/N12_WD_ARMED | N_R9:2 to N_U40:1 | 0.95 |
| PWR_V2V5_AUX | Retained pad group | 0.12 |
| /P_power_supply/N12_FB | P_R41:1 to P_U6:6 | 1.25 |
| PWR_AGND | Retained pad group | 7.05 |
| PWR_5V_DIG | E_R48:1 to E_U33:11 | 3.94 |
| PWR_AGND | Retained pad group | 0.62 |
| PWR_MODULE_FEED_IN | P_R114:1 to P_U20:8 | 0.66 |
| PWR_AGND | Retained pad group | 0.70 |
| PWR_N19_SOURCE | P_R38:1 to P_U10:2 | 1.04 |
| PWR_AGND | Retained pad group | 0.69 |
| PWR_N12_SOURCE | P_R43:1 to P_U11:1 | 0.98 |
| PWR_AGND | Retained pad group | 0.59 |
| PWR_N12_SOURCE | N_R76:1 to N_U22:6 | 0.68 |
| PWR_AGND | Retained pad group | 0.61 |

KiCad verified all nine pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 592 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
