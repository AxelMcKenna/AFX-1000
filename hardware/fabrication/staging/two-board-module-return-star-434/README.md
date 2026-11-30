# Module return star

G_NT1 pin 1 connects to the analog ground plane through 2.79 mm of 1.20 mm front copper and two 0.65 mm vias with 0.30 mm drills. The first via sits 1.59 mm from the land and the second is 1.20 mm farther along the same trace. All 681 PWR_AGND pads now form one native pad group.

G_NT1 remains the designated connection between the two ground nets. This change routes its analog-ground side. The new copper clears the separately named module-return pads, traces and pours by at least 0.300 mm. The two vias intersect existing ground fills on multiple layers. [Star connection](star-connection.json) · [Trace coordinates](layout.json)

KiCad verified the pad-group join, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 584 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
