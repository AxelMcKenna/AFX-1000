# 5 V disconnect permission

The 38.54 mm OK_5 route joins E_U12 pin 4 to E_U11 pin 8 on B.Cu, In2.Cu and F.Cu. Both transfers use a 0.30 mm drilled via. Reshaping PWR_N12_OV_OK on In1 restores ground beneath the short front-layer section. The reshaped 5.11 mm control trace runs alongside the main In1 ground region. Its farthest sampled edge-to-ground separation is 0.201 mm compared with 0.210 mm on the parent. [Coplanar ground](coplanar.json)

The nearest plated ground contacts bonded to both main reference layers are 2.05 mm and 2.56 mm from the two signal vias. [Layout](layout.json) · [Reference copper](reference-review.json)

KiCad reproduced the fill and the expected connection across every physical pad group. Reversing the edit restored the parent design objects and pad groups. Power now has 272 opens, zero other DRC violations and zero schematic-parity issues. [Connectivity](connectivity.json) · [Inverse check](inverse-preflight.json) · [Design rules](drc.json)

The placement matches the mechanical capture. All 2,152 exported drill hits matched the native holes. [Placement](placement.json) · [Drill export](drill-export.json) · [Previous revision](../two-board-negative-regulator-enable-647/README.md)
