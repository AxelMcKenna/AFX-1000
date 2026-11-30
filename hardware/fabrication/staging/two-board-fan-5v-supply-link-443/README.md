# Fan 5 V supply connection

A 26.71 mm front-layer trace joins the supply group at F_U301 to the group containing F_U201, F_U401 and F_J201. The 1.20 mm trace lands on existing supply copper and introduces no vias. The supply still has open connections elsewhere on the board.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| PWR_5V_DIG_SRC | F_U301:1 to F_C402:1 | 26.71 |

KiCad verified the input pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 572 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
