# Rail-monitor pull-up supply

The 3.3 V supply at M_J1 pin 2 and M_C43 now feeds seven 10 kΩ pull-ups at M_R6, M_R13, M_R18, M_R24, M_R55, M_R61 and M_R72. Together these seven pull-ups draw up to 2.34 mA at 3.3 V assuming 1% resistor tolerance. A cut in the branch restores the original pad groups. [Route geometry](layout.json) · [Cut test](monitor-cut-0.json)

The 107.07 mm route uses 0.65 mm copper on F.Cu and 0.40 mm copper on In5.Cu and B.Cu. Two short B.Cu sections let the In5.Cu ground pour remain continuous. The same 63 ground contacts remain connected on In5.Cu in a 0.25 mm minimum-width check. A 0.30 mm check separates some contacts at narrower passages. In6.Cu provides continuous ground beneath all four inner and rear sections. [Ground width measurements](return-width.json) The switching-conductor screen found no conductor within its 12 mm search distance. [Ground return](ground-corridor-0.json) · [Ground regions](ground-regions.json) · [Supply plane widths](all-supply-widths.json) · [Terminal resistance](terminal-resistance.json)

A fresh fill reproduces the saved copper. KiCad reports 302 open connections, zero copper geometry or schematic-parity violations and two existing ERC warnings. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
