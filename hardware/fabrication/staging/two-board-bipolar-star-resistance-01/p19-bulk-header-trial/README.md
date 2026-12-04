# +19 V output capacitor and header copper trial

A single In3 copper zone widens the existing delivery path from E_C4 pin 1 to E_J3 pin 1. Both plated leads already reach In3. The change adds no drilled holes. The modeled resistance between their front annuli falls from **6.9496 to 2.2287 mΩ**, a 67.9% reduction at 70 µm copper and 85 °C on the 0.05 mm mesh. The same board-direct solver generated both results. [Revision 638](parent-capacitor.json) · [Widened copper](capacitor.json)

The zone follows a corridor screened against surrounding foreign copper, keepouts, the C-shaped outline and the ground beneath adjacent tracks. In this trial KiCad filled the added zone while retaining the parent plane snapshot. Independent full-board refill, schematic-parity DRC and manufacturing checks are in progress. The capacitor-to-header path is part of the power distribution network. The complete +19 V switch path still needs its own resistance and fault-response checks. [Star-path design budget](../README.md)

Use a separate checkout with revision 638 to reconstruct the board. A test application reproduced its SHA-256 byte for byte. Run the solver with `capacitor` to measure the saved copper. [Hashes](patch.json) · [Solver](../verify_star.py)

```sh
git apply hardware/fabrication/staging/two-board-bipolar-star-resistance-01/p19-bulk-header-trial/header-spreading.patch
```
