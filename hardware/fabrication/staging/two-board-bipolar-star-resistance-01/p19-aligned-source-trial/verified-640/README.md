# Aligned positive rail on revision 640

This staged carrier connects the positive disconnect output to E_J3 and preserves every existing physical pad group. It has **281 open connections**, down from 282 on revision 640. It remains unsuitable for production because its modeled disconnect copper exceeds the 1 mΩ budget and several existing control traces lose their ground reference. [Physical pad groups](native-groups.json) · [Full refill changes](fill-effects.json)

| Copper section | Resistance at 70 µm, 85 °C, 0.05 mm mesh |
| --- | ---: |
| E_J1 pin 1 to E_Q1 drain | 0.66875 mΩ |
| E_Q1 to E_Q2 common sources | 0.08851 mΩ |
| E_Q2 drain to E_J3 pin 1 | 1.79026 mΩ |
| **Series disconnect copper** | **2.54751 mΩ** |
| E_C4 to E_J3 pin 1, separate measurement | 1.32467 mΩ |

The copper drop through the three switch-board segments is 0.06624 mV at 26 mA, before package and contact drops. P_U7 and the monitor M_J2 remain in separate physical groups from the corresponding raw and protected E headers. [Raw input](input.json) · [Common sources](common.json) · [Protected output](output.json) · [Bulk capacitor](capacitor.json) · [Generator and monitor](../../positive-generator-floorplan/README.md)

The full refill removes 309.07 mm² of In5 ground. Parts of ANA_PG0, ANA_PG1 and REF_LOW_OK_SCHMITT lose direct adjacent ground projection there. On In1, two retained P19_ALLOW track sections lose 0.256 mm² of projected ground in total. Their checked opposite adjacent layers supply no replacement coverage. The DC_IN planes on In2 and In3 and 5V_DIG_SRC on In4 retain every tested plated contact pair at nominal widths from 0.5 to 8 mm. [Layer-by-layer changes and trace hits](fill-effects.json) · [Supply-plane width screen](all-supply-widths.json)

The 38 new via drills clear the nearest plotted mask and paste opening by at least 0.240 mm. The Excellon drill files reproduce all 2,166 native holes within 0.0005 mm axis rounding. The transformed courtyards match the native positions, with 0.38 mm between the two MOSFET body envelopes. E_C17 comes within 0.05 mm of the E_C4 envelope. Supplier and assembly tolerances remain unqualified. [Via locations](via-layout.json) · [Plotted films](plotted-openings.json) · [Drill verification](drill-export.json) · [Mechanical screen](mechanical.json)

The binary patch applies to `hardware/fabrication/staging/two-board-clamp-input-bypass-640/power_protection.kicad_pcb` from the repository root. Apply it in a disposable worktree to reconstruct the full trial source. Forward application and reverse application both reproduced the recorded board hashes byte for byte. [Patch](aligned-positive-feed-640.patch) · [Source hashes](patch.json)
