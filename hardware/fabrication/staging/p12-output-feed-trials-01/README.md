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

## Single-transfer trial on revision 638

Two pours on B.Cu and In3.Cu connect E_C12 pin 1 to E_J3 pin 4 through one 0.30 mm plated via. KiCad reports 282 opens, zero geometry violations and zero schematic-parity discrepancies. All physical land partitions match the single intended join. The four existing ground fills each lose a 0.791 mm² antipad at the transfer. Their region counts stay constant, no adjacent track loses reference metal, and all existing power-rail fills remain intact. [Trial board](one-transfer/power_protection.kicad_pcb) · [Layout](one-transfer/shape.json) · [DRC](one-transfer/drc.json) · [Physical connectivity](one-transfer/physical-pad-groups.json) · [Changed copper](one-transfer/fill-effects.json)

The 0.05 mm mesh gives 25.04 mΩ between the capacitor and header at 70 µm copper and 85 °C. On B.Cu, the longest interval without ground on the immediately adjacent layer is 38.87 mm. A ground region bonded to both main references lies within two layers of the route except for intervals up to 1.07 mm. No other poured supply plane lies between this centerline and the deeper ground in the immediate-reference gaps. The ground pads at both ends overlap both main ground fills. The smallest drill-edge clearance to a plotted mask or paste opening is 0.105 mm. Transient qualification remains open. [Resistance](one-transfer/p12-terminal-resistance.json) · [Return coverage](one-transfer/return-path.json) · [Ground bonds and intervening planes](one-transfer/return-bonds.json) · [Mask and paste clearances](one-transfer/openings.json)

## Widened single-transfer trial on revision 638

Widening the same two capacitor pours lowers modeled branch resistance from 25.04 to 16.58 mΩ at 70 µm and 85 °C on the 0.05 mm mesh. The 0.08 mm mesh gives 16.58 mΩ. The board retains the transfer at (53.4, 131.2) mm. The physical land check finds 282 opens and exactly the intended capacitor-to-header join. The widening changes only the two positive 12 V zone definitions and their saved fills. The 1 mΩ allocation applies to the separate switch-to-star path. [Resistance](widened-one-transfer/p12-terminal-resistance.json) · [Physical connectivity and board hash](widened-one-transfer/physical-pad-groups.json) · [Earlier single-transfer drill export](one-transfer/drill-export.json)

Run the following from this directory to reconstruct the wider trial board byte for byte.

```sh
patch --output=/tmp/power_protection.kicad_pcb one-transfer/power_protection.kicad_pcb widened-one-transfer/widen.patch
sha256sum /tmp/power_protection.kicad_pcb
```
