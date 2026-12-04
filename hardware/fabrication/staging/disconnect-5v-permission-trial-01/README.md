# Disconnect 5 V permission route

This revision 644 routing trial connects E_U12 pin 4 to E_U11 pin 8 on the OK_5 net. A 0.23 mm trace runs 4.40 mm on the back, 33.06 mm on In2 and 1.08 mm on the front. Two 0.60 mm vias have 0.30 mm drills. All components retain their placement.

KiCad reports 275 open connections, zero geometry violations and zero schematic-parity differences. The whole-board refill preserved the physical pad partitions and changed four ground fields. The 33.06 mm inner section has adjacent ground between its via clearances. The final 1.08 mm front section has a gap in its adjacent ground return. The trial remains under review for that return path. [Physical groups](saved.json) · [Refill comparison](comparison.json) · [Ground coverage](ground.json)

The patch applies to a copy of the revision 644 board with SHA-256 `de7ccb8280f1967ee80a8c070e4ba4117e9a23ffd012f7e1a665ec67b8526225`. Running `git apply` on the patch in the copy’s project directory reproduces the refilled PCB with SHA-256 `91c448cc3d3d2bec60227bccd2ef8b13e984d98237a20f641a094f72f803879b`. Forward and reverse patch application reproduced both files byte for byte. [Board patch](ok5.patch)
