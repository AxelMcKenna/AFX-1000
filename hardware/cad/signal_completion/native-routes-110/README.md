# Left ADC buffer connection

A_U103 pin 1 now reaches A_R101 pin 1. The new 0.20 mm buffer trace runs 55.23 mm across In3.Cu, In2.Cu and F.Cu. Reassigning one existing via and adding two buffer vias shortened the first trial by 13.54 mm. A separate via reconnects the left feedback network. KiCad confirms the intended pad groups joined, with zero geometry violations and zero ERC findings. Nineteen connections remain open, covering the LED serial link and 18 driver outputs. Schematic parity still flags the missing ES9292QPRO footprint at A_U201. [First trial](../left-adc-buffer-trial-01/README.md) · [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json)

**Placement.** A_R101 and A_R103 exchange positions. Their modeled bodies occupy the same two envelopes and preserve the 0.31 mm body gap. Both remain on the front. The installed-envelope comparison uses power revision 500. [Resistor measurements](component-placement.json) · [Paired board check](placement.json)

**Return paths.** The adjacent ground planes cover all eight changed trace sections outside terminal via clearances. At the three buffer vias and the feedback via, the nearest ground via contacting both reference layers lies 0.84 to 2.30 mm away. Three existing same-net copper features lose small ground projections at the new terminals, up to 0.101 mm² per feature. [Trace geometry](layout.json) · [Plane measurements](reference-review.json) · [Transition measurements](transitions.json)

**Analog review.** The buffer parallels the bypass startup timing trace for 5.85 mm with a minimum edge gap of 0.299 mm. Startup coupling and analog settling still require qualification. The right-channel and ADC reference review from revision 109 also applies. [Adjacent traces](adjacency.json) · [Right-channel review](../native-routes-109/README.md)

The four modeled 96 mA LED header drops match revision 109 at both mesh resolutions. All 1,238 via drills clear the plotted mask and paste openings by at least 0.1026 mm. [Supply comparison](supply-comparison.json) · [Via openings](../../../fabrication/staging/two-board-via-assembly-review-01/README.md)
