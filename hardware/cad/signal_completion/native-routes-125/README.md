# LED driver channel 65

LED_65 connects D_U3003 pin 22 to D_J3004 pin 7. The local fanout preserves LED_64, LED_66 and all six bypass-sense pads. The bypass-sense via moves 0.43 mm, giving the three driver outputs enough room to leave their pads. Removing a segment on each route separates its intended groups. [Layout](layout.json) · [Cut tests](channel-cut.json)

A shared ground via connects the reference planes near the driver. All six signal layer transitions are within 2.55 mm of a ground connection. The adjacent connected ground covers each new trace outside the terminal antipads. The antipads trim ground at the edges of D_U3003 pin 22 and D_U2003 pin 2. Both pad centers retain ground. [Ground returns](reference-review.json) · [Pad coverage](pad-review.json)

KiCad reports ten open connections, zero geometry violations and zero ERC violations. A_U201 still lacks its ESS footprint. The largest increase in modeled 5 V drop at the four headers under 96 mA loads is 0.00040 mV. Routing, assembly and manufacturing qualification remain open. [Design rules](drc.json) · [Independent refill](native-review.json) · [Header loads](supply-comparison.json)
