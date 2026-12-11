# Positive 19 V output on power revision 656

This layout integrates the positive 19 V regulator, its two disconnect MOSFETs and output connection to E_J3 pin 1 with the rail supervision circuitry in revision 656. The starting board has 257 open connections. Before refill this layout has 250. A pad-by-pad comparison found seven newly connected groups and zero splits. [Starting board](../../../two-board-rail-supervision-sense-656/power_protection.kicad_pcb) · [Connected pad groups](prefill-partitions.json)

The layout retains all 81 selected supervision edits. The regulator stage changes 20 footprints, 969 track objects, 127 via objects and 36 zone objects. A cross-check of changed copper from both groups found no foreign-net pair within 0.55 mm. The regulator SET route still needs shortening. [Changed objects](applied.json) · [Copper clearance comparison](cross-clearance.json)

The authored copper can be recovered by applying the binary patch to the specified starting board. Forward and reverse replay reproduced the recorded file hashes. The figures above describe the authored copper before full-zone refill. [Board patch](positive-stage-before-refill.patch) · [Replay verification](before-refill-patch.json)
