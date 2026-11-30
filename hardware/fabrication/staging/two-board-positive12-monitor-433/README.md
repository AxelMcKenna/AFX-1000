# Positive 12 V monitor input

The monitor divider output at P_R306 pin 2 connects to pin 4 of the LTC2910 voltage supervisor P_U25. The 0.30 mm trace crosses from the front to the back layer through a 0.65 mm via with a 0.30 mm drill. The return passes through an existing ground via shared by the adjacent reference planes.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /P_power_supply/P03_MON_P12 | P_R306:2 to P_U25:4 | 11.33 |

KiCad verified the pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 585 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
