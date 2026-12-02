# Reset pull-down placement

D_R2001, the 100 kΩ LINK_CODEC_RUN pull-down, now sits on the back of the board beside D_U2001 pin 18. A 1.40 mm trace connects it to the existing reset via and a 1.59 mm trace returns it to ground. Relocating the resistor removes a 31.01 mm reset branch and two through vias, including the via beside the serial input of LED driver D_U3002. Both resistor lands and their traces have continuous ground reference outside terminal clearances. [Copper and land measurements](branch-review.json) · [Reference planes](reference-review.json)

The resistor stays on the same board face and retains its footprint. Its body envelope clears D_U2001 by 0.33 mm and the nearest mount hole by 5.64 mm. The paired assembly capture uses power revision 528. [Component clearance](component-fit.json) · [Paired placement](placement.json)

All prior pad groups and saved zone fills reproduce. Fourteen LED connections and SERIAL_0 remain open. Physical DRC and schematic ERC report zero violations. A_U201 still needs its ES9292QPRO footprint. All 1,239 through-via drills clear the plotted mask and paste openings by at least 0.1026 mm. At four 96 mA header loads, the worst modeled LED distribution drop is 5.52 mV on the 0.20 mm mesh and 5.19 mV on the 0.15 mm mesh. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Header load model](supply-comparison.json)
