# Negative 19 V overvoltage status

The overvoltage status signal joins the pad groups containing M_R23 pin 1 and M_U9 pin 5. Its 214.47 mm route crosses the power board using three signal vias. The adjacent ground planes cover every section outside the via clearances. Removing a segment restores the previous pad groups. [Layout](layout.json) · [Return paths and ground transfers](ground-corridor-0.json) · [Connectivity cut test](monitor-cut-0.json)

Two via clearances divide local 2 mm wide paths on each DC input plane within the 4.5 mm inspection windows. All tested whole-plane terminal pairs retain their connections at the sampled widths from 0.5 to 8 mm. Across both mesh pitches, the largest change in modeled terminal resistance was 55.04 µΩ. The largest relative change was 0.094%. [Local width checks](all-local-widths.json) · [Whole-plane widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 314 open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. An independent refill reproduces the saved copper. Electrical and manufacturing qualification remain open. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
