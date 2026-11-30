# Fan logic 5 V bypass

F_C12, the 100 nF front-side bypass capacitor, connects directly to the VCC pin of the SN74LVC1G74 at F_U8 pin 8 with 1.55 mm of 0.30 mm copper. Its ground land reaches a ground via through a 0.76 mm front-layer trace. The repository fan circuit specifies front-side local bypassing for C12.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| PWR_5V_DIG_SRC | F_C12:1 to F_U8:8 | 1.54 |
| PWR_AGND | Retained pad group | 0.76 |

KiCad verified the input pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 573 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
