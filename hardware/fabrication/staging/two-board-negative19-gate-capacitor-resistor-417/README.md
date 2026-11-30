# Negative 19 V gate-capacitor resistor

E_R15 now sits on the front beside E_Q4 and E_C7. The 15 kΩ resistor connects the negative 19 V output group at E_Q4 to the 10 pF C0G capacitor at E_C7. The two 0.20 mm front traces measure 1.59 mm and 2.06 mm and stay over the adjacent In1.Cu ground. [Trace geometry](layout.json) · [Placement and clearances](component-placement.json) · [Ground coverage](plane-review.json)

An independent KiCad refill reproduced the saved copper. The connectivity comparison verified exactly two pad-group joins, leaving 647 open connections on the power board. The geometry and schematic parity checks passed, and both layouts matched the enclosure placement model. The power schematic retains two isolated-reference ERC warnings. Switching behavior under load still requires bench measurement. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Enclosure placement](placement.json)
