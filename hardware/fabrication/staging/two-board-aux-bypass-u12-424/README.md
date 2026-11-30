# Auxiliary supply bypass at E_U12

E_C37, the 100 nF bypass capacitor for E_U12, now sits beside the logic gate on the back layer. A 3.47 mm trace connects its supply pad to E_U12 pin 14. The return reaches an existing ground via in 1.08 mm. Both traces are 0.30 mm wide. [Placement and clearance](component-placement.json) · [Copper geometry](layout.json) · [Ground coverage](plane-review.json)

The 2.5 V auxiliary regulator now reaches 220 of its 230 assigned pads. Seven connections remain open on this rail. KiCad reports 630 opens across the power board, zero geometry or schematic parity findings and the two existing isolated-reference ERC warnings. An independent refill reproduced the saved copper. [Auxiliary rail connectivity](rail-connectivity.json) · [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
