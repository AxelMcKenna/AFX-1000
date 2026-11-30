# Left fan tachometer input pulldown

The 47 kΩ pulldown F_R14 sits on the back of the board adjacent to the F_U3 Schmitt-trigger input. Pin 1 connects through one via to F_U3 pin 1. Pin 2 reaches the existing analog-ground return through a short back-layer trace. The fan connector path to the input remains open.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /F_fan_health_protection/FAN_L_TACH | F_R14:1 to F_U3:1 | 3.37 |
| PWR_AGND | Retained pad group | 0.64 |

KiCad verified the input pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 579 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
