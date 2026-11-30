# Auxiliary logic supplies

The 2.5 V rail now reaches N_U36 pin 14 and N_U13 pin 8. Both branches use 0.32 mm copper and one through via. The same-layer review found no parallel runs of 2 mm or longer within 0.80 mm edge clearance and 10 degrees of another signal or power trace. [Adjacent copper](adjacency.json) The regulator reaches 222 of its 230 assigned pads, with five open connections remaining on this rail. [Regulator connectivity](rail-connectivity.json)

| Net | Joined pad groups | Trace length (mm) |
| --- | --- | ---: |
| PWR_V2V5_AUX | N_U36:14 to N_C64:1 | 5.62 |
| PWR_V2V5_AUX | N_U13:8 to N_R1:1 | 12.00 |

KiCad verified both supply pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 574 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
