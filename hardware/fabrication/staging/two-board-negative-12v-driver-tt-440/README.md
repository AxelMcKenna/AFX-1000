# Negative 12 V isolated switch driver

The 10 kΩ resistor E_R27 sits on the input side of the Si8751 isolated switch driver. An 11.05 mm front-layer trace connects the resistor to E_U4 pin 2 (TT). The ground connection is 2.42 mm long and ends at a new ground via. A 0.68 mm back-layer ground link keeps the existing returns from M_C27 and M_C30 connected across the former resistor land.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /E_rail_disconnect/N12_TT | E_R27:1 to E_U4:2 | 11.05 |
| PWR_AGND | Retained pad group | 2.42 |
| PWR_AGND | Retained pad group | 0.68 |

KiCad verified the input pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 576 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
