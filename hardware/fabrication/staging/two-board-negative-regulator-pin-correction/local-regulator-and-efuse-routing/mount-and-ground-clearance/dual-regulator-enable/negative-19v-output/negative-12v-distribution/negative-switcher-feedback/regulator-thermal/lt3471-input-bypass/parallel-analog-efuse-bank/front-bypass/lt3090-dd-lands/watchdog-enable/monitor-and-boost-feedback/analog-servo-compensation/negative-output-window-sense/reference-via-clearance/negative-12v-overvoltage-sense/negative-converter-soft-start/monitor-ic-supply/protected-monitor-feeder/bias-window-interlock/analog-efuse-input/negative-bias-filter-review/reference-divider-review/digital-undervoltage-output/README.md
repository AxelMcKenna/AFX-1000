# Digital 5 V undervoltage comparator output

M_U4 pin 14 joins the pull-up and hysteresis network at M_R94 pin 2 and M_R93 pin 1. KiCad reports 194 open connections on this combined power board. Removing one new via restores all 195 parent pad groups, and reinstalling it reproduces the exact 194-open layout.

The connection uses 68.76 mm of 0.21 mm track and six through vias. A shorter placement for the monitor resistors is under evaluation. Whole-board refill, return coverage, DRC and manufacturing checks for this combined layout are pending.

[Editable KiCad project](power_protection.kicad_pro) · [Route coordinates](candidate.json) · [Connectivity and cut verification](design-groups.json)
