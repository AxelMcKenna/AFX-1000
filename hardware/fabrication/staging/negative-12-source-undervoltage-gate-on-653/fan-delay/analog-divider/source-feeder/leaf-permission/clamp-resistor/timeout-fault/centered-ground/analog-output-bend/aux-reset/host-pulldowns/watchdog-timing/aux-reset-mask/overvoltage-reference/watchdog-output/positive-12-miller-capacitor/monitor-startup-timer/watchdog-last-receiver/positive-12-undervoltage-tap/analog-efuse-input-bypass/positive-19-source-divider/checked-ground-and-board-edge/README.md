# Ground assignments and startup-timer edge clearance

This [editable KiCad project](power_protection.kicad_pro) retains the 228 open connections and every physical pad group of the [source-divider board](../README.md). The STARTUP_CT routing near M_R112 moves inward, and the two monitor reference zones now explicitly connect to PWR_AGND. The saved source retained both assignments after reopening. [Timer routing delta](edge-repair.json) · [Timer connectivity](edge-repair-connectivity.json) · [Ground-net assignments](ground-net-repair.json)

The minimum distance from the modified timer copper to a board edge increased from 0.3216 to 0.5400 mm against a 0.5000 mm rule. The nearest foreign fixed copper clears the modified items by 0.2180 mm. The moved STARTUP_CT drill lies only 0.020448 mm from the M_R112 pad 2 land edge. This drill-to-land spacing remains a fabrication issue. The change retains all footprint positions. [Native edge and copper measurements](edge-and-copper-clearance.json)

A targeted KiCad refill of the two corrected zones covers the projected centers of M_R25 pad 1 on In1.Cu and P_R304 pad 1 on In6.Cu. Their local ground vias contact the filled reference copper, and both signal centerlines retain adjacent ground outside the signal vias’ local antipads. [12 V ground](12v-ground.json) · [12 V signal reference](12v-signal-reference.json) · [19 V ground](19v-ground.json) · [19 V signal reference](19v-signal-reference.json)

Full-board refill, DRC and film verification are in progress on this exact source.
