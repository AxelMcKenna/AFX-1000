# Negative 12 V bias-valid indication

N_R85 pin 1 now connects to N_J1 pin 17. The indication uses 161.58 mm of 0.26 mm copper on B.Cu, In3.Cu, In2.Cu and F.Cu. Removing any one of the four new signal vias separates the header and resistor in a test copy. [Layout](layout.json) · [Cut tests](bias-cut.json)

Each signal via has a ground via within 1.56 mm. On each reference layer the same filled ground region contacts the applicable ground vias and covers the indication trace outside terminal clearances. [Ground contacts and coverage](ground-corridor.json) · [Return paths](trace-reference.json)

KiCad reproduced the saved fills and verified all pad groups. The power board has 375 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Mechanical placement](placement.json) · [Plotted openings](openings.json)
