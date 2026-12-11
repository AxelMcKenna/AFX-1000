# LT3471 negative feedback connection

A 0.20 mm trace connects feedback pin 4 of P_U13 to its compensation and divider group at P_C75 pin 2, P_R46 pin 2 and P_R47 pin 1. A through via brings the signal to the back of the board beside its ground reference. The adjacent 1 V reference trace moves to clear the feedback escape. Two local In6 ground outlines follow the revised routing.

KiCad reports 212 opens. Removing the feedback via restores all 213 parent pad groups and reinserting it restores the verified connection. The minimum measured clearance from changed copper to unrelated tracks, vias or pads is 0.218 mm. Ground coverage after refill, full-board design rules and manufacturing films are under review. [KiCad project](power_protection.kicad_pro) · [Connectivity proof](native.json) · [Clearance measurements](clearance.json)
