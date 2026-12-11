# Positive converter soft-start supply at 223 opens

The [editable KiCad board](power_protection.kicad_pro) connects P_R6 pad 1 to the regulated digital 5 V output at P_L20 pad 2. P_C206 and P_C207 share this output group. P_R6 is the 4.7 kΩ pull-up for the LT3471 soft-start input at P_U1 pin 9 and timing capacitor P_C13. The 224-open watchdog parent retains all physical groups except for the intended single P_R6 join. [Physical groups](design-partitions.json) · [Independent cuts](cuts.json) · [Watchdog mask delta](watchdog-mask-replay.json)

The 0.25 mm branch runs 91.01 mm and uses five 0.60 mm land, 0.30 mm drill through vias. The actual board gives 0.244 mm foreign-copper clearance, 0.432 mm drill-to-pad-opening clearance, 11.375 mm board-edge clearance, and 2.00 mm minimum same-layer separation from the screened switch nodes. [Geometry](transfer.json) · [Fixed copper and openings](design-clearance.json) · [Board edges](native-outline-clearance.json) · [Switch-node copper](switch-copper.json)

A local In6.Cu ground extension connects to an existing ground via. The targeted refill covers the center of P_R6 pad 1 and its first 1.17 mm of signal copper, leaving zero uncovered centerline outside the branch’s own via relief. The native board reopens at 223 both before and after targeted refill. [Targeted refill](targeted.json) · [Pad partition](targeted-partitions.json) · [Filled ground](targeted-ground-extension.json) · [Return paths](targeted-reference.json)

The 223-open stage has not undergone a whole-board DRC.
