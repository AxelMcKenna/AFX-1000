# Disconnect summing input and translator pull-down study on power revision 651

KiCad 10.0.8 finds 267 opens after applying these two connections to revision 651, down from 269. Removing either new net independently leaves 268 opens and preserves the other join. The native connectivity checks account for every physical pad on the board. This is a routing study pending global refill, design-rule and fabrication checks on the selected parent. [Parent board](../two-board-disconnect-timer-input-651/README.md) · [Native pad groups](native-partitions.json) · [Independent cuts](independent-cuts.json)

| Net | Connected terminals | Geometry |
| --- | --- | --- |
| E rail disconnect N19_SUM | E_U8 pin 2 to the E_R50 pin 2 and E_R51 pin 2 group | 12.09 mm across F.Cu, In2.Cu and B.Cu, using two 0.60 mm through vias with 0.30 mm drills |
| Negative startup N12_BIAS_HOST5 | N_U27 pin 3 to N_R84 pin 1 | 7.45 mm on F.Cu at 0.20 mm width |

The N19 route keeps the adjacent 0.26 mm overvoltage sense trace continuous. The local clearance screen uses the parent copper and shows at least 0.211 mm to existing foreign metal for each new routing section. Actual reference copper around the vias requires the global refill. A conservative 0.515 mm antipad projection on In3 retains the parent connectivity at every sampled width from 0.25 through 5 mm, including all three paths available at 2 mm. [Clearances](summing-clearance.json) · [Projected 12 V plane widths](summed-rail-widths.json)

The translator route uses the existing pull-down placement and ground connection. Its adjacent N19_WD_ARMED trace retains the original 0.20 mm width. The narrowest copper gap between these two nets is 0.211 mm. The full widths of both new paths project onto In1 ground in the parent capture. [Translator geometry](translator-layout.json) · [Reference and clearances](translator-clearance.json)

Apply the patch in a copy of the revision 651 project with `patch -p1 < two-joins.patch`. The patched board SHA-256 is `c784278bac7d89f546becbac5b61cd6a4474cc2ac974f12f3d6559629e8a5c11` before refill. [Copper patch](two-joins.patch)
