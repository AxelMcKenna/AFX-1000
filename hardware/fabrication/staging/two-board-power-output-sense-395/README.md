# Positive regulator output sense

The RAW_P17 connection from output capacitor P_C66:1 to feedback resistor P_R44:1 also feeds the parallel 68 pF capacitor P_C73. The 15.80 mm sense trace uses front copper and In2.Cu, with a continuous In1.Cu ground reference outside the two via clearances. The closest ground vias on that reference are 0.89 mm and 1.84 mm from the signal vias. [Route](layout.json) · [Copper and reference checks](plane-review.json)

KiCad verified one pad-group join, leaving 694 open connections. Geometry and schematic parity checks pass. The power schematic retains two isolated-reference ERC warnings. The paired footprints match the enclosure capture and copper clears the surveyed isolation-package midlines. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Isolation survey](isolation-midlines.json)
