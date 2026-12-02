# Negative 12 V clamp release

N_J1 pin 28 now connects to N_R10 pin 1, N_U10 pin 2 and N_U33 pin 4. The 58.95 mm route uses four through vias. Ground covers the trace outside terminal clearances, including its bend on In3.Cu. [Pad groups](branch-connectivity.json) · [Route geometry](layout.json) · [Ground coverage](trace-reference.json)

The ground refill near one new via reduces the projected reference width beneath the edge of a PWR_N19 track by up to 0.0494 mm. Its centerline coverage and minimum sampled reference width are preserved. Changes outside the measured drill and trace clearance regions total less than 0.00017 mm² per layer. The DC input pours are unchanged. [Return-width comparison](return-width.json) · [Refill coordinates](refill-fringe.json) · [DC plane comparison](dc-plane-comparison.json)

KiCad reproduced the saved fills. The power board has 401 open connections, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. All 1,704 power-board via drills clear the plotted mask and paste openings by at least 0.1200 mm. Paired placement uses signal revision 120. [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
