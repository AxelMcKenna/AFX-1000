# Negative bias monitor output

NBIAS_R_UV_OK now connects the pad groups containing M_R65 pin 1 and M_U10 pin 4. The 86.97 mm route uses F.Cu and In5.Cu. Its two layer changes share continuous In1.Cu and In6.Cu ground through nearby ground vias at 0.83 mm and 2.12 mm. The ground reference under retained traces and pads is preserved. [Route](layout.json) · [Ground returns](ground-corridor-0.json)

The largest modeled DC sheet-resistance change is 81.6 µΩ. The sampled supply paths retain their width connectivity. [Sheet resistance](dc-plane-comparison.json) · [Local copper widths](all-local-widths.json)

KiCad reports 330 open power-board connections, zero geometry and schematic-parity violations, and two existing ERC warnings. A fresh refill reproduces the copper. Cutting the new inner-layer trace restores the previous pad groups. The power and signal boards remain in layout. [Connectivity](connectivity.json) · [DRC](drc.json) · [Cut test](monitor-cut-0.json)
