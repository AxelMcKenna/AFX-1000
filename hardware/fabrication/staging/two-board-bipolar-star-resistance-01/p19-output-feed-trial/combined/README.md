# Positive 19 V MOSFET output and bulk capacitor copper

This staging alternative applies the edge-corrected MOSFET output feed and the In3 bulk capacitor spreading zone together to power revision 638. The patch applies to the KiCad board from the repository root. Applying and reversing it reproduced both board SHA-256 values in `patch.json`.

The six-condition DC runs use the same board hash and solver as the parent audit. At a 0.05 mm grid, 70 µm copper and 85 °C, the E_Q2 drain to E_J3 pin 1 resistance is 6.042 mΩ, down from 10.747 mΩ for the feed alone. E_C4 pin 1 to E_J3 pin 1 measures 2.229 mΩ. The MOSFET output leg alone exceeds the complete 1 mΩ board-copper allocation.

The feed trial used a native refill of the nine affected zones. Adding the In3 zone changed one more filled zone. Full-board repeat refill, design-rule and parity checks remain pending for this combined board.
