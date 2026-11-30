# Negative converter input capacitor and positive-rail monitor divider

A 9.22 mm, 0.60 mm wide trace and one 0.30 mm through drill connect the RAW_N22 input capacitor P_C51 to the reservoir group at P_C10. On the rear layer, P_R304 pin 2 joins the positive-rail monitor divider at P_R305. Its high-side supply pin still needs routing.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| /P_power_supply/RAW_N22 | P_C10:1 to P_C51:1 | 9.22 |
| /P_power_supply/P03_MON_P19 | P_R304:2 to P_R305:1 | 4.80 |

KiCad verified both pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 567 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
