# Auxiliary comparator pull-ups

E_R82 and E_R87 now connect directly to the 2.5 V auxiliary supply group, bringing the regulator output to 226 of 230 assigned pads. E_R82 pin 1 sits on existing front copper. On the rear face a 1.06 mm trace feeds E_R87, and a 0.29 mm trace connects its second pad to REF_LOW_OK. E_R82 pin 2 still needs its 5V_DIG_OV_OK connection. [Pad groups](pullup-connections.json) · [Layout](layout.json)

The nearest component bodies are 0.32 mm from E_R82 and 0.28 mm from E_R87. Copper fills retained their original areas, and ground covers both new traces. KiCad reproduced the saved fills and all intended pad groups. [Component positions](component-placement.json) · [Courtyards](courtyard-proof.json) · [Plane comparison](planes.json) · [Connectivity](connectivity.json)

KiCad reports 361 open power-board connections, zero geometry or schematic parity violations and two inherited electrical warnings on the negative-source isolators. Full routing, enclosure fit and manufacturing qualification remain open. [DRC](drc.json) · [ERC](erc.json) · [Via clearances](openings.json)
