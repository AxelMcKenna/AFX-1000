# Regulated 5 V overvoltage monitor

M_R87 pin 2 now joins the M_R86 and comparator output group. The 35.44 mm route uses two signal vias between the front and In5.Cu. A ground stitching via beside the first transition connects the reference planes. Removing the first signal via on a test copy recovers the original pad groups. [Route](layout.json) · [Pad groups and cut test](monitor-cut.json) · [Return paths](ground-corridor.json)

The inlet power planes retain their connected regions. The largest change in modeled resistance between plated contacts is 94.0 µΩ across both layers and grid pitches. The measured changes in ground coverage under retained P12 copper lie within 10 nm of the refilled plane boundary. The trace and pad report lists the affected copper, area differences and centerline intersections. [Sheet resistance](dc-plane-comparison.json) · [Trace edge measurements](pad-review.json)

 The inlet sheet report measures local clearance-hole areas and compares copper continuity through the affected areas at several widths. [Inlet copper](inlet-sheet.json) · [Plane comparison](planes.json)

KiCad reproduced the saved copper fills and reports 359 open connections, zero geometry or schematic-parity violations and two inherited electrical warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Mask and paste clearance](openings.json)
