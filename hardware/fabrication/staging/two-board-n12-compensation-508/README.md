# Negative 12 V pass-transistor compensation

N_R87 and N_C52 now sit on the underside of the board near the pass transistor. The gate branch runs 7.62 mm from N_R87 to the gate network, the series connection runs 9.09 mm between the parts, and the capacitor return runs 12.59 mm to source copper. The three 0.26 mm traces use existing copper connections and add no vias. [Routing geometry](layout.json) · [Named pad connectivity](connectivity.json)

In6.Cu ground covers the three B.Cu traces. The closest other-net trace is 0.25 mm away. Both footprints clear the strain-post courtyards, with at least 2.75 mm between their modeled component envelopes and a mounting-hole edge. The assembly capture includes both new positions. [Reference-plane check](reference-review.json) · [Clearances](clearance.json) · [Placement review](placement.json)

KiCad reports 461 open connections, zero geometry or schematic parity violations, and two inherited isolated-reference ERC warnings. The saved copper fills reproduce. Loaded startup and gate-response measurements remain open. [DRC](drc.json) · [ERC](erc.json)
