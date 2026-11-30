# Left ADC common-mode sense

A_R110 pad 2 now connects to A_R112 pad 2 and the summing node at A_U104 pin 6. The 44.33 mm route uses two through-vias and In3.Cu between short front-layer traces. The other 10 kΩ sensing resistor, A_R111, still needs its connection to this node. [Route](layout.json)

A local detour on the back keeps FINAL_ENABLE clear of the new via. KiCad verified the original pad connections on that net and continuous adjacent ground coverage for the detour and the sense traces outside the via clearances. The nearest ground vias on the inner trace’s reference region are 3.54 mm and 1.56 mm from its two transitions. The saved zone fills reproduce. [Copper and connectivity checks](native-review.json)

The board has 28 open connections. KiCad reports zero geometry violations and zero schematic ERC findings. The missing ES9292QPRO footprint for A_U201 remains the schematic-parity finding. Component placements match the enclosure capture. Loaded analog behavior and assembly qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
