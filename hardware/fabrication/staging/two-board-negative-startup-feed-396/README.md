# Negative startup feed resistors

The 0.20 mm front-layer trace connects N_R73 pad 2 to N_R74 pad 1 in the N12 feed. It runs 18.29 mm between the two 402 Ω resistors and adds no vias. The saved copper fills match the parent board. [Route](layout.json) · [Copper checks](plane-review.json)

KiCad verified the intended pad-group join, leaving 693 open connections. Geometry and schematic parity checks pass. The power schematic retains two isolated-reference ERC warnings. The paired footprints match the enclosure capture and copper clears the surveyed isolation-package midlines. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Isolation survey](isolation-midlines.json)
