# MCU permit routing at the LED driver

A 2.943 mm trace on B.Cu connects LINK_MCU_PERMIT to its retained via. Replacing the B.Cu and In3.Cu detour removes a through via beside LED driver pin 22. In6.Cu provides continuous ground coverage along the new trace outside its terminal clearance. [Branch measurements](branch-review.json) · [Copper changes](layout.json) · [Reference-plane review](reference-review.json)

The saved fills reproduce and every named pad retains its previous connectivity. Fifteen LED connections and SERIAL_0 remain open. KiCad reports zero physical DRC and schematic ERC violations. The missing ES9292QPRO footprint at A_U201 remains the sole schematic-parity issue. [Connectivity](native-review.json) · [DRC](drc.json) · [ERC](erc.json)

The 1,237 through-via drills clear the plotted mask and paste openings by at least 0.1026 mm. The worst modeled LED header drop with four 96 mA loads is 5.23 mV on the 0.20 mm mesh and 4.95 mV on the 0.15 mm mesh. The paired placement comparison uses power revision 525. [Header load model](supply-comparison.json) · [Paired placement](placement.json)
