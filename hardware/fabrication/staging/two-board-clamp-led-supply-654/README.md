# Negative startup clamp LED supply and anode

The shared supply connects N_R4 pin 1 to the existing drive group. N_R11 now sits beside the N_U11 optocoupler. Moving the resistor reduced the anode pad separation from 115.55 mm to 2.96 mm and removed four segments at its previous location. The nearest courtyard is N_C50 at 0.185 mm. [Mechanical clearance](mechanical.json) · [Routed study](../clamp-led-supply-on-652/README.md)

The 140.56 mm distribution branch uses 0.32 mm copper. A 0.28 mm branch supplies the relocated resistor. At the supply junction the branch begins directly at the plated center. The seven added vias use 0.60 mm lands and 0.30 mm drills. [Copper references](reference-final.json) · [Global copper changes](fill-effects.json)

With both 499 Ω clamp resistors loaded at 10.03 mA each, the added distribution copper drops 5.45 mV to N_R4 and 6.18 mV to N_R11. The estimate uses a nominal 5 V source, minimum resistor tolerance, zero LED forward voltage, 85 °C copper and full-length via barrels. [Distribution voltage model](distribution-drop.json)

KiCad reports 262 open connections, zero design-rule violations and zero schematic-parity differences. An independent full refill reproduces all 465 saved zone layers. Cutting each receiver individually restores one open. Reversing both joins and the placement restores every original physical group and all 465 parent zone layers. The two original isolated-reference schematic warnings remain. [Connectivity](connectivity.json) · [Independent cuts and reversal](inverse.json) · [DRC](drc.json) · [ERC](erc.json) · [Project rule settings](strict-project.json)

The In5 ground area crossed by the distribution branch now has three regions. The regions retain 2, 3 and 10 plated connections to both main ground planes, respectively. The adjacent retained traces preserve their reference coverage. The seven new supply vias have a main-ground connection within 4.97 mm. [Ground bonds](split-bonds.json) · [Filled areas](fill-effects.json)

The native drill export contains 2,168 holes. [Drill export](drill-export.json) · [Mask and paste](openings.json) · [Paired placement](placement.json) · [Previous power board](../two-board-negative-translator-supplies-653/README.md)
