# Watchdog crossover ground shield

At the global master signal’s crossing with the negative 12 V watchdog output, 1.727 mm of its In6.Cu centreline passes over the watchdog’s clearance opening on In5.Cu. A 2.362 mm² ground area on the adjacent B.Cu layer covers the entire 0.3460 mm² interruption. The copper extends at least 0.140 mm beyond it. Its ground via at (219.0, 163.5) mm bonds the shield to the main ground fills on In1.Cu, In4.Cu and In6.Cu. [Copper coverage and plated bond](local-coverage.json)

N_R29 moves 0.40 mm along Y. Both existing tracks end inside their respective pads. The nearest different-net copper clears the shield by 0.215 mm. The nearest component body clears N_R29 by 1.37 mm and its nearest same-side courtyard clears by 1.38 mm. [Placement](local-placement.json)

The editable PCB includes the locally filled shield. Native KiCad retained the 227-open parent connectivity after saving and reopening it. Whole-board refill and design-rule verification are in progress. [Editable project](power_protection.kicad_pro) · [Parent](../README.md) · [Board changes](changes.json) · [Saved copper](local.json)
