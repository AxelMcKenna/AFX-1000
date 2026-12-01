# Right bias monitor sense connection

A 0.26 mm route connects the NBIAS_R_INV inputs of the undervoltage and overvoltage dividers at M_R62 and M_R67. The feedback network at the output of M_U5 pin 14 still needs a connection to these dividers. KiCad confirms the divider connection and reproduces the saved zone fill. [Native connectivity](connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| NBIAS_R_INV | M_R62:1 to M_R67:1 | 39.00 mm |

The sense trace has continuous adjacent ground outside the signal via antipad. A new ground via connects In6.Cu to In1.Cu at the transition from the back to the front copper layer. The maximum spacing from a signal via to a ground via where the reference changes is 0.86 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 0.28 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 492 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
