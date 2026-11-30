# Rail monitor reference supply

An 11.77 mm front-layer trace connects the 10 µF reservoir capacitor M_C50 to the 5 V input of the REF5025 reference M_U6. Its local input bypass capacitor M_C38 remains connected. The new trace is 0.20 mm wide and adds no vias. The saved copper fills match the parent board. [Route](layout.json) · [Copper checks](plane-review.json)

KiCad verified the intended pad-group join, leaving 692 open connections. Geometry and schematic parity checks pass. The power schematic retains two isolated-reference ERC warnings. The paired footprints match the enclosure capture and copper clears the surveyed isolation-package midlines. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Isolation survey](isolation-midlines.json)
