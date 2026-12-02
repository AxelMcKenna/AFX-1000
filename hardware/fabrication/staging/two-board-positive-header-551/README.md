# Positive 19 V output capacitor and header

E_J3 pin 1 reaches the positive terminal of the 1,500 µF output capacitor E_C4 through a 35.95 mm trace on In3.Cu. The 1.60 mm trace runs directly between their plated pads. The capacitor and connector ground pins both contact the same filled ground region on the adjacent In4.Cu layer. [Layout](layout.json) · [Return coverage](trace-reference.json)

Cutting the new trace at the header in a copy of the board separates the two positive terminals and preserves their ground connection. KiCad reproduced the saved copper fills and verified one new pad-group join. [Cut test](delivery-cut.json) · [Connectivity](connectivity.json)

The power board has 378 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. Load transients and temperature rise still need bench verification. [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json) · [Plotted openings](openings.json)
