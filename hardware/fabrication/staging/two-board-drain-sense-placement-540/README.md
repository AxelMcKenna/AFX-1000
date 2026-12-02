# Negative rail drain-sense resistor placement

N_R88 pin 1 taps PWR_N12_POST_NF through an existing via on the back of the board. The new trace is 2.28 mm long. The opposite terminal remains open and its distance to the nearest assigned sense pad decreased from 56.38 to 18.25 mm. [Placement measurements](component-placement.json) · [Pad groups](branch-connectivity.json)

KiCad reproduced the fills and named pad groups. The power board has 392 open connections, zero geometry or schematic-parity violations and two inherited isolated-reference ERC warnings. The new branch adds no drill. [DRC](drc.json) · [ERC](erc.json) · [Trace reference](trace-reference.json)

The fitted model gives 0.390 mm clearance to the nearest modeled body. Supplier height tolerances and installed housing fit remain open. [Paired placement](placement.json)
