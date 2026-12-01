# Digital 5 V undervoltage sense and positive 19 V window status

M_U4 pin 9 now reads the filtered digital 5 V undervoltage divider at M_C29. The positive 19 V window-status signal connects M_U9 pin 3 to M_U11 pin 1. Both nets are complete. The 0.26 mm branches measure 42.25 and 30.36 mm respectively and each uses two 0.65 mm through vias with 0.30 mm drills. [Pad groups](branch-connectivity.json) · [Layout](layout.json)

Ground covers each trace outside terminal via clearances. The digital sense line runs alongside N12_MCAP1 for a projected 2.90 mm at 0.492 mm edge clearance. Both DC-input sheets remain contiguous. Across 253 port pairs per plane and two mesh pitches, the largest modeled resistance change was at most 93.65 µΩ (0.165%), equivalent to at most 0.375 mV at 4 A. [Return coverage](trace-reference.json) · [Adjacent copper](adjacency.json) · [DC-input comparison](dc-plane-comparison.json)

KiCad reports 453 open connections and zero geometry or schematic-parity violations. The two existing isolated-reference ERC warnings remain. The saved zone fills reproduce. Via drills clear all plotted mask and paste openings by at least 0.120 mm. [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
