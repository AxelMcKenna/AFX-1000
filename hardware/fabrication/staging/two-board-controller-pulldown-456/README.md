# Negative 19 V controller pull-down

The 47 kΩ resistor N_R60 now sits near the negative 19 V controller and its digital isolator. A short rear-layer trace joins pin 2 to the PWR_N19_SOURCE copper shared by the controller and N_U19 pin 4. The controller-on side of N_R60 remains open.

KiCad verified the intended pad groups and repeatable copper fills. Power has 552 remaining opens. [Placement](component-placement.json) · [Connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
