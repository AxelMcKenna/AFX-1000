# LT3471 input bypass electrical staging board

The existing 100 nF P_C71 connects to P_U13 pin 8 on the low-range LT3471. Its ground land joins the regulator's analog-ground network. Two soft-start escapes moved to open the VIN routing channel. The 0.6 mm In2 supply branch connects the regulator to the existing module-input feeder. KiCad reproduces 211 remaining connections and restores every parent pad partition when the VIN trace is cut. [Editable project](power_protection.kicad_pro) · [Physical groups](native.json) · [Exact placement and copper changes](ledger.json)

**Thermal-interface placement remains open.** The captured two-board chassis geometry gives P_C71 1.57 mm clearance from its nearest component, 1.58 mm at the courtyard and 3.77 mm from board outline or holes. The standalone P03 design reserves an 18 × 14 mm backside thermal-interface patch under U13. Translating its center to this regulator places P_C71 inside that envelope. The consolidated chassis capture does not qualify the installed thermal contact. This source records the electrical and mechanical fit for replay while the capacitor placement is refined. [Captured clearances](mechanical.json)

The native local fill backs each of the nine changed trace sections outside its via terminal to the 1 nm resolution of the source coordinates. No foreign supply polygon changed in the reviewed window, and the added analog ground has zero projected overlap with switching copper. The smallest changed fixed-copper clearance is 0.214 mm. [Copper and return fields](selective-reference.json) · [Fixed copper and changed vias](clearance.json)

All through drills match the Excellon export. Plotted clearances from via holes to assembly openings are at least 0.120 mm on the front and 0.105 mm on the back. The independent 215-to-214 replay reproduces the same local placement and copper. Apply its patch to the independent low-range feedback board identified in the ledger. [Drill export](drill-export.json) · [Mask and paste](openings.json) · [Independent replay](independent-replay/layout.patch) · [Independent pad groups](independent-replay/native.json)

[Front-side bypass](front-bypass/README.md) moves P_C71 out of the translated backside thermal interface and preserves all 211-stage pad groups.

## Whole-board refill

KiCad refilled 575 zones and reproduced all native pad groups after reopening the board. The full board retains 211 outstanding connections and has 0 geometry findings, matching the parent findings by type, severity and object. Schematic parity has zero findings. The full refill also retains local reference coverage outside the reviewed signal-via transitions. To recreate the verified copper, apply the compressed unified patch to the editable board. [Refill identity](refill.json) · [Refilled board patch](native-refill.patch.gz) · [Full DRC](full-drc.json) · [Refilled fields](full-reference.json)
