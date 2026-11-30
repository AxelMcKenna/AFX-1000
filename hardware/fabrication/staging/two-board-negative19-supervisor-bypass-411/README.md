# Local bypass for the negative 19 V startup supervisor

N_C91 is the specified 100 nF bypass for N_U52. It now sits 2.30 mm from the supervisor, measured center to center, on the same face. Pad 1 connects to the existing auxiliary supply branch with 0.50 mm of new trace. Pad 2 connects to a 0.65 mm ground via through 0.38 mm of trace. Both routes have continuous In1.Cu ground coverage. The capacitor and supervisor ground vias connect to the same ground region. [Routing](layout.json) · [Ground coverage](plane-review.json) · [Mechanical change](component-placement.json)

KiCad verified that only the bypass ground pad joined a new group and that its supply pad retained its connection. The power board has 658 open connections. Geometry, schematic parity and the independent refill check passed. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)

The modeled capacitor height allowance was transferred to the front of the board. The physical enclosure and assembled supply impedance still need qualification. [Placement check](placement.json)
