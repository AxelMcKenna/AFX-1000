# Protected rail bleed resistors

Three 47 kΩ resistors connect the protected +19 V, −19 V and regulated 5 V outputs to ground near E_J3. E_R8 serves the positive output, E_R16 the negative output and E_R40 the 5 V output. All six connections stay on their component layers. The closest modeled body clearance is 0.26 mm. The resistors provide a bleed path. Discharge time under load remains to be measured.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| PWR_N19 | E_R16:1 to E_J3:3 | 0.72 |
| PWR_AGND | Retained pad group | 0.72 |
| PWR_V5_REG | E_R40:1 to E_J3:6 | 0.72 |
| PWR_AGND | Retained pad group | 1.08 |
| PWR_P19 | E_R8:1 to E_J3:1 | 4.33 |
| PWR_AGND | Retained pad group | 7.16 |

KiCad verified all three pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 586 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
