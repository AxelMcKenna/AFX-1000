# Positive 12 V disconnect gate feed

E_U3 now drives both MOSFET gates through E_R17. The new 9.17 mm, 0.26 mm trace joins E_Q6 pin 2 to E_R18 pin 1 across the front and back copper layers through one 0.30 mm drill. The E_R18 pull-down and E_U3 return reach the common sources of E_Q5 and E_Q6. [Native pad groups](gate-pairs.json) · [Source pad contacts](source-copper.json)

The via introduces one clearance opening on each inner DC-input sheet. The sheet comparison measures all pairs of plated contacts before and after the change on 0.25 mm and 0.18 mm meshes. Across 253 terminal pairs per sheet the largest modeled increase was 25.9 µΩ. On In2.Cu the refill also removes 0.00195 mm² along the adjacent pour boundary within 1.14 mm of the new via. Both sheets remain continuous. [Copper changes](plane-review.json) · [DC sheet comparison](dc-plane-comparison.json)

KiCad 10.0.8 reports 522 open connections, zero geometry violations and zero schematic parity findings. Repeating the zone refill reproduces the saved fills. The negative 19 V isolated driver still needs its feed and common-source return. Switching timing and loaded rail operation remain unverified. [Connectivity](connectivity.json) · [Design-rule report](drc.json) · [Isolation review](isolation-midlines.json)
