# ADC data link to the processor

LINK_ADC_DATA now connects A_J203 pin 4 to D_U1001 pin 32. The 61.56 mm route uses 0.20 mm tracks and four 0.60 mm vias with 0.30 mm drills. Five local detours retain the layers and widths of the LED and processor supply traces. [Route coordinates](layout.json)

Two transitions share a continuous ground plane. The two changes of reference plane have ground vias 0.84 mm and 2.05 mm away. The native refill confirms ground coverage outside the four via clearances and the two through-hole terminal clearances. It preserves ground under the retained traces and the right-channel common-mode sense route. [Ground-return checks](plane-review.json)

KiCad reports 25 open connections, zero geometry violations and zero schematic ERC findings. A_U201 still needs the ES9292QPRO footprint. Data timing and signal integrity require verification on the assembled boards. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
