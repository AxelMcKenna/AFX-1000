# Clamp-release and run-drive logic

Two 0.20 mm logic traces use four 0.65 mm vias with 0.30 mm drills. Each transition has a ground via within 2.4 mm connected to both reference regions. [Trace geometry](layout.json) · [Ground coverage](plane-review.json)

| Net | Connected pad groups, identified by one pad each | Added length | New vias |
| --- | --- | ---: | ---: |
| N12_CLAMPS_RELEASE | N_U10:2 to N_R10:1 | 37.42 mm | 2 |
| AX03_RUN_DRIVE | P_U202:4 to P_R403:1 | 39.19 mm | 2 |

KiCad verified exactly two pad-group joins, leaving 662 open connections. Geometry and schematic parity checks passed, and an independent refill reproduced the saved zones. The isolation-package midlines remain clear. The schematic retains two isolated-reference ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [Isolation survey](isolation-midlines.json) · [ERC](erc.json)

The board placements match the enclosure capture. Its rectangular bounds leave 0.035 mm between M_C28 and E_Q8. The PCB fabrication outlines leave 0.640 mm. [Placement comparison](placement.json) · [Capture dimensions](../two-board-overvoltage-reference-capacitors-402/component-placement.json)

M_C28 has a value-only BOM entry. KEMET C0805C101J5GACTU is a 100 pF, 5%, C0G candidate with a maximum width of 1.45 mm. At the nominal placements, the Y-axis gap to the TI CSD18540Q5B at E_Q8 is at least 3.815 − 1.45/2 − 5.10/2 = 0.540 mm. To M_U4, the TLV1824IDR, allowing 0.15 mm of facing-side mold flash gives 5.685 − 1.45/2 − 8.75/2 − 0.15 = 0.435 mm. Final fit depends on the purchased part, placement tolerance and reflow shift. Loaded rail and protection performance remain unverified. [KEMET capacitor drawing](https://search.kemet.com/component-documentation/download/specsheet/C0805C101J5GACTU) · [TI MOSFET outline §7.1](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf) · [TI SOIC D0014A drawing](https://www.ti.com/lit/ds/symlink/tlv1824.pdf)
