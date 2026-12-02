# Regulated 5 V undervoltage reference

M_R76 pin 2 connects the reference divider to M_U4 pin 4. The 17.14 mm trace runs on B.Cu and F.Cu with one through via. Removing that via disconnects the comparator input from M_R76. [Route](layout.json) · [Connectivity test](bias-cut.json)

A ground connection 0.92 mm from the signal via links the In6.Cu and In1.Cu reference regions. The nearest checked same-layer clock, switching or gate conductor is 6.44 mm away. The DC input fills remain continuous on In2.Cu and In3.Cu around the new via clearances. [Ground coverage](ground-corridor.json) · [Supply and neighbor measurements](reference-environment.json) · [Retained copper edges](retained-edges.json)

KiCad reproduced the saved fills and confirmed 371 open power-board connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Mask and paste](openings.json)
