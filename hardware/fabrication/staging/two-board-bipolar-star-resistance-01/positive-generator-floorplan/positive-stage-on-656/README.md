# Positive 19 V output on power revision 656

This layout integrates the positive 19 V regulator, its two disconnect MOSFETs and output connection to E_J3 pin 1 with the rail supervision circuitry in revision 656. The starting board has 257 open connections. Before refill this layout has 250. A pad-by-pad comparison found seven newly connected groups and zero splits. [Starting board](../../../two-board-rail-supervision-sense-656/power_protection.kicad_pcb) · [Connected pad groups](prefill-partitions.json)

The layout retains all 81 selected supervision edits. The regulator stage changes 20 footprints, 969 track objects, 127 via objects and 36 zone objects. A cross-check of changed copper from both groups found no foreign-net pair within 0.55 mm. The regulator SET route still needs shortening. [Changed objects](applied.json) · [Copper clearance comparison](cross-clearance.json)

The authored copper can be recovered by applying the binary patch to the specified starting board. Forward and reverse replay reproduced the recorded file hashes. The figures above describe the authored copper before full-zone refill. [Board patch](positive-stage-before-refill.patch) · [Replay verification](before-refill-patch.json)

## Refilled board

The [editable KiCad project](power_protection.kicad_pro) contains the full 540-zone refill. KiCad reports 250 unconnected items, zero other design-rule violations and zero schematic differences. All seven pad-group joins survive refill. The full-board drill comparison matched 2,263 holes. The 2,057 through vias clear the surface-mount lands. [KiCad DRC](drc.json) · [Pad groups](partitions.json) · [Board hashes](refill.json) · [Drill export](drill.json) · [Via lands](lands.json) · [Plotted openings](openings.json)

At 85 °C, modeled copper resistance from the regulator output to E_J3 pin 1 is 0.490 mΩ for the reference construction and 0.625 mΩ under mixed-process stress, using the 0.03 mm mesh. The modeled thermal rise from the exposed regulator pad to an isothermal backside copper collector is 2.53 °C at 0.122 W. Finished foil and plating, package thermal resistance and enclosure cooling still require confirmation. [Electrical construction and mesh convergence](current.json) · [Thermal model](thermal.json)

The isolation-package midline check found zero copper crossings. All six checked controller-return corridors support at least 2 mm copper width. The checked contact pairs retained their supply paths at each sampled width. [Isolation crossings](barriers.json) · [Controller returns](controller.json) · [Supply copper widths](supply.json)
