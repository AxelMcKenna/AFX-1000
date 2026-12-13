# P06 rear contact trial

**Engineering candidate only. Hold fabrication and power-up.** This [power project](power/power_protection.kicad_pro) is separate from [engineering-06](../engineering-06/README.md). No change to S06, the ESS reservation or the chassis.

The [earlier fit study](../pcb_review_06/README.md#p06--insulated-rear-contact-options) found rectangles in eight of ten windows at ±0.15 mm placement error per axis. This trial fits **ten of ten** on the same 0.10 mm grid with a 1.50 mm minimum side and at least 0.30 mm clearance to modeled obstacles. Four keep the device center covered throughout movement. The two new options are offset. These are geometric limits only.

![Two rear insulator options with placement tolerances shown over rear part envelopes](contacts.svg)

[2D OpenSCAD pieces](contacts.scad) · [Measured clearances and coordinates](power/audit.json) · [KiCad layout](power/power_protection.kicad_pcb)

## Placement and routing

All dimensions below use millimeters in KiCad board coordinates, viewed from the front. The OpenSCAD file reflects Y and can display the full placement sweep with `travel=true`.

- At P_U101, move P_C101 by −0.30 in Y. Extend its B.Cu PWR_AGND and PWR_DC_IN connections straight into the moved lands, retaining 0.65 and 0.60 widths respectively.
- At P_U22, move P_C241 by +0.32 and P_R241 by +0.23 in Y. The original trace ends stay inside their lands. Leave P_R22, P_C254 and the sense routing in place.
- The nearest rear courtyard gap for each moved part is 0.14. The smallest moved-land to via drill edge gap is 0.5299. Confirm package and assembly tolerances with the assembler.

| Window | Available patch, before → trial | Largest rectangle at ±0.15 | Proposed insulator | Worst obstacle gap | Worst via drill edge gap |
| --- | --- | --- | --- | ---: | ---: |
| P_U101 | 4.8 × 1.6 → 4.8 × 1.9 | 4.4 × 1.5 | 2.5 × 1.5 | 0.370 | 0.400 |
| P_U22 | 4.0 × 1.6 → 4.0 × 2.0 | 3.6 × 1.6 | 3.5 × 1.5 | 0.420 | 0.325 |

The last two columns include the full ±0.15 sweep of the proposed pieces. The largest P_U101 rectangle would cross two drilled vias. The two smaller pieces both clear the modeled bores. The obstacle model uses B.CrtYd, rear mask or paste lands, through pads, enlarged nonplated holes and the [inherited component and tail envelopes](../engineering-06/power/envelopes.json) translated with the parts. The clearance model does not include board warp, rotation, dimensional error in the pieces or compression.

## Remaining checks

P_U101 has 3.75 mm² of saved B.Cu ground fill under the nominal piece. **P_U22 has none.** Its sweep crosses P03_ANA_SET and PWR_V2V5_AUX traces. Do not place a conductive boss here or rely on solder mask for insulation. Check parasitic coupling to SET, dielectric strength and heat spreading before choosing a contact. Both offset pieces need supported pressure, actual gap and compression checks, followed by thermal measurements under load. Recheck the input capacitor loop and supply behavior on a prototype. Follow the [qualification plan](../engineering-06/qualification.md).

## Reproduction

From the repository root, run the saved-data checks using Python 3. For the full native rebuild, use KiCad 10.0.8 CLI, matching Python `pcbnew` bindings, NumPy, SciPy and Shapely 2. Use a fresh output directory. Python assertions must remain enabled.

~~~sh
trial=hardware/cad/p06_contact_trial
python "$trial/test_trial.py"
out=$(mktemp -d)/power
python "$trial/build.py" "$out"
python "$trial/audit.py" "$trial/power" > "$out/recheck.json"
diff -u "$trial/power/audit.json" "$out/recheck.json"
python "$trial/draw.py"
~~~

The native rebuild verifies the source hash, applies the three shifts and two trace changes, then refills and saves the zones. Compare [refill DRC](power/drc.json), [fresh reload DRC](power/reload.json) and [ERC](power/erc.json). Both PCB runs found zero violations, zero unconnected items and zero schematic parity issues, with no checks ignored. The two existing GND1 warnings on N_U19 and N_U24 remain visible. Check their separate negative supply references with isolated instrumentation.

The geometric audit compares all 3,481 netted pad assignments and 734 physical pad groups, 3,252 vias and 656 zone definitions against the source. It recomputes the ten contact patches and checks the two proposed insulators separately for drill clearance. The saved-data test limits fill changes to the P_U101 rear ground spreader.
