# Negative 19 V bias-valid indication

N_U42 pin 13 now connects to N_J1 pin 16. The 0.26 mm indication trace uses the front and In3.Cu layers over 137.61 mm. Removing the new signal via from a test copy separates the header and driver. [Routing](layout.json) · [Cut test](bias-cut.json)

A ground via 4.00 mm from the signal via joins the In1.Cu and In4.Cu reference copper. On each layer the same filled ground region touches the stitch and covers its trace outside terminal clearances. [Return path](ground-corridor.json) · [Plane comparison](plane-review.json)

The power board has 376 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json) · [Mask and paste](openings.json)
