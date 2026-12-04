# Whole-board refill of the cleaned positive stage

KiCad rebuilt all 540 zones and retained 263 open connections. Revision 650 has 270. Seven physical pad groups merge and every prior connected group remains intact. Apply the incremental refill patch after the cleaned routing patch. Forward and reverse replay each reproduced the exact board bytes. [Native refill](native-refill.json) · [Physical pad partitions](partitions.json) · [Board patch](whole-refill.patch) · [Replay hashes](patch.json)

All 13 isolation midlines clear the refilled copper. At the relocated Si8751 and fan relay the nearest external copper lies 0.220 mm and 0.600 mm respectively from their package midlines. This geometry screen does not establish an assembly creepage or isolation rating. [All packages and layers](barriers.json)

On B.Cu the six negative-controller return widths retain their 2.5439–2.8887 mm range, matching revision 650 at each pair. Across 32 width, supply and layer combinations the connected contact pairs also match revision 650. [Controller paths](controller-return.json) · [Other power-plane pairs](supply-widths.json)

The LT3080 feedback still spans the carrier on this board. The unchanged-schematic placement study evaluates both local positive regulators and their shared reference. [Feedback and return geometry](../../../local-servo-study/README.md)

The +19 V switched path measures 0.489646 mΩ with nominal 70 µm copper and 25 µm via plating at 85 °C on the 0.030 mm mesh. The conditional mixed-copper and plating stress case measures 0.624637 mΩ. The respective 0.050 mm mesh results are 0.499521 and 0.637194 mΩ. These resistance estimates cover the three routed copper spans and their via transfers. The fabricator’s guaranteed copper, finished drill and plating envelope remains open. [Assumptions and mesh convergence](process-corners.json)

Fourteen power transfers lie in the 8 × 6 mm LT3080 spreader allocation. The largest connected backside copper polygon occupies 47.118 mm². Modeled pad-to-spreader resistance falls from 21.36 to 20.64 K/W as the mesh tightens from 0.150 to 0.075 mm. At 0.12245 W dissipation the finest mesh predicts 2.53 °C across this copper path. Package, board-to-air and enclosure thermal resistances require separate qualification. [Copper thermal model](thermal.json)
