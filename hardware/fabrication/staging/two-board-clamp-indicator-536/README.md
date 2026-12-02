# Negative 19 V clamp indicator

The indicator cathode connects N_U4 pin 4 to N_R98 pin 2 and N_U6 pin 2. The 120.30 mm route uses 4 through vias. It skirts the ground pour on In5.Cu. All previously separate ground regions are preserved, and ground covers the full width of the new track outside its terminal clearances. [Connected pads](branch-connectivity.json) · [Ground pours](plane-review.json) · [Trace reference](trace-reference.json)

The saved fills reproduced in KiCad. The power board has 400 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. The DC input pours are unchanged. All 1,708 through-via drill edges clear the plotted mask and paste openings by at least 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement with signal revision 120](placement.json)
