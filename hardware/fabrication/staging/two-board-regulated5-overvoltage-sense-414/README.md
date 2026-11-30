# Regulated 5 V overvoltage sense divider

A 17.65 mm branch connects E_R73 pad 2 to E_R74 pad 1 and the existing network at E_C32 and comparator E_U10. All four sense-node pads now share one copper network. The two 0.65 mm vias have 0.30 mm drills. Each transition has a ground via connecting its reference regions within 2.44 mm. [Route geometry](layout.json) · [Ground coverage](plane-review.json)

KiCad verified the intended pad-group join, leaving 654 open power-board connections. Geometry and schematic parity checks passed, the independent refill reproduced the saved zones, and the isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. Both board placements match the enclosure capture. Loaded protection thresholds remain unverified. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Isolation survey](isolation-midlines.json)
