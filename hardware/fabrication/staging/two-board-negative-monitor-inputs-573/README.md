# Negative-rail monitor inputs

M_U1 pin 11 now connects to the negative 19 V overvoltage reference divider. M_R56 pin 2 connects to the left negative-bias overvoltage sense input at M_U3 pin 6. The two 0.21 mm routes are 21.75 mm and 39.30 mm long. Both use In5 and the front face. [Layout](layout.json)

Ground on In6 and In1 covers each trace outside its terminal antipads. The layer transitions have ground vias 1.56 mm and 2.53 mm away. The three affected ground regions on In5 connect to both main ground planes through 198, 58 and 2 plated contacts. The narrow region has two bonds spaced 11.04 mm apart. [Ground contacts](ground-transfers.json) · [19 V reference](ground-corridor-0.json) · [Bias sense](ground-corridor-1.json)

The DC input retains its connected port pairs at all 16 whole-sheet width checks. In a 9 mm window around the added ground via, one path on each input sheet falls below 2 mm. The 1 mm local paths remain connected. [Local widths](inlet-sheet.json) The largest modeled change across its sheets is 97.4 µΩ. [Width checks](global-widths.json) · [Sheet resistance](dc-plane-comparison.json)

KiCad reports 352 open connections and zero geometry or schematic parity violations. An independent refill reproduced the copper. The two existing negative-source isolator ERC warnings remain. Routing, installed performance and manufacturing qualification are still open. [Design rules](drc.json) · [Connectivity](connectivity.json) · [Electrical rules](erc.json)
