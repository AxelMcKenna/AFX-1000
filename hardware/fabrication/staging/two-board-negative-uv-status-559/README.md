# Negative 12 V undervoltage status

M_R43 pin 2 now connects to M_U9 pin 12 through a 79.12 mm, 0.21 mm trace. Removing either signal via opens this connection in KiCad. [Route](layout.json) · [Connectivity test](status-cut.json)

Ground vias 2.68 mm and 1.98 mm from the signal vias join the front and back reference planes. Both planes cover the routed sections outside the terminal clearances. The first signal via removes 0.0172 mm² of projected ground beneath its own resistor pad. The DC input planes on In2.Cu and In3.Cu remain continuous. [Return paths](ground-corridor.json) · [Pad coverage](terminal-return.json) · [Supply copper](reference-environment.json)

KiCad reproduced the saved fills and reported 370 open power-board connections, zero geometry or schematic parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Mask and paste](openings.json)
