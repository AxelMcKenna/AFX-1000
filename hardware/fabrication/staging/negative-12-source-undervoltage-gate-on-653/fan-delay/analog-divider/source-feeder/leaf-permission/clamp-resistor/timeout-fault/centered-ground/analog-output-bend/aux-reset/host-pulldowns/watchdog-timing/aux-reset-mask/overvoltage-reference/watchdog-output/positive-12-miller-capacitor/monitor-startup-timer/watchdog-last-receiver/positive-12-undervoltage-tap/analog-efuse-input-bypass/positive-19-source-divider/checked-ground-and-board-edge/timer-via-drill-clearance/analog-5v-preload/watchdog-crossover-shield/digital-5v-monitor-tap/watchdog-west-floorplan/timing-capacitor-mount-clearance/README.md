# Watchdog timing capacitor mounting clearance

N_C2 moves 3.10 mm toward the top of the board and 0.10 mm left. It clears the back courtyard on mounting hole H_NEW8 by 1.156 mm. The minimum gap across the nearby back courtyards is 0.235 mm at N_C60. The earlier placement check missed H_NEW8 because that front-side mounting footprint also defines a back courtyard. [Parent design-rule result](../drc-summary.json) · [Updated clearances](clearance.json)

The watchdog timing connection uses 4.489 mm of back copper and no vias. N_C2 keeps its local ground via through a 1.598 mm trace. The adjacent 2.5 V branch follows 13.926 mm of copper around the capacitor. Its former segment was 3.689 mm long. In6.Cu ground covers the complete width of all three routes. The nearest unrelated copper is 0.214 mm away, and the nearest drill edge is 0.260 mm from the capacitor's bottom mask opening. [Route geometry and return checks](clearance.json)

The editable board retained the parent’s 224 open items and all physical pad groups after reopening. Three trace objects changed shape and six segments were added. Whole-board refill and strict design-rule checks are pending. This historical placement stage predates the LT3090 pad correction. [Editable project](power_protection.kicad_pro) · [Transfer geometry](patch.json)
