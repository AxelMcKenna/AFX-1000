# LED driver serial data

SERIAL_0 connects D_U3001 pin 29 to D_U3002 pin 4. Its 39.16 mm of copper uses F.Cu, In3.Cu and 2 conventional 0.60 mm through vias with 0.30 mm drills. The minimum included corner angle on the serial route is 134.3 degrees. [Route geometry](channel-route.json) · [Trace bends](channel-bends.json)

KiCad reports zero open connections among all placed components and zero geometry or ERC violations. The independent refill reproduces every named pad group. Cutting the serial trace restores the single open between its two endpoints. The analog board section still requires A_U201, the ESS ES9292QPRO, with 41 assigned terminals on 30 nets. [DRC](drc.json) · [ERC](erc.json) · [Pad groups](native-review.json) · [Cut](channel-cut.json) · [Codec terminals](unplaced.json)

The two drivers and three surface resistors moved to make room for their pin escapes. The design capture incorporates all five revised envelopes. The input trace to the existing processor supply via retains its 1.0 mm width before its 0.60 mm terminal section. [Placement changes](component-adjustments.json) · [Mechanical freshness](placement.json)

Ground links restore reference copper between neighboring through vias. The receiver escape and the next segment meet on F.Cu. The driver-ground return uses a single through via beside the receiver. [Ground links](ground-rails.json) · [Ground bonds and clearances](ground-bonds.json) · [Removed stubs](removed-stubs.json) · [Rounded corners](fillets.json) · [Terminal entries](terminal-corners.json)

The adjacent-ground measurements cover the new serial traces, the neighboring LED channels and retained copper. Outside their own plated terminals, effective reference loss on retained centerlines is 0.000000 mm. The farthest edited transfer lies 4.74 mm from a ground via bonded to both reference planes. [Critical net coverage](critical-reference.json) · [Copper and transfer checks](reference-review.json)

The two-mesh model loads each LED header at 96 mA and each driver at 90 mA. Peak modeled header and driver drops are 11.478 mV and 12.729 mV. Revision 134 measured 11.430 mV and 12.680 mV. The 1,304 through vias clear the plotted mask and paste openings. KiCad exported 1,650 drills and retained the parent’s 21 intentional thermal-pad contacts. [Supply model](supply-comparison.json) · [Routing alternatives](supply-route-comparison.json) · [Mask and paste](openings.json) · [Land contacts](lands.json) · [Drills](drill-export.json)
