# Negative 12 V output overvoltage status

The TLV1824 output at N_U15 pin 13 now drives the existing group containing N_U44 pin 2 and the 10 kΩ pull-up N_R55 pin 2. The route uses 0.30 mm copper and two through vias. The same-layer review found no parallel run of 2 mm or longer within 0.80 mm edge clearance and 10 degrees of another signal or power trace. [Adjacent traces](adjacency.json) N_U43 pin 10 is a separate open connection on this status net.

| Net | Joined pad groups | Trace length (mm) |
| --- | --- | ---: |
| /N_negative_startup_protection/N12_OUTPUT_OV_GOOD | N_U15:13 to N_R55:2 | 69.57 |

KiCad verified the input pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 578 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
