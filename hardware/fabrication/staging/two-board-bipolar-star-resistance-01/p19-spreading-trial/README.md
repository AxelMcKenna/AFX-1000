# +19 V front copper trial

The corrected two-zone variant reduces the routed sections to 2.5145 mΩ and passes native geometry and schematic-parity DRC. [Corrected trial](corrected/README.md)

## Earlier split-zone trial

Nine front-layer pours widen the existing current paths from E_J1 to E_Q1 and between the E_Q1 and E_Q2 source banks. With the trial copper filled by KiCad, the two sections total **2.576 mΩ**, down from 4.321 mΩ on revision 638. The common-source section still exceeds the complete 1 mΩ copper allocation. The drain-to-header connection remains open. [Parent audit](../README.md) · [Trial board patch](p19-spreading.patch)

| Section | Revision 638 | Trial |
| --- | ---: | ---: |
| E_J1 pin 1 to E_Q1 drain bank | 1.0874 mΩ | [0.2536 mΩ](input.json) |
| E_Q1 source bank to E_Q2 source bank | 3.2338 mΩ | [2.3227 mΩ](common.json) |

The resistance comparison uses 70 µm copper at 85 °C and 0.05 mm mesh. KiCad filled the 21 non-keepout front zones. The changed fill polygons all belong to the nine added zones. The parent pad, trace, via and zone definitions and their saved fills remain byte-identical. KiCad reports 283 opens, zero schematic-parity differences, seven intersecting zone-outline errors and two isolated copper fills. These nine geometry violations rule out this variant. All 1,928 existing through-via drills clear the plotted mask and paste. [DRC](drc.json) · [Plotted openings](openings.json). [Parent, trial and patch hashes](patch.json)

Reconstruct the trial in a separate checkout with the revision 638 board, from the repository root. Applying this patch reproduced the candidate SHA-256. The parent audit documents how to rerun the resistance solver against the reconstructed board.

```sh
git apply hardware/fabrication/staging/two-board-bipolar-star-resistance-01/p19-spreading-trial/p19-spreading.patch
```
