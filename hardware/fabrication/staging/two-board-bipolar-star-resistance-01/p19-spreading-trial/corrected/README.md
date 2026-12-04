# Corrected +19 V input and common-source copper

Two continuous front zones widen the protected switch's input and common-source paths. Each owns its internal clearance holes, follows the C-shaped board edge and removes isolated copper. KiCad reports **zero geometry violations, zero schematic-parity differences and 283 open connections**. A native comparison preserves every physical pad group on revision 638. Applying and reversing the patch reproduced both board files byte for byte. [DRC](drc.json) · [Physical pad groups](preflight.json) · [Hashes](patch.json)

| Copper section | Revision 638 | Corrected trial |
| --- | ---: | ---: |
| E_J1 pin 1 to all five E_Q1 drain lands | 1.0874 mΩ | [0.2536 mΩ](input.json) |
| E_Q1 to E_Q2 source banks | 3.2338 mΩ | [2.2609 mΩ](common.json) |
| Combined | 4.3213 mΩ | 2.5145 mΩ |

The comparison uses a 0.05 mm mesh, 70 µm copper and 85 °C. The copper definitions and saved zone fills from revision 638 remain byte-identical in the file before the two added zones. The common-source resistance alone exceeds the original 1 mΩ complete-path allocation. Full-board independent refill, assembly and combined output routing remain under evaluation. [Original budget and solver](../../README.md)

Reconstruct this variant in a separate checkout containing revision 638. [Corrected patch](corrected-spreading.patch)

```sh
git apply hardware/fabrication/staging/two-board-bipolar-star-resistance-01/p19-spreading-trial/corrected/corrected-spreading.patch
```
