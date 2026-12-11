# LT3471 negative feedback connection

A 0.20 mm trace connects feedback pin 4 of P_U13 to its compensation and divider group at P_C75 pin 2, P_R46 pin 2 and P_R47 pin 1. A through via brings the signal to the back of the board beside its ground reference. The adjacent 1 V reference trace moves to clear the feedback escape. Two local In6 ground outlines follow the revised routing.

KiCad reports 212 opens. Removing the feedback via restores all 213 parent pad groups and reinserting it restores the verified connection. The minimum measured clearance from changed copper to unrelated tracks, vias or pads is 0.218 mm. Ground coverage after refill, full-board design rules and manufacturing films are under review. [KiCad project](power_protection.kicad_pro) · [Connectivity proof](native.json) · [Clearance measurements](clearance.json)

After refilling the local copper zones, ground covers the entire new feedback trace and the rerouted 1 V reference outside their terminal via clearances. The nearest ground via connected to the LT3471 feedback return pin is 1.834 mm from the feedback via. The feedback trace clears the projected switching copper by 0.969 mm on the front and 0.555 mm on the back. All plotted via holes clear the four mask and paste layers by at least 0.105 mm. [Local ground coverage](selective-reference.json) · [Plotted mask and paste](openings.json)
