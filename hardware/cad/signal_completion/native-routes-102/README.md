# Right-channel ADC common-mode voltage

A_U102 pin 2 now reaches A_D102 pin 3 and A_R129 pin 2 on VOCM_R. The connection uses one 0.60 mm via with a 0.30 mm drill. Local detours on ADC_RP, ADC_LN and INPUT_ENABLE make room for the via. Each detour stays on its original layer. [Route coordinates](layout.json)

The front common-mode trace leaves the nearby amplifier copper-pour keepout intact. Across the interruption in In1.Cu, an In4.Cu ground extension provides a continuous return with no intervening signal or power copper beneath that section. An existing ground via 1.96 mm from the new signal via joins In1.Cu to the In4.Cu extension. The back trace and the three detours have continuous adjacent ground outside the signal-via clearance. The post-refill comparison checks the original copper for loss of reference and records the length change on each detour. Loaded analog behavior still needs measurement. [Reference checks](plane-review.json)

The board has 27 open connections. KiCad verified the intended pad-group join, the independent zone refill, zero geometry violations, and zero schematic ERC findings. A_U201 still needs the ES9292QPRO footprint to match the schematic. The component placements match the enclosure capture. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
