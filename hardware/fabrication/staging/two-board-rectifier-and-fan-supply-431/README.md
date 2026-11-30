# Rectifier output and fan logic supply

P_D1 connects to bulk capacitor P_C6 on the positive 22 V raw output. The 0.60 mm back-layer connection meets the converter path limits of 22 mm length and 0.50 mm minimum width. On the front layer, F_C301 and F_R10 join the fan circuit’s 5 V digital source. Both traces use the adjacent ground plane.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| PWR_5V_DIG_SRC | F_C301:1 to F_R10:1 | 8.61 |
| /P_power_supply/RAW_P22 | P_D1:1 to P_C6:1 | 12.21 |

KiCad verified both pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 589 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
