# Disconnect summing input and translator pull-down

The N19_SUM trace connects E_U8 pin 2 to E_R50 pin 2 and E_R51 pin 2. It runs 12.09 mm across F.Cu, In2.Cu and B.Cu. Its two through vias use 0.60 mm copper lands and 0.30 mm drills. The adjacent N12 overvoltage sense route retains its 0.26 mm width. [Copper geometry](layout.json)

The N12_BIAS_HOST5 input at N_U27 pin 3 reaches N_R84 pin 1 on a 7.45 mm front trace. The nearby N19_WD_ARMED trace retains its 0.20 mm width. Both are ground-backed. All 1,101 native footprint records match revision 651. [Reference copper](local-audit.json) · [Placement comparison](footprints.json)

At the two new signal vias, plated ground bonds 4.75 mm and 2.94 mm away connect the main In1 and In6 ground regions. Ground backs the complete added trace widths outside the 0.65 mm radius around each summing-input transfer. The local 12 V plane and its plated contacts retain the sampled current paths on the refilled board. [Ground and supply widths](local-audit.json) · [Filled copper changes](fill-effects.json)

KiCad verifies 267 open connections, zero design-rule violations and zero schematic-parity differences. Cutting either new connection gives 268 opens and preserves the other join. Restoring the original copper recovers 269 opens, all previous pad groups and all 465 prior filled zone layers. Both isolated-reference schematic warnings match revision 651. [Native connectivity](connectivity.json) · [Individual cuts](net-cuts.json) · [Full reversal](reverse.json) · [DRC](drc.json) · [ERC](erc.json)

The exported drill file contains 2,155 holes. Every through-via drill clears the plotted mask and paste openings. [Drill export](drill-export.json) · [Mask and paste](openings.json) · [Paired placement](placement.json) · [Previous power board](../two-board-disconnect-timer-input-651/README.md)
