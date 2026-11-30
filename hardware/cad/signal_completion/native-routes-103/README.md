# Left-channel ADC common-mode sense

A_R111 pin 2 now joins the existing left-channel common-mode sense group. The new copper runs 3.34 mm on the back and 18.33 mm on In3.Cu. One 0.60 mm via with a 0.30 mm drill connects the layers. Local detours preserve the original layers and widths of ADC_RP, ADC_LN and the right-channel common-mode sense trace. [Route coordinates](layout.json)

An existing ground via 1.24 mm from the signal via joins the In4.Cu and In6.Cu returns. The checks cover the new traces, all three detours and the retained right-channel VOCM trace across its amplifier keepout. The independent refill reproduced the stored copper and the ground extensions added no isolated regions. [Ground-return checks](plane-review.json)

KiCad reports 26 open connections, zero geometry violations and zero schematic ERC findings. A_U201 still needs the ES9292QPRO footprint to match the schematic. The component placements match the enclosure capture. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
