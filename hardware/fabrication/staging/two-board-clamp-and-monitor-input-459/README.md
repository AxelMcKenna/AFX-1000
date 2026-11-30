# Negative rail clamp and monitor input

N_R14 now reaches pin 1 of the existing N_J5 gate/common interface over 15.59 mm of rear copper. The 0.30 mm gate trace follows the common return connected to N_U12 pin 6 and N_J5 pin 2. The recorded close parallel section is between this gate trace and its return. Selection of the physical N_J5 interface remains open.

The 100 kΩ precision input resistor M_R102 now sits beside the negative 19 V monitoring amplifier feedback network. Pin 2 reaches the group shared by M_U5, M_C33 and M_R103. Its rail-side connection remains open.

| Connection | Length (mm) |
| --- | ---: |
| N_R14:1 to N_J5:1 | 15.59 |
| M_R102:2 to M_C33:2 | 1.08 |

KiCad verified the intended pad groups and repeatable copper fills. Power has 544 remaining opens. [Placement](component-placement.json) · [Connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [Parallel traces](adjacency.json) · [DRC](drc.json)
