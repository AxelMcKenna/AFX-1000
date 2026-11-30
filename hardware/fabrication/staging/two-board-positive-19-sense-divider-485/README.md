# Positive 19 V overvoltage sense divider

E_J1 pin 1 now feeds the 143 kΩ E_R56, 3.3 kΩ E_R57 and 10 kΩ E_R58 divider that supplies the TLV1824 comparator at E_U9 pin 4. E_R56 and E_R57 sit on the back of the board alongside E_R58. The distance from E_R57 pad 2 to E_R58 pad 1 falls from 114.28 mm to 2.10 mm. From the sensed rail to ground the divider draws approximately 122 µA at 19 V. [Route geometry](layout.json) · [Pad and copper measurements](local-sense.json)

The dedicated sense feed uses 27.50 mm of 0.26 mm copper on In5.Cu and B.Cu. The signal via and both trace segments share the In6.Cu ground reference. The midpoint and comparator-side connections together use 3.69 mm of backside copper. The new traces have continuous adjacent ground outside the through-hole clearances. [Return paths](local-sense.json) · [Trace spacing](adjacency.json) · [Plane review](plane-review.json)

The closest overlapping-height component bodies are E_R57 and E_R58, 0.37 mm apart. Across the four mask and paste plots the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across all 253 contact pairs per sheet at both grid pitches is 0.00 µΩ. [Placement](component-placement.json) · [Paired assembly comparison](placement.json) · [DC sheet comparison](dc-plane-comparison.json)

KiCad verifies three new pad-group joins and reproduces the saved fill. The power board has 510 open connections, zero geometry or schematic-parity findings, and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
