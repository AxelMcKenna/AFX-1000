# Negative-rail protection resistor placement

N_R6 now joins the negative 19 V pass-clamp gate copper beside N_U5. E_R30, the 15 kΩ resistor in the negative 12 V gate ramp network, joins the protected rail at E_Q7. This location brings its second pad closer to E_C14. Both new connections use a single surface trace.

| Connection | Length (mm) |
| --- | ---: |
| N_R6:2 to N_U5:4 | 0.79 |
| E_R30:1 to E_Q7:3 | 1.37 |

KiCad verified the intended pad groups and repeatable copper fills. Power has 546 remaining opens. [Placement](component-placement.json) · [Connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
