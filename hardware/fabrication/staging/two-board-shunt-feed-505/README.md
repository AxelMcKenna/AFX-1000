# Negative 19 V shunt load-current feed

The 0.50 mm feed connects P_J2 pin 3 to the outer edge of N_R69 pin 1. An in-memory KiCad test cut the controller-reference trace at the opposite edge of the pad. The shunt remained connected to P_J2 pin 3 and N_J2 pin 1, and the controller-return pads separated. Three connections remain open on PWR_N19_SOURCE. [Shunt test](force-cut.json) · [Reproduce with KiCad Python](verify_shunt_feed.py) · [Named pad groups](branch-connectivity.json)

The route runs 153.96 mm over F.Cu, In2.Cu and In5.Cu with two 0.30 mm drilled vias. Its smallest included trace angle is 134.5°. At the 25 mA allocation, estimated trace drop is 7.37 mV assuming 18 µm copper at 20 °C. Via barrels, contacts and harness resistance are excluded. Loaded shunt accuracy remains to be measured. [Route geometry](layout.json) · [Clearance and resistance estimates](trace-reference.json)

Adjacent ground covers the route between terminal clearances. The new shunt via removes 0.113 mm² of In1.Cu ground beneath the outer edge of the same shunt pad. Other retained copper keeps its reference coverage. Ground region counts and filled supply copper match the preceding revision. [Local reference change](reference-overlap.json) · [Plane review](plane-review.json) · [DC-input model](dc-plane-comparison.json)

KiCad reports 468 open connections, zero geometry and schematic parity violations, and two inherited isolated-reference ERC warnings. The component envelopes, mounting holes and outline match the assembly capture. Routing and fabrication qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
