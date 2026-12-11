# Digital supply to the positive converter soft-start pull-up

Applying [the routing patch](soft-start.patch) to the [227-open preload project](../README.md) yields an editable 226-open board. P_R6 pad 1 now taps the filtered 5 V digital output at P_L20 pad 2, part of the output-capacitor group containing P_C206 and P_C207. The 4.7 kΩ pull-up still connects through pad 2 to P_U1 pin 9 and timing capacitor P_C13 on RAW_P_SS. The 5 V branch adds precisely one physical pad-group join. Patch replay and reverse replay reproduced the exact file hashes. [Patch validation](patch.json) · [Native groups](design-partitions.json) · [Copper cuts](cuts.json)

The 0.25 mm branch runs 91.01 mm through five 0.60 mm land, 0.30 mm drill vias. It clears foreign fixed copper by 0.244 mm, pad openings by 0.432 mm and board edges by 11.375 mm. The closest same-layer switch-node copper is 2.00 mm away. [Route geometry](transfer.json) · [Copper clearance](design-clearance.json) · [Board edges](native-outline-clearance.json) · [Switch-node proximity](switch-copper.json)

The In6.Cu ground extension anchors to a plated ground via beside P_R6. A targeted refill retained all physical groups, covered the input-pad center and first 1.17 mm of the route, and left zero uncovered centerline outside the signal-via clearances. [Targeted refill](targeted.json) · [Physical groups](targeted-partitions.json) · [Input ground](targeted-ground-extension.json) · [Return paths](targeted-reference.json)

Whole-board DRC has not been run on this independent control.
