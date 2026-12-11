# Independent electrical replay

## Whole-board refill

KiCad refilled 561 zones and reproduced all native pad groups after reopening the board. The full board retains 214 outstanding connections and has 1 geometry findings, matching the parent findings by type, severity and object. Schematic parity has zero findings. The full refill also retains local reference coverage outside the reviewed signal-via transitions. To recreate the verified copper, apply the compressed unified patch to the editable board. [Refill identity](refill.json) · [Refilled board patch](native-refill.patch.gz) · [Full DRC](full-drc.json) · [Refilled fields](full-reference.json)
