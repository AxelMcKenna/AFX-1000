# Switch regulator reference capacitor

P_U1 pin 3 now connects to P_C11 pin 1 on the 1 V reference net. The 0.20 mm trace runs 5.72 mm on the front and 0.70 mm on the back. Its through via is 1.37 mm from a ground via that contacts both adjacent reference layers. [Route geometry](layout.json) · [Return path](trace-reference.json)

The nearby PWR_AGND via moved 0.095 mm. Its two back-layer traces retain their 0.25 mm and 0.80 mm widths. The reference trace has adjacent ground coverage outside its terminal clearance. Existing supply pours retain their geometry. [Plane comparison](plane-review.json) · [Existing copper coverage](reference-overlap.json)

KiCad reproduced the saved fills and confirmed one new pad-group join with every other group preserved. The power board has 382 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Mask and paste](openings.json)
