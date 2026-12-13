# Power and protection · main washer clearance

[KiCad 10 project](power_protection.kicad_pro) · [Board](power_protection.kicad_pcb) · [Front copper](plots/power_protection-F_Cu.svg) · [Rear copper](plots/power_protection-B_Cu.svg) · [Parent revision](../thermal-clearance-02/README.md)

**Engineering review only. Do not fabricate or power the assembly.** The board has zero open connections. The main washer check passes on both boards with the specified registration allowance. The installed housing, thermal solution, heavy-copper stackup and circuit performance still need qualification. The signal project is missing the ESS codec footprint.

[![Seven repaired washer locations](washers.svg)](washers.svg)

## Mount repair

The [previous inspection](../thermal-clearance-02/mounts.json) found 32 front track segments and 11 via annuli inside seven power-board bearing areas. The [repair](mount-changes.json) replaces 81 segments with 112 on their original layers, preserving widths. It moves those 11 vias and two nearby sense vias to make space at N_H102. The via count and drill diameters are unchanged. Thirteen F.Cu keepouts exclude tracks, vias and pours at the power mounts. Pads remain allowed for the nonplated holes and are checked separately.

The [updated screen](mounts.json) uses the project's 4.50 mm maximum washer diameter plus 0.15 mm radial registration allowance. It checks tracks, vias, graphics, pads and filled copper without crediting solder mask. The assembly guard verifies 12 signal and 23 power nonplated pads are drill-only. The temporary inspection copy omits only empty single-layer internal zone outlines, listed by ID in the report. D_H2 and D_H5 belong to the sensor assembly and require separate review.

| Board | Mount | Prior hits | New gap beyond 2.4 mm radius (mm) | Nearest object |
|---|---|---:|---:|---|
| Signal | A_H1 | 0 | 4.18408 | pad:A_K601:1 |
| Signal | A_H2 | 0 | 2.64195 | via:832 |
| Signal | A_H3 | 0 | 4.75791 | pad:A_J602:6 |
| Signal | A_H4 | 0 | 4.02733 | track:6549 |
| Signal | A_H5 | 0 | 1.49919 | via:887 |
| Signal | A_H6 | 0 | 5.03693 | track:6545 |
| Signal | D_H1 | 0 | 0.23033 | track:3071 |
| Signal | D_H3 | 0 | 1.72333 | via:198 |
| Signal | D_H4 | 0 | 0.00850 | track:1347 |
| Power | H_NEW1 | 3 | 0.01924 | track:18034 |
| Power | H_NEW10 | 0 | 0.69883 | track:9000 |
| Power | H_NEW11 | 0 | 20.19737 | track:17865 |
| Power | H_NEW2 | 0 | 0.14925 | track:2543 |
| Power | H_NEW3 | 9 | 0.03277 | track:16392 |
| Power | H_NEW4 | 1 | 0.03129 | via:1982 |
| Power | H_NEW5 | 3 | 0.02836 | track:6010 |
| Power | H_NEW6 | 0 | 1.20344 | via:1367 |
| Power | H_NEW7 | 0 | 2.26302 | pad:F_R3:1 |
| Power | H_NEW8 | 1 | 0.04919 | via:1802 |
| Power | H_NEW9 | 0 | 1.54183 | via:695 |
| Power | N_H101 | 12 | 0.02601 | track:8131 |
| Power | N_H102 | 14 | 0.01151 | track:14305 |

The tightest power gap is 0.0115 mm at N_H102. The tightest signal gap is 0.0085 mm at D_H4. Check copper registration, actual screw and washer centering, drilling tolerance and seating before accepting these margins.

## Electrical checks

KiCad 10.0.8 reports zero geometry violations, unconnected items, schematic differences or ignored checks on [refill](drc.json) and [reload](reload.json). [ERC](erc.json) retains the two isolated GND1 warnings at N_U19 and N_U24 pin 4. Both isolated references require independent review.

The [comparison](comparison.json) checks all 1,101 footprints, 3,481 assigned pads, 734 physical groups, 3,252 vias and 3,105 stationary fill contacts. All footprints and original zone boundaries remain in place. Review the changes in local plane coverage around the relocated barrels. The [3,458 drill hits](drill-export.json) match the board. No via drill intersects a [surface land](lands.json) or a [mask or paste opening](openings.json).

The relocated ground stitch near N_H102 still connects to In1, In6, In7 and In8. Verify the changes to the actual return fields around the bore and along the N12 paths. The retained [rear spreader geometry](../thermal-clearance-02/spreaders.json) has no displaced vias.

The H_NEW5 diversion on PWR_N19 increases the length outside projected In1 ground from 15.15 to 15.55 mm. Review the long reference gap and return path. Input supply area falls by 0.56 mm² on In2 and 0.26 mm² on In3. Check the local current density around the revised clearances.

The [center layers](distribution.svg) feed the analog rail and fan. The [local digital estimate](local-feed.json) reproduces the earlier result. The [5 V models](resistance.json) below use 85 µm faces, 70 µm inner copper and 50 µm plated walls at 85 °C. These are numerical sensitivity cases. Verify the [construction assumptions](../native-routes-0/README.md#electrical-estimates), [stud links](ports.json), [common return](returns.json), transients, surge behavior and temperatures with actual hardware.

| Path | Grid (mm) | Before (mΩ) | After (mΩ) |
|---|---:|---:|---:|
| Analog regulator to stud | 0.075 | 0.74515 | 0.74517 |
| Analog stud to disconnect | 0.15 | 1.20590 | 1.20568 |
| Digital stud to fan | 0.125 | 5.66605 | 5.66605 |

## Installed geometry

The [board spacing check](pair.json) measures 1.60 mm between board profiles with no same-side courtyard collisions. The [housing comparison](mechanical-freshness.json) is **stale**. Relative to the r125 capture, 27 signal and 336 power footprint poses have changed, including 8 signal and 178 power side changes. This includes changes made before the washer repair. Refresh the receiving envelopes and rerun the full assembly workflow. The previous 169 housing tests apply only to the previously selected boards.

The [provisional box comparison](envelopes.json) moves all 363 changed bodies and the two F_C203 tails using the new poses. It keeps the old height allocations and includes the new courtyards. Three conservative boxes intersect. The earlier M_C40 0805 allocation overlaps M_R82 and M_R107. The actual M_C40 uses a [TDK 0402 footprint](libraries/TB05_M_RMX_E13.pretty/C1005X7R1H104K050BB_0402.kicad_mod) with courtyard gaps of 0.120 mm and 0.295 mm respectively. The bounding box around the rotated P_C41 overlaps P_C70, whose actual courtyard clears P_C41 by 1.187 mm. Confirm maximum bodies, assembly tolerances and heights before using these allocations. The provisional boxes do not replace the selected assembly model.

The [thermal survey](thermal-regions.json) still has six projected contacts overlapping 31 rear courtyards. The [rear ground spreaders](ground-spreaders.svg) retain their fills and all 31 associated vias. See the [rear placement changes](rear-clearance.svg), [19 V bypass check](bypass.json) and [thermal assumptions](../thermal-clearance-02/README.md). Review isolation, pressure, temperature rise and the actual heat path. No exposed-pad via array has been added.

## Trace review

Lengths cover only the changed chains. Columns on the right measure centerlines outside the adjacent In1 or In8 ground where applicable. A dash indicates a layer without a designated adjacent ground in this screen. The projection includes clearance voids and cannot prove return impedance. Recheck coupling, reference noise, the N12 startup and watchdog paths, protection thresholds and switching behavior before use.

| Net | Layer | Width (mm) | Before (mm) | After (mm) | Outside ground before (mm) | After (mm) |
|---|---|---:|---:|---:|---:|---:|
| P19_UV_SENSE | F.Cu | 0.26 | 7.505 | 8.531 | 0.000 | 0.000 |
| PWR_V5_REG | In2.Cu | 0.2 | 1.062 | 1.254 | 0.540 | 0.504 |
| PWR_V5_REG | In6.Cu | 0.2 | 4.289 | 4.375 | — | — |
| N12_UV_OK | In6.Cu | 0.2 | 3.250 | 3.271 | — | — |
| REF_2V5 | B.Cu | 0.2 | 2.758 | 2.846 | 0.000 | 0.000 |
| NBIAS_L_INV | F.Cu | 0.2 | 16.546 | 21.358 | 0.000 | 0.000 |
| 5V_DIG_OV_OK | F.Cu | 0.2 | 5.828 | 6.113 | 0.537 | 0.505 |
| 5V_DIG_OV_OK | In2.Cu | 0.2 | 3.671 | 9.675 | 0.537 | 0.500 |
| PWR_SWITCH_SUPPLY | B.Cu | 0.2 | 15.274 | 14.326 | 0.500 | 0.500 |
| PWR_SWITCH_SUPPLY | In6.Cu | 0.2 | 21.300 | 23.400 | — | — |
| PWR_P12 | In2.Cu | 0.2 | 4.900 | 5.056 | 0.500 | 0.501 |
| PWR_P12 | In6.Cu | 0.2 | 3.606 | 3.324 | — | — |
| V5_REG_OV_OK | In2.Cu | 0.21 | 7.548 | 7.599 | 0.000 | 0.000 |
| PWR_N19 | F.Cu | 0.2 | 21.655 | 21.704 | 15.149 | 15.545 |
| N19_COMPLETE | In2.Cu | 0.2 | 5.798 | 5.033 | 0.500 | 0.502 |
| N19_COMPLETE | In3.Cu | 0.2 | 5.586 | 6.374 | — | — |
| N19_NOT_COMPLETE | In3.Cu | 0.2 | 4.233 | 5.359 | — | — |
| N12_BIAS_HOST5 | F.Cu | 0.2 | 9.480 | 9.550 | 1.001 | 1.026 |
| PWR_N12_OV_OK | F.Cu | 0.24 | 8.763 | 11.155 | 0.528 | 0.529 |
| PWR_N12_OV_OK | In2.Cu | 0.24 | 3.584 | 2.716 | 0.526 | 0.573 |
| PWR_N12_OV_OK | In6.Cu | 0.2 | 1.059 | 1.655 | — | — |
| N12_F_TIMEOUT | F.Cu | 0.2 | 8.839 | 7.255 | 1.008 | 1.002 |
| N12_F_TIMEOUT | In7.Cu | 0.2 | 3.960 | 5.560 | 0.500 | 0.501 |
| N12_NOT_WDO | B.Cu | 0.2 | 1.354 | 2.351 | 0.539 | 0.509 |
| N12_NOT_WDO | In2.Cu | 0.2 | 1.050 | 1.110 | 0.500 | 0.503 |
| N12_NOT_READY | B.Cu | 0.2 | 0.778 | 1.700 | 0.500 | 0.501 |
| N12_NOT_READY | In3.Cu | 0.2 | 2.800 | 2.302 | — | — |
| PWR_N19_SOURCE | B.Cu | 0.2 | 10.038 | 10.336 | 0.500 | 0.523 |
| N12_CR_TOP | F.Cu | 0.5 | 13.293 | 13.787 | 0.525 | 0.526 |
| N12_COMPLETE | F.Cu | 0.26 | 6.865 | 6.868 | 0.836 | 0.841 |
| N12_NOT_WDO | F.Cu | 0.2 | 10.081 | 11.173 | 0.503 | 0.500 |
| N12_NOT_WDO | In6.Cu | 0.2 | 4.448 | 3.441 | — | — |
| N12_DRAIN_SENSE | B.Cu | 0.215 | 3.972 | 4.404 | 0.503 | 0.524 |
| N12_DRAIN_SENSE | In3.Cu | 0.215 | 5.458 | 4.675 | — | — |
| PWR_N12_OV_SENSE | In3.Cu | 0.2 | 2.828 | 2.999 | — | — |
| PWR_N12_OV_SENSE | In6.Cu | 0.2 | 1.157 | 1.045 | — | — |
| N12_CONTROLLER_ON | In3.Cu | 0.24 | 9.472 | 9.737 | — | — |
| PWR_PROTECT_REF | F.Cu | 0.2 | 7.103 | 8.024 | 1.001 | 1.002 |
| N12_START_CONDITIONED | F.Cu | 0.2 | 12.652 | 12.504 | 0.000 | 0.000 |

## Reproduce

Use KiCad 10 with Python bindings, Shapely 2, NumPy and SciPy. Start in this folder. Repeat the [drill and mask checks](../../../fabrication/staging/two-board-via-assembly-review-01/README.md) after changes.

~~~sh
kicad-cli pcb drc --refill-zones --all-track-errors --severity-all --schematic-parity --format json -o /tmp/mount-drc.json power_protection.kicad_pcb
kicad-cli pcb drc --severity-all --schematic-parity --format json -o /tmp/mount-reload.json power_protection.kicad_pcb
kicad-cli sch erc --severity-all --format json -o /tmp/mount-erc.json power_protection.kicad_sch
python ../check_mount_layout.py ../thermal-clearance-02 .
python ../check_thermal_regions.py .
python ../check_p19_bypass.py ../native-routes-0 .
python ../check_local_feed.py . ../native-routes-3
python ../check_supply_resistance.py ../native-routes-3 .
python ../check_power_ports.py .
python ../check_consolidated_returns.py .
python ../../check_pair_outline.py power_protection.kicad_pcb ../../signal_completion/native-routes-137/signal_main.kicad_pcb
python ../../check_envelopes.py . power_protection.kicad_pcb ../../signal_completion/native-routes-137/signal_main.kicad_pcb
python ../../test_review_pair.py
~~~

Run the following commands from the repo root. The assembly freshness command returns 1 while the housing capture differs.

~~~sh
power=hardware/cad/power_completion/mount-clearance-01/power_protection.kicad_pcb
signal=hardware/cad/signal_completion/native-routes-137/signal_main.kicad_pcb
python -m hardware.cad.check_pair_mounts "$power" "$signal"
python -m hardware.cad.two_board_installation_06.workflow_adapter.pcb_freshness --power "$power" --signal "$signal" --capture hardware/cad/assembly_workflow/pcb_updates/r125/capture.json --output /tmp/assembly-delta.json
~~~
