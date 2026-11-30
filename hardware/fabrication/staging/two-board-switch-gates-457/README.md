# Switch gate connections

The 2.01 mm gate connection between E_R10 and E_R9 completes the 20 MΩ gate-to-source resistor on the negative 19 V switch. The positive 19 V series gate resistor E_R1 now sits beside the gate of E_Q2. N_R14 joins the negative 12 V clamp-gate copper connected to N_U12 pin 4. N_R13 joins the negative 12 V pass-clamp gate copper at N_U11. All four routes use surface copper.

| Connection | Length (mm) |
| --- | ---: |
| E_R10:1 to E_R9:2 | 2.01 |
| E_R1:2 to E_Q2:2 | 1.15 |
| N_R14:2 to N_U12:4 | 0.82 |
| N_R13:2 to N_U11:4 | 0.79 |

KiCad verified the intended pad groups and repeatable copper fills. Power has 548 remaining opens. [Placement](component-placement.json) · [Connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
