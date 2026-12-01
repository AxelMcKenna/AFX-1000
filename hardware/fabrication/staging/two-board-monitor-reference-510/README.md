# Rail-monitor 2.5 V reference distribution

The output of the REF5025 at M_U6 pin 6 now reaches the reference-divider groups at M_R15 pin 1 and M_R52 pin 1. The two 0.26 mm branches measure 54.51 mm and 15.54 mm, each with one 0.65 mm through via and a 0.30 mm drill. Ten pads now share the reference output. Three connections on this net remain open. [Joined pad groups](branch-connectivity.json) · [Trace geometry](layout.json)

Ground covers both branches on In1.Cu and In6.Cu outside terminal clearances. Ground vias connect those reference layers 0.84 mm and 4.13 mm from the new transitions. The longer branch passes the NBIAS_L_UV_OK comparator output with a minimum trace-edge clearance of 0.263 mm. Its longest near-parallel segment overlaps that net by 3.98 mm. Dynamic threshold accuracy still needs measurement. [Reference coverage](trace-reference.json) · [Neighboring tracks](adjacency.json)

Both DC-input sheets remain contiguous. Across 253 port pairs per sheet, the largest modeled change in resistance was 48.28 µΩ or less at 0.25 mm mesh pitch and 40.42 µΩ or less at 0.18 mm pitch. The largest relative change was below 0.085%. [Copper changes](plane-review.json) · [DC-input comparison](dc-plane-comparison.json)

KiCad reports 458 open connections, zero geometry or schematic-parity violations, and two inherited isolated-reference ERC warnings. The saved zone fills reproduce. The minimum via-drill edge clearance across all four plotted mask and paste layers is 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement check](placement.json)
