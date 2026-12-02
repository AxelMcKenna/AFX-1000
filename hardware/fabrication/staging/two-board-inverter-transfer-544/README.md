# Negative converter switch to transfer capacitor

P_U13 pin 6 connects to P_C63 pin 1 on the front copper. The 4.09 mm trace leaves the regulator pad at 0.26 mm width for 0.09 mm and widens to 0.65 mm for the remaining distance. The return from rectifier P_D4 pin 1 to the regulator ground pad runs 3.83 mm on the front copper without a via. P_L7 pin 2 remains open on this switch node. [Diode return](inverter-diode-return.json) [Routing](layout.json) · [Ground coverage](trace-reference.json)

The positive output capacitor P_C66 has a local ground via. One nearby ground via moved to make room for the negative switch trace. The measured P_C66-to-regulator ground path uses two vias and 11.05 mm of planar copper, down from 11.60 mm. KiCad reproduced the fills and confirmed the intended pad groups. The power board has 387 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. [Return path](output-capacitor-return.json) · [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)

The paired placement matches the assembly capture. Nominal through drills clear the plotted solder-mask and paste openings. Installed fit and loaded converter operation remain unverified. [Paired placement](placement.json) · [Plotted openings](openings.json) · [Previous converter layout](../two-board-boost-rectifier-543/README.md)
