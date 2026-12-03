# Regulated 5 V undervoltage monitor divider

M_R73 moved to the back of the power board near M_R80 and M_R74. A 4.43 mm back-layer trace preserves its supply connection to M_R80. A 6.25 mm route joins the divider midpoint to M_R74. Both new signal vias share a continuous ground reference on In6.Cu. Removing the midpoint segment restores the original pad groups. [Layout](layout.json) · [Return-path coverage](ground-corridor-0.json) · [Cut test](monitor-cut-0.json)

The nearest modeled body is 0.22 mm away. The saved enclosure capture has been updated for the moved resistor. Full housing qualification remains open. [Placement](component-placement.json) · [Courtyard check](courtyard-proof.json)

The two via clearances narrow local paths on the DC input planes. Both planes retain all tested terminal pairs at each sampled width from 0.5 to 8 mm. The largest modeled change in terminal-pair resistance is 18.09 µΩ (under 0.031% across both mesh pitches). Loaded electrical and thermal qualification remains open. [Local width checks](all-local-widths.json) · [Whole-plane widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

KiCad reports 315 open connections, zero geometry violations, zero schematic-parity issues, and two existing ERC warnings. The power board uses 1,868 through vias. [DRC](drc.json) · [Connectivity and refill](connectivity.json) · [Mask and paste openings](openings.json)
