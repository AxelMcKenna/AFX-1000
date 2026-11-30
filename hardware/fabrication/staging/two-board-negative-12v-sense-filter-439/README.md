# Negative 12 V overvoltage sense filter

M_C15, the 100 pF C0G filter capacitor, sits near M_U2 pin 10. Its sense land reaches the comparator through 10.60 mm of front-layer copper. Its ground return reaches an existing via through 2.51 mm of copper.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /M_rail_monitor/N12_OV_SENSE | M_C15:1 to M_U2:10 | 10.60 |
| PWR_AGND | Retained pad group | 2.51 |

KiCad verified the input pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 577 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
