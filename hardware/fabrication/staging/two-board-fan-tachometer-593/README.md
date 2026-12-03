# Fan tachometer input

MCU_TACH_L connects the pad groups containing F_R16 pin 2 and the fan-controller microcontroller F_U1 pin 10. The 92.21 mm route uses F.Cu and In5.Cu. Its two layer changes share continuous In1.Cu and In6.Cu ground through nearby ground vias at 2.78 mm and 2.03 mm. The ground reference under retained traces and pads is preserved. [Route](layout.json) · [Ground returns](ground-corridor-0.json)

The largest modeled DC sheet-resistance change is 0.0 µΩ. The sampled supply paths retain their width connectivity. [Sheet resistance](dc-plane-comparison.json) · [Local copper widths](all-local-widths.json)

KiCad reports 329 open power-board connections, zero geometry and schematic-parity violations, and two existing ERC warnings. A fresh refill reproduces the copper. Cutting the new inner-layer trace restores the previous pad groups. The power and signal boards remain in layout. [Connectivity](connectivity.json) · [DRC](drc.json) · [Cut test](monitor-cut-0.json)
