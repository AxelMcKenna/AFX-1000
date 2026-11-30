# Rail divider placement and routing

The layout places each relocated divider resistor beside its sense or reference connection. P_R313 pin 2 now reaches the negative supply through N_R63 pin 2. Component and mounting-hole gaps are recorded in the placement report.

| Joined pads | Net | Length (mm) |
| --- | --- | ---: |
| E_R67:2 to E_U9:9 | /E_rail_disconnect/P12_OV_REF | 0.56 |
| M_R7:2 to M_R8:1 | /M_rail_monitor/P19_OV_SENSE | 1.05 |
| E_R49:2 to E_R50:1 | /E_rail_disconnect/N19_INPUT_MID | 1.49 |
| P_R313:2 to N_R63:2 | PWR_N19_SOURCE | 23.17 |

KiCad verified the expected pad groups, repeatable copper fills, zero geometry violations and zero schematic parity issues. The power board has 558 remaining opens. [Placement](component-placement.json) · [Connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
