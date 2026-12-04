# Auxiliary disconnect timer input

E_U20 pin 5 connects to E_C61 through E_C65 on a 4.63 mm, 0.20 mm backside trace. E_C59 moves 0.50 mm toward the top of the board to open the route. Its 0.20 mm supply and ground leads reconnect to their original terminals. The incoming auxiliary supply retains its 0.40 mm width. The minimum bend across all four branches is 150.9°. No vias are added. [Routing geometry](layout.json)

In6 ground backs the full width of every branch. The exposed supply lead measures 0.70 mm and the exposed ground lead measures 0.23 mm. The corresponding lengths in revision 650 were 0.65 mm and 0.12 mm. Both original ground vias remain in the decoupling path. [Return and decoupling geometry](return.json)

E_U20 is the nearest modeled body at 0.325 mm. The closest same-side courtyard gap measures 0.335 mm. The paired assembly capture includes the translated E_C59 body and outline. [Mechanical clearance](mechanical.json) · [Paired placement](placement.json)

KiCad verifies 269 open connections, zero design-rule violations and zero schematic-parity differences. The independent refill reproduces the saved copper. Restoring the original capacitor position and traces reproduces all 465 prior zone layers and every prior physical pad group. Both isolated-reference schematic warnings match revision 650. The drill export contains 2,153 holes, and all drill edges clear the plotted solder-mask and paste openings. [Connectivity](connectivity.json) · [Timer-only cut](net-cut.json) · [Reversal](reverse.json) · [DRC](drc.json) · [Drill export](drill-export.json) · [Mask and paste](openings.json) · [Previous power board](../two-board-negative-regulator-set-650/README.md)
