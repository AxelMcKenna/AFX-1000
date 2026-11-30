# Local supply and negative-rail status connections

F_C201 pin 1 joins the existing 5 V digital source group. E_C50 pin 1 joins the regulated 5 V source at E_J10. Both paths use 0.65 mm traces. The E_J10 trace terminates on the centerline of the annular SMT land. The negative-rail source undervoltage status output group now reaches N_U42 pin 4 through 0.30 mm copper. Each route crosses layers once.

| Net | Joined pad groups | Trace length (mm) |
| --- | --- | ---: |
| PWR_5V_DIG_SRC | F_C201:1 to F_U401:1 | 8.35 |
| PWR_V5_REG_SRC | E_J10:1 to E_C50:1 | 9.17 |
| /N_negative_startup_protection/N19_SOURCE_UV_GOOD | N_U42:4 to N_R37:2 | 38.11 |

KiCad verified all three pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 580 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
