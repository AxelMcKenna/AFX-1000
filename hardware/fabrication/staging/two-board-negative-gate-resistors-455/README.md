# Negative 19 V switch gate resistors

E_R9, the 22 Ω series gate resistor, now sits beside the gate of E_Q3. E_R10, the 20 MΩ gate-to-source resistor, sits beside the common source of E_Q4. Each resistor uses a direct front-layer connection to its transistor. The drive side of E_R9 and the gate side of E_R10 still require routing.

| Connection | Length (mm) |
| --- | ---: |
| E_R9:2 to E_Q3:2 | 1.37 |
| E_R10:2 to E_Q4:1 | 1.51 |

KiCad verified the intended pad groups and repeatable copper fills. Power has 553 remaining opens. [Placement](component-placement.json) · [Connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
