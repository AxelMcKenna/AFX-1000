# Pass gate clamp and undervoltage reference

N_R13 pin 1 reaches the gate lead of the negative 12 V pass transistor N_Q2. The 15.28 mm route uses two 0.65 mm vias with 0.30 mm drills. The source connection for the clamp remains open.

The 374 Ω precision resistor M_R76 now sits near the V5_REG undervoltage comparator, M_U4. A 6.35 mm rear-layer trace ties pin 1 to the reference group containing M_R33. Pin 2 still needs its comparator connection.

The 2.5 V reference regulator reaches 3 of 18 pads, with 7 open reference connections. [Reference connectivity](rail-connectivity.json)

KiCad verified the intended pad groups and repeatable copper fills. Power has 542 remaining opens. [Placement](component-placement.json) · [Connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
