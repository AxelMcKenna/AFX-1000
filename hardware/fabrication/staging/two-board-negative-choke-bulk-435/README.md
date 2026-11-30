# Negative choke to bulk capacitors

P_L3 pin 2 now feeds P_C9 pin 1 through 0.65 mm front and back copper and one 0.30 mm drilled via. P_C9 connects to P_C8 through the new 0.50 mm back-layer trace. The planar center-to-center paths measure 25.87 mm to P_C9 and 30.56 mm to P_C8. The design limits are 26 mm and 40 mm, respectively. Loaded ripple and temperature rise still require hardware measurements. [Path measurements](choke-paths.json)

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /P_power_supply/RAW_N22 | P_L3:2 to P_C9:1 | 22.40 |
| /P_power_supply/RAW_N22 | Retained pad group | 2.45 |

KiCad verified the pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 583 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
