# Negative 22 V bulk capacitor bank

P_C8 connects to P_C9 on RAW_N22. The two 0.80 mm back-layer traces join the bulk pads and connect P_C8 to the existing ground return. The path from the choke to the bank and loaded ripple performance remain to be verified.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /P_power_supply/RAW_N22 | P_C8:1 to P_C9:1 | 0.65 |
| PWR_AGND | Retained pad group | 0.84 |

KiCad verified the pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 591 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
