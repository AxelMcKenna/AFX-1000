# +19 V protected output feed trial

This trial connects all five E_Q2 drain lands to the E_C4 positive terminal and the existing E_J3 pin 1 delivery path. Its front and In4 sections follow 31.63 mm of copper centerline through one 0.60 mm land with a 0.30 mm drill. The via center is at (42.886, 112.750) mm, 4.250 mm inside the board edge. Its finished hole clears the parent mask and paste by at least 0.5545 mm. [Plotted opening gaps](parent-opening-gaps.json) · [Parent edge checks](../output-edge-review.json)

KiCad filled the two added supply zones on the revision 638 plane snapshot. The native open count fell from 283 to 282 and the complete physical pad partition matches the intended join. The closest existing ground bond connected to both main references is 2.283 mm from the new via. The trial's ground-reference measurements use the parent copper. Filling all affected planes, checking their supply paths, repeating the native refill, and running schematic-parity DRC remain part of evaluation. [Physical pad groups](local-preview.json) · [Parent ground reference](preview-return.json)

The output section alone models at **10.7466 mΩ** on its filled supply copper using 70 µm copper, 85 °C and a 0.05 mm mesh. At the 26 mA design load that corresponds to 0.2794 mV. The original allocation for the full input, common-source and output copper is 1 mΩ. The trial establishes an alternate physical connection while the layout still needs lower resistance. [Output resistance](output.json) · [Star-path design budget and solver](../README.md)

Reconstruct the trial on a separate checkout containing revision 638. A test application reproduced the candidate board SHA-256 exactly. [Hashes](patch.json)

```sh
git apply hardware/fabrication/staging/two-board-bipolar-star-resistance-01/p19-output-feed-trial/output-feed.patch
```
