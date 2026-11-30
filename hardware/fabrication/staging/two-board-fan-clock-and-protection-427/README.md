# Fan clock, current limiting and output bleeders

The two 15 pF load capacitors connect to the crystal terminals. Each 100 kΩ output bleeder connects to its fan supply branch. The left current-limit resistor connects to F_U201 pin 5, the logic pulldown reaches F_U14 pin 2, and the negative soft-start capacitor connects to P_R7. All fourteen traces stay on the component layers.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /F_fan_health_protection/FAN_L_ILIM | F_R201:1 to F_U201:5 | 1.02 |
| PWR_AGND | Retained pad group | 2.51 |
| /F_fan_health_protection/XTAL1 | F_C20:1 to F_X1:1 | 0.99 |
| PWR_AGND | Retained pad group | 0.54 |
| /F_fan_health_protection/XTAL2 | F_C21:1 to F_X1:2 | 1.09 |
| PWR_AGND | Retained pad group | 0.63 |
| /F_fan_health_protection/LEAF_PERMISSION | F_R13:1 to F_U14:2 | 2.26 |
| PWR_AGND | Retained pad group | 0.95 |
| /F_fan_health_protection/FAN_L_5V | F_R203:1 to F_J202:2 | 0.84 |
| PWR_AGND | Retained pad group | 0.84 |
| /F_fan_health_protection/FAN_R_5V | F_R303:1 to F_U301:6 | 0.35 |
| PWR_AGND | Retained pad group | 1.07 |
| /P_power_supply/RAW_N_SS | P_C15:1 to P_R7:2 | 3.17 |
| PWR_AGND | Retained pad group | 1.05 |

KiCad verified the seven pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 613 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
