# Negative-bias reference and startup sense

The left negative-bias undervoltage reference connects M_R52 pin 2 to the divider and filter at M_U3 pin 4. The 46.20 mm trace uses two signal vias. The 69.41 mm negative 19 V sense trace connects N_J1 pin 11 to N_R36 pin 1. The sense group at E_C27 remains separate. [Layout](layout.json) · [Pad groups](connectivity.json)

Ground covers both routes outside their terminal antipads. The nearest ground connections at the three signal vias are 1.17 mm, 0.96 mm and 1.24 mm away. In5 ground divides into six affected regions. Each reaches the main In1 and In6 planes through a plated contact. [Reference return](ground-corridor-0.json) · [Startup sense return](ground-corridor-1.json) · [Ground contacts](ground-transfers.json)

Both DC input sheets retain their connected contact pairs at each width from 0.5 to 8 mm tested. The local width checks at the new vias retain the same connections. The largest modeled change in contact-to-contact resistance is 252.4 µΩ. [Local widths](inlet-sheet.json) · [Global widths](global-widths.json) · [Sheet resistance](dc-plane-comparison.json)

KiCad reports 350 open connections, zero geometry or schematic parity violations, and two existing ERC warnings on negative-source isolators. An independent refill reproduced the saved copper. Manufacturing and loaded performance qualification remain open. [Design rules](drc.json) · [Electrical rules](erc.json)
