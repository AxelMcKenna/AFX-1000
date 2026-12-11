# Positive 19 V output stage on power revision 655

The placement study moves the LT3080 regulator to (43, 169) mm and its two series MOSFETs to (51, 164) and (52.27, 156.2) mm. The positive 19 V output remains on connector E_J3 pin 1 at (58, 155.5) mm. KiCad compared every connected pad group with revision 655 and counted 259 opens on the parent and 253 on the authored board. It found 7 joins and 1 splits before refill. [Physical pad groups](prefill-partitions.json)

A direct overlay of the positive stage and revision 655 crossed the clamp LED supply and the regulator SET trace on In5.Cu. The correction reroutes the clamp connection between (218.82, 138.51) and (221.30, 152.25) mm. The compact resistor placement and terminal branches stay on the board. Two additional inner-layer bends clear the negative translator via. The closest foreign copper between the two sets of changed tracks and vias measures 0.2200 mm. This comparison covers 241 tracks and vias from the protection edits and 884 from the stage. [Track and via clearances](track-pairs.json) · [Applied changes](applied.json)

A second comparison used KiCad’s outer copper polygons for changed pads, tracks and vias. Its smallest clearance is 0.2196 mm. [Native copper clearances](cross-clearance.json)

The long SET connection remains a layout concern. The separate paired-regulator placement moves the feedback components close to the regulators. The refilled, branch-restored stage is evaluated below.

The patch applies to the [revision 655 board](../../../two-board-fan-watchdog-overvoltage-655/power_protection.kicad_pcb) from the repository root. Forward and reverse replay reproduce the stored SHA-256 values byte for byte. [Authored layout patch](positive-stage-before-refill.patch) · [Replay checks](before-refill-patch.json)

The 253-open comparison locates the split at N_R11 pad 1. Its connection branches from the original clamp bus at the plated via at (225.901971, 150.31) mm. Keeping this via and the 16 original back-layer tracks to N_R4 pad 1 restores the physical branch path alongside the In5 detour. Apply the correction after the authored board patch. Forward and reverse replay reproduce the exact board bytes. [Branch restoration](restore-clamp-tap.patch) · [Restored conductors and hashes](tap.json)

KiCad checked the branch-restored board with all 3,481 physical pads. It reports 252 opens, seven joins relative to revision 655 and zero split pad groups before refill. In particular, the clamp resistor remains connected. The nearest changed foreign copper is 0.2196 mm away. [Restored pad groups](restored-tap-partitions.json) · [Restored copper clearance](restored-tap-clearances.json)

## Refilled regulator stage

Apply `native-refill.patch` after the two authored patches to reproduce the checked board. The saved board underwent full refill of 540 copper zones. KiCad retained 252 open connections, seven physical pad-group joins, and zero splits. Whole-board DRC recorded zero other violations, schematic differences, or ignored checks. [Refill and board hash](refill.json) · [Reversible patch](native-refill.patch) · [Patch replay](patch.json) · [Physical pad groups](partitions.json) · [DRC](drc.json)

The modeled copper path from P_U7 through both switch positions to E_J3 pin 1 is 0.490 mΩ at 85 °C with the reference construction, and 0.625 mΩ under the mixed-process stress assumptions, using the 0.03 mm mesh. These values cover the PCB copper and plated barrels. The manufacturer’s finished stack and hole plating still need confirmation. The model estimates a 2.53 °C rise from the regulator’s exposed land to an isothermal 47.12 mm² backside copper collector at 0.122 W. Package and chassis cooling require separate verification. [Copper resistance and construction assumptions](current.json) · [Copper thermal model](thermal.json)

The isolation-package midline check recorded zero copper crossings. The measured negative-12 V return corridors remain at least 2.5439 mm wide between the six checked contact pairs. [Isolation crossings](barriers.json) · [Controller return corridors](controller.json) · [Supply copper comparison](supply.json)
