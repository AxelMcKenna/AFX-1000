# Negative 19 V bulk capacitor to output header

This trial connects the negative terminal of E_C8 to output header E_J3 pin 3 and resistor E_R16 pin 1. KiCad reports 282 opens on the trial and 283 on power revision 638. All other physical pad groups match the parent. This branch connects the capacitor to the header. The MOSFET-to-header star path remains open. [Native pad comparison](saved-partitions.json)

Two pours on In3 and In4 carry the branch through one 0.30 mm plated hole. A second 0.30 mm ground via connects a section of In4 ground to the reference planes. The In3 outline reserves 0.36 mm around previously filled negative 12 V copper. The nearest board-edge distances are 7.900 mm for the new pour outlines and 13.636 mm for the two via lands. [Outline measurements](edge.json)

The ground via crosses the inlet supply on In2 and In3. A preliminary 12 mm square sheet model compares opposite edges of the local inlet copper with and without a 0.59 mm radius antipad. The model reports each layer separately. It excludes the rest of the inlet path and interlayer current sharing. [Local inlet screen](inlet-window-preview.json)

The binary patch applies to the revision 638 PCB from the repository root. Forward and reverse application reproduced the saved candidate and parent bytes. The native pad check used a local refill of the 16 zones near the changed copper. Whole-board qualification remains open. [KiCad board patch](n19-capacitor-feed.patch) · [Parent project](../two-board-n12-output-capacitor-638/README.md)
