# LED driver channel 57

LED_57 connects D_U3003 pin 14 to D_J3005 pin 10. The neighboring LED_56 and LED_58 fanouts and the LINK_INPUT_READY connection between D_J1004 and D_J1007 were rerouted. Opening one conductor in each of those four nets separated its intended endpoints. KiCad reproduced the saved fills and all other pad groups. [Layout](layout.json) · [Connectivity](native-review.json) · [Cut tests](channel-cut.json)

The two transitions between different reference planes have ground vias 1.85 mm and 2.58 mm away. In the driver fanout the via clearances remove 0.00163 mm² of ground beneath the edge of the LED_55 trace and cross 0.042 mm of the LED_56 trace centerline near its layer change. The LED_56 driver pad retains 97.05% ground coverage. The largest uncovered area on the newly routed traces outside their terminal clearances is 0.000046 mm². [Ground coverage](reference-review.json) · [Affected copper](pad-review.json)

With all four headers drawing 96 mA each, the highest estimated 5 V copper drop changes from 5.516 to 5.551 mV on the 0.20 mm mesh and from 5.194 to 5.275 mV on the 0.15 mm mesh. These estimates exclude connector and cable resistance. [Supply comparison](supply-comparison.json)

Twelve LED channels and SERIAL_0 remain open. KiCad reports zero geometry violations and zero schematic ERC violations. A_U201 still needs the ES9292QPRO footprint. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
