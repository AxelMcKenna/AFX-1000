# Negative 12 V ramp capacitor bank

N_C47 and N_C48 now join the other seven 100 nF ramp capacitors on N12_CR_TOP. The 21.34 mm route uses 0.50 mm copper on F.Cu and In2.Cu. Both layers reference In1.Cu ground, including at the two through-via transitions. The post-protection rail still needs to reach the return side of N_C47 and N_C48. [Route geometry](layout.json) · [Reference copper and lengths](local-sense.json)

The ground and supply planes were refilled and checked against the prior revision. Across all four mask and paste plots the minimum via-drill edge clearance is 0.120 mm. The largest modeled change in DC-input sheet resistance across 253 port pairs per sheet at two mesh pitches is 0.00 µΩ. [Plane review](plane-review.json) · [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

KiCad confirms one new pad-group connection and reproduces the saved fill. The power board has 504 open connections, zero geometry or schematic-parity findings and two existing isolated-reference ERC warnings. The signal board has 21 open connections. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
