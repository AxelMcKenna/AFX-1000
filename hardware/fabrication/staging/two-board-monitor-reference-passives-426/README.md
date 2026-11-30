# Monitor reference networks and startup timing

Four monitor passives now share short connections with their reference network partners. The negative startup timing resistor connects to N_U55 pin 2 and retains its auxiliary supply connection. All ten traces stay on the component layers.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /M_rail_monitor/N19_UV_REF | M_R16:1 to M_C6:1 | 0.99 |
| PWR_AGND | Retained pad group | 0.50 |
| /M_rail_monitor/NBIAS_R_UV_REF | M_C22:1 to M_R63:2 | 3.78 |
| PWR_AGND | Retained pad group | 3.96 |
| /M_rail_monitor/P19_UV_REF | M_C2:1 to M_R4:1 | 0.99 |
| PWR_AGND | Retained pad group | 0.99 |
| /M_rail_monitor/NBIAS_L_OV_REF_BASE | M_R58:1 to M_R57:2 | 1.05 |
| PWR_AGND | Retained pad group | 1.12 |
| /N_negative_startup_protection/N12_START_DELAY_N | N_R91:2 to N_U55:2 | 1.02 |
| PWR_V2V5_AUX | Retained pad group | 1.98 |

KiCad verified the five pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 620 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
