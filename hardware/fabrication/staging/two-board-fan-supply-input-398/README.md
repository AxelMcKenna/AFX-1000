# Fan supply input

A 12.97 mm trace on In5.Cu connects pin 1 of the 5 V supply connector F_J201 to the existing via feeding F_C301, F_C402 and the TPS2553 switch F_U401. The trace is 0.65 mm wide and adds no vias. A continuous In6.Cu ground region covers the route outside the two terminal clearances. The refill reproduced the saved copper. One In5.Cu ground zone changed by less than 0.000001 mm² in each direction. [Route](layout.json) · [Copper checks](plane-review.json)

KiCad verified the intended pad-group join, leaving 691 open connections. Geometry and schematic parity checks pass. The power schematic retains two isolated-reference ERC warnings. The paired footprints match the enclosure capture and copper clears the surveyed isolation-package midlines. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Isolation survey](isolation-midlines.json)
