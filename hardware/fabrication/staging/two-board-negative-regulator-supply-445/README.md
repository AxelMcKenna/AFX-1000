# Negative regulator input supply

A 36.18 mm, 1.20 mm wide front-layer trace connects the RAW_N22 reservoir group containing P_C10 to the input group of the LT3090 negative regulator P_U10. The route stays on the front layer around the module-feed inductor connection.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /P_power_supply/RAW_N22 | P_U10:8 to P_C10:1 | 36.18 |

KiCad verified the input pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 570 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
