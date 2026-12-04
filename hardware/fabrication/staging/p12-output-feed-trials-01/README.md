# Positive 12 V bulk capacitor routing trials

This trial connects E_C12 pin 1 to E_J3 pin 4 on power revision 637. It uses four copper pours and three 0.30 mm through vias. Its saved copper closes one open connection, reducing the native count from 284 to 283. The 0.05 mm mesh gives 8.03 mΩ between the capacitor and header front annuli at 70 µm copper and 85 °C, assuming uniformly spaced layers over 1.6 mm with 25 µm barrel plating. This measurement covers the capacitor branch. The switch-to-star path has its own 1 mΩ copper allocation. [Trial board](power_protection.kicad_pcb) · [Pour outlines](shape.json) · [Resistance results](terminal-resistance.json)

Revision 638 uses part of the same space for the negative 12 V feed. The trial via at (69.85, 137.55) mm lies 0.2236 mm from the negative via at (70.05, 137.45) mm. Their nominal drilled holes overlap by 0.0764 mm. The two routes also overlap by 41.37 mm² on In2 and 60.59 mm² on In3. This excludes the three-via trial from the combined board. [Measured conflicts](conflicts.json) · [Revision 638](../two-board-n12-output-capacitor-638/README.md)

To review the trial with its schematic and design rules, open a working copy of the revision 637 project and replace its board with the trial board in this directory. [Revision 637 project](../two-board-digital-efuse-transfer-637/power_protection.kicad_pro)

## Four-transfer trial on revision 638

Five pours and four 0.30 mm vias connect the capacitor to the header. The saved board reduces native opens from 283 to 282. A physical-land check confirms the capacitor and header groups are the only groups joined. All 2,138 exported holes match the native design, and the smallest nominal drill clearance to mask or paste is 0.105 mm on the back. [Trial board](four-transfers/power_protection.kicad_pcb) · [Physical connectivity](four-transfers/physical-pad-groups.json) · [Drill file check](four-transfers/drill-export.json) · [Mask and paste](four-transfers/openings.json)

The finest mesh gives 20.51 mΩ for this capacitor branch under the same 70 µm and 85 °C assumptions. At a 1 A test current, the four added via barrels dissipate 1.89 mW in total. The nearest plated connection between the main ground reference planes is within 2.92 mm of each transition. [Terminal and barrel results](four-transfers/p12-terminal-resistance.json) · [Return references](four-transfers/return-path.json)

Refill removes 8.84 mm² of the active negative 12 V copper and interrupts ground under three existing traces. On In5 the removed ground covers 126.04 mm², including reference copper for the regulator overvoltage and rail-enable traces. These losses exclude this trial from the active design. [Parent-to-trial fill differences](four-transfers/fill-effects.json) · [New pour outlines](four-transfers/shape.json)

## Capacitor placement near the header

E_C12 has an 8.5 × 8.5 mm installed-body envelope. On revision 638 its center sits 33.26 mm from E_J3 pin 4. Of 62,568 centers sampled on a 0.22 mm grid in the header area, 338 clear the other envelopes by at least 0.20 mm at the capacitor's installed height. The closest center is 30.06 mm from the pin, a 3.20 mm reduction before lead, drill, courtyard and copper checks. A substantially closer placement would require fitting the capacitor outside this clearance screen or changing the positions of nearby components. [Placement measurements](capacitor-position.json) · [Reproduce the sweep](check_capacitor_position.py) · [Installed envelopes](../two-board-n12-output-capacitor-638/capture.json)
