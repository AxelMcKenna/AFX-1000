# Positive 12 V bulk capacitor routing trial

This trial connects E_C12 pin 1 to E_J3 pin 4 on power revision 637. It uses four copper pours and three 0.30 mm through vias. Its saved copper closes one open connection, reducing the native count from 284 to 283. The 0.05 mm mesh gives 8.03 mΩ between the capacitor and header front annuli at 70 µm copper and 85 °C, assuming uniformly spaced layers over 1.6 mm with 25 µm barrel plating. This measurement covers the capacitor branch. The switch-to-star path has its own 1 mΩ copper allocation. [Trial board](power_protection.kicad_pcb) · [Pour outlines](shape.json) · [Resistance results](terminal-resistance.json)

Revision 638 uses part of the same space for the negative 12 V feed. The trial via at (69.85, 137.55) mm lies 0.2236 mm from the negative via at (70.05, 137.45) mm. Their nominal drilled holes overlap by 0.0764 mm. The two routes also overlap by 41.37 mm² on In2 and 60.59 mm² on In3. This excludes the three-via trial from the combined board. [Measured conflicts](conflicts.json) · [Revision 638](../two-board-n12-output-capacitor-638/README.md)

To review the trial with its schematic and design rules, open a working copy of the revision 637 project and replace its board with the trial board in this directory. [Revision 637 project](../two-board-digital-efuse-transfer-637/power_protection.kicad_pro)
