# Digital 5 V source probe

P_J3 pin 1 connects to the P_J23 stud with a 7.34 mm front-layer trace, 0.80 mm wide, with no vias. P_J3 is the probe header. P_J23 carries the operating digital positive link. Connections from the source to the stud still require routing. [Route](layout.json) · [Distribution connector assignments](../../../electronics/power_distribution/p03/README.md)

A 1.00 mm wide, 3.31 mm long ground connection bonds the reference beneath the trace to the existing In1.Cu plane. The trace has ground coverage outside the header pad clearance. The checks found no loss of coverage under existing copper and no change to the supply pours. [Return path](trace-reference.json) · [Ground bond](probe-ground-bond.json) · [Plane comparison](plane-review.json)

KiCad reproduced the saved fills and verified the stud-to-header connection. The power board has 379 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Mask and paste](openings.json)
