# Rail disconnect logic route

A 0.26 mm route connects output 4Y of AND gate E_U11 to input 2B of AND gate E_U12 on OK_REF on the power board. KiCad confirms the intended join and reproduces the saved zone fill. [Native connectivity](connectivity.json) · [Route geometry](layout.json)

| Net | Connected pad groups | Length |
| --- | --- | ---: |
| OK_REF | E_U11:11 to E_U12:5 | 36.14 mm |

The two signal vias have continuous adjacent ground along their incoming and outgoing traces outside the via antipads. An existing ground via connects In1.Cu and In6.Cu at the transition to B.Cu. The maximum spacing from a signal via to a ground via where the reference changes is 0.84 mm. [Return-path measurements](local-sense.json) · [Plane changes](plane-review.json)

Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 port pairs per sheet at both mesh pitches is 0.00 µΩ. [DC comparison](dc-plane-comparison.json) · [Paired placement check](placement.json)

The power board has 498 open connections, zero geometry or schematic-parity violations and the two existing isolated-reference ERC warnings. The signal board has 21 open connections. [DRC](drc.json) · [ERC](erc.json)
