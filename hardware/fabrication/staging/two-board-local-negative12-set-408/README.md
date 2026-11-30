# Negative 12 V regulator set resistor

P_R39 now sits beside its set-node bypass capacitor, P_C55, on the back of the power board. A 1.080 mm, 0.20 mm wide trace connects pad 1 of both parts on B.Cu over continuous In6.Cu ground. The connection uses no vias. The resistor’s other pad still needs its N12_RMID connection. [Trace geometry](layout.json) · [Ground coverage](plane-review.json)

The receiving model places P_R39 at (285.500, 144.325) mm with 180° rotation. The model preserves the full original 1.62 mm height allowance on the back side. Its nearest modeled component is P_C30, with a 0.265 mm gap. This is a nominal fit check, with supplier heights and assembly tolerances still open. [Placement change](component-placement.json) · [Paired-board placement check](placement.json)

KiCad verified one pad-group join, leaving 661 open power-board connections. Geometry and schematic parity passed. An independent refill reproduced the saved zones. The isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)
