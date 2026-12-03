# Digital overvoltage comparator output

A 10.31 mm trace connects E_R82 pin 2 to the E_R81 overvoltage output group. One through-via takes the trace from the front to In3.Cu. The ground via serving both reference planes is 2.15 mm away. Removing the signal via in a test copy restores the original pad groups. [Layout](layout.json) · [Cut test](comparator-cut.json) · [Ground return](ground-corridor.json)

The adjacent ground planes cover both trace sections. The supply pours retained their areas and connected regions. The new clearance in the ground pours preserves the coverage of existing traces within the polygon comparison tolerance. [Filled copper](planes.json)

KiCad reproduced the saved fills and reports 360 open connections, zero geometry or schematic-parity violations and two inherited negative-source ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Manufacturing openings](openings.json)
