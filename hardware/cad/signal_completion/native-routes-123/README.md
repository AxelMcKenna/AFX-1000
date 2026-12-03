# LED driver channel 13

LED_13 connects D_J3002:11 and D_U3001:18. The driver fanout reroutes LED_15, LED_16, LED_22, CONTROL_07, CONTROL_10, CONTROL_11 and LINK_ARMED. Opening one conductor on each of these eight nets separated its pad groups. KiCad reproduced the saved zone fills and verified every other named pad group. [Layout](layout.json) · [Native connectivity](native-review.json) · [Cut tests](channel-cut.json)

At the layer changes the farthest ground via serving both reference planes is 3.90 mm from the signal via. Ground coverage at the edge of a retained LED_08 trace changed by less than 0.00001 mm². Its centerline retained its previous coverage. The modeled drop at each 5 V header changed by less than 0.001 mV on both grids with four 96 mA loads. [Reference planes](reference-review.json) · [Retained trace](pad-review.json) · [Header loads](supply-comparison.json)

Eleven LED channels and SERIAL_0 remain open. KiCad reports zero geometry violations and zero schematic ERC violations. A_U201 still needs the ES9292QPRO footprint. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
