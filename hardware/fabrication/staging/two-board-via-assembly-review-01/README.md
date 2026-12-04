# Via clearances to mask and paste openings

This check measures the nominal edge of each through-via drill against the nearest opening in the four KiCad Gerber plots. Distances below are in mm. All 3,258 drills clear the plotted openings on both faces. [Signal board](../../../cad/signal_completion/native-routes-134/signal_main.kicad_pcb) · [Power board](../two-board-negative-translator-supplies-653/power_protection.kicad_pcb)

| Board | Vias | Front mask | Back mask | Front paste | Back paste |
| --- | ---: | ---: | ---: | ---: | ---: |
| Signal | 1,303 | 0.1136 | 0.1247 | 0.1136 | 0.1247 |
| Power | 1,955 | 0.1200 | 0.1050 | 0.1200 | 0.1050 |

Both boards specify eight copper layers and 1.6 mm thickness. All via drills are 0.30 mm. The 0.60 and 0.65 mm lands provide 0.15 and 0.175 mm nominal annular rings. On the signal board, 21 vias meet thermal ground lands under D_U3001, D_U3002 and D_U3003. Their drills clear the separate paste deposits and mask openings. Supplier review still needs to establish finished-hole tolerance, registration and tenting capability for this stack. [Signal lands](signal-lands.json) · [Signal plotted openings](signal-openings.json) · [Power lands](power-lands.json) · [Power plotted openings](power-openings.json)

## Clamp input bypass placement trial

Moving N_C97 to the back near N_U57 reduced their input-pad separation from 13.29 mm to 2.37 mm. Although the trial passed the native geometry and courtyard checks, three drills intersected its plotted backside paste and mask openings. One ground drill overlapped pad 2 by 0.081 mm. The active board keeps the previous placement. [Candidate pose and drill intersections](clamp-capacitor-placement-trial.json)

A second N_C97 trial on power revision 638 places the capacitor 2.62 mm from the switch input. The routed 5 V path drops from 21.10 mm to 7.00 mm. The return path measures 2.46 mm through the switch ground via. The minimum whole-board drill gap is 0.120 mm on front mask and paste and 0.105 mm on back mask and paste. The placement clears the nearest modeled body by 6.78 mm and the nearest courtyard by 1.92 mm. To reproduce the preflight board, apply the patch with `git apply` in a separate checkout containing the recorded parent board. The second patch reproduces the fully refilled layout. KiCad reports 283 existing opens, zero geometry and schematic-parity findings, and two retained ERC warnings. Independent checks preserve the connectivity of all 3,481 physical lands. Only In1 and In6 gain ground copper. [Placement patch](clamp-capacitor-backside-638.patch) · [Refill patch](clamp-capacitor-backside-638-refill.patch) · [Checks and board hashes](clamp-capacitor-backside-638.json)

The N_C54 timer trial also clears both faces’ mask and paste openings. Its local source-plane review records the narrower copper paths around N_U23. [Timing capacitor trial](../two-board-n12-timer-capacitor-study-01/README.md)

## Drill file verification

Each hit in the exported plated and nonplated Excellon files matches one native board hole by position, plating, tool diameter and via or component function. The largest coordinate difference on either axis is 0.0005 mm, consistent with three decimal places in the exported millimetre coordinates. The drill files describe nominal tool geometry. Finished-hole tolerances and registration still require fabricator confirmation.

| Board revision | Plated vias | Plated component holes | Nonplated holes | Total drill hits |
| --- | ---: | ---: | ---: | ---: |
| Signal 134 | 1,303 | 334 | 12 | 1,649 |
| Power 653 | 1,955 | 183 | 23 | 2,161 |

The results record the SHA-256 of each tested board. [Signal drill export](signal-drill-export.json) · [Power drill export](power-drill-export.json)

## Reproduction

Run from the repository root with the editable board path in `board`. Use an empty directory in `plots` for each board. The land check uses KiCad 10 Python bindings. The plot check uses Gerbonara 1.6.3 and Shapely 2. Files record the board SHA-256, nearest via and signed clearance for each film.

```sh
review=hardware/fabrication/staging/two-board-via-assembly-review-01
kicad-cli pcb export gerbers --layers F.Paste,B.Paste,F.Mask,B.Mask -o "$plots" "$board"
python3 "$review/verify_drill_export.py" "$board" "$plots/drill-export.json"
python3 "$review/measure_lands.py" "$board" "$plots/lands.json"
PYTHONPATH=. python3 "$review/measure_openings.py" "$board" "$plots" "$plots/lands.json" "$plots/openings.json"
```
