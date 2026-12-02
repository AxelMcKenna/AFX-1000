# Negative 19 V overvoltage status

E_R63 pin 1 connects to N_J1 pin 9 on the negative-startup protection header. The 228.08 mm status route uses In3.Cu with a short section on B.Cu. Removing either of its two signal vias disconnects the header from the resistor. [Route](layout.json) · [Connectivity tests](bias-cut.json)

The traces have adjacent ground coverage outside terminal antipads. Both transitions use existing ground bonds, at distances of 0.85 mm and 0.85 mm. [Ground contacts](ground-corridor.json) · [Plane comparison](plane-review.json)

KiCad reproduced the saved fills. The power board has 373 open connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Mask and paste](openings.json)
