# Digital 5 V overvoltage sense divider

The 31.6 kΩ resistor E_R78 now senses the same digital 5 V source as E_C44. Its dedicated 33.08 mm branch reaches source copper on B.Cu through In5.Cu and two vias. The 10 kΩ low-side resistor E_R79 returns to a nearby ground via. At nominal 5 V the divider draws about 120 µA. [Routes and footprint positions](layout.json)

E_R79 pad 1 is 5.58 mm from comparator E_U10 pin 6, down from 37.67 mm. Its 8.17 mm trace joins the comparator input and E_C33 filter. The F.Cu to In5.Cu transition has a ground via within 2.49 mm connecting the In1.Cu and In6.Cu references. In5.Cu and B.Cu share the In6.Cu reference at the second transition. [Pad contacts and copper coverage](local-sense.json) · [Ground and supply plane changes](plane-review.json)

The smallest body clearance for the two moved resistors is 0.30 mm. Across the four mask and paste plots the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at two grid pitches is 2.86 µΩ. [Component envelopes](component-placement.json) · [Paired assembly comparison](placement.json) · [DC sheet comparison](dc-plane-comparison.json)

KiCad reproduces the saved copper fill and confirms two new pad-group connections. The power board has 506 open connections, zero geometry or schematic-parity findings and two existing isolated-reference ERC warnings. The signal board has 21 open connections. [Native connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
