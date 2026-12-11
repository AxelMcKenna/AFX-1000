# LT3471 feedback return copper

Two pairs of analog-ground zones intersected on In1.Cu at the same priority. The input-trace zones now share a single outline. The 1 V reference zone has priority 452 so that its two original contours retain their enclosed opening. A native KiCad design-rule check on the extracted zone pairs reproduces both intersection errors on the parent and clears both on the current layout. [Editable project](power_protection.kicad_pro) · [Zone changes](zone-delta.json) · [Isolated zone check](zone-test.json)

Refilling every In1 zone intersecting the 28 × 23 mm regulator region reproduces the parent's 334.119 mm² analog-ground polygon exactly. The reference extends under the complete signal widths outside via terminals and under both input tracks outside the inductor land. The In2 input bus retains its full 4.400 mm width across 401 sections. All four mask and paste exports reproduce the parent's plot commands. [In1 copper comparison](selective-field-compare.json) · [Trace support](fast-reference.json) · [Bus sections](input-bus.json) · [Assembly films](assembly-film-comparison.json)

The board retains 220 outstanding connections. Removing the feedback via restores all 221 original pad partitions. The independent watchdog parent likewise goes from 224 to 223. Apply its zone patch to the prior independent replay board and verify its resulting SHA against the ledger. [Physical groups](native.json) · [Cut and reinsert](cut.json) · [Independent patch](independent-replay/ground-zones.patch) · [Independent ledger](independent-replay/zone-delta.json)

## Whole-board refill

KiCad refilled every copper zone and reproduced the 220 remaining missing connections. Full-board DRC reports one inherited N_C2/H_NEW8 courtyard intersection and zero schematic-parity findings. Both regulator zone conflicts are clear. The full refill reproduces the earlier input-bus stage's local In1 ground copper, with zero area gained or lost. Both feedback layers, the reference trace and both input feeds retain adjacent ground outside their terminal clearances. [Native DRC](full-drc.json) · [Parent comparison](drc-comparison.json) · [Full-refill copper comparison](full-field-compare.json) · [Local electrical return and adjacent supply copper](filled-reference.json) · [Exact refill patch, gzip](native-refill.patch.gz)

Run `gzip -dc native-refill.patch.gz | patch -p1` in a copy of this project to reproduce the checked refill identified in refill.json.
