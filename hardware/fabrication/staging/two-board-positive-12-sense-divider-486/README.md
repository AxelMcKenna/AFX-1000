# Positive 12 V overvoltage sense divider

E_J1 pin 4 feeds the 90.9 kΩ high-side resistor E_R65 through a dedicated 51.17 mm sense trace on F.Cu and In5.Cu. Both divider resistors now sit on the front beside the comparator input filter, E_C31. E_R66 pad 1 moved from 64.87 mm to 2.39 mm from E_C31 pad 1. A 1.29 mm branch joins the existing trace to E_U9 pin 8. The 10 kΩ resistor E_R66 returns to ground. Its pad 2 joins the adjacent ground via. [Route geometry](layout.json) · [Copper and return-path measurements](local-sense.json)

The F.Cu and In5.Cu portions use In1.Cu and In6.Cu ground references. The nearest ground via touching both planes is 2.45 mm from the sense via. The refill trims 3.94 mm² beyond normal clearance at an In5.Cu pour edge. Both ground regions retain all 273 existing plated contacts. [Ground-plane comparison](plane-review.json)

The smallest body clearance is 0.31 mm between E_R65 and F_J201. Across the four mask and paste plots, the minimum via-drill edge clearance is 0.120 mm. The largest modeled DC-input sheet resistance change across 253 contact pairs per sheet at both grid pitches is 0.00 µΩ. [Placement](component-placement.json) · [Paired assembly comparison](placement.json) · [DC sheet comparison](dc-plane-comparison.json)

KiCad reproduces the saved zone fill and confirms the two new pad-group connections. The power board has 508 open connections, zero geometry or schematic-parity findings, and two existing isolated-reference ERC warnings. The signal board has 21 open connections. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json)
