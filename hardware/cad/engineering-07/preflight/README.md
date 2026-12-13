# AFX-1000 prototype review · S7R and P06-T4

**Hold fabrication, purchasing, assembly and power-up.** S7R is an optional signal-board trial. The [gallery](../../studio/viewer.html#pcbs) shows both trials and preserves the S07 and P06 baselines for comparison. T4 is a separate power-board trial with its own [via schedule](../cooling/t4/via-treatment.csv) and cooling kit. Neither trial has been validated on hardware.

[Trial pair, front](../../../../docs/assets/hardware/afx1000-s7r-t4-front.jpg) · [Back](../../../../docs/assets/hardware/afx1000-s7r-t4-back.jpg) · [Installed](../../../../docs/assets/hardware/afx1000-installed.jpg) · [Exploded assembly](../../../../docs/assets/hardware/afx1000-exploded.jpg)

## Signal returns

| BCLK at D_J1005 | Right DAC negative output |
| --- | --- |
| [![Ground via above D_J1005 pin 2](../../../../docs/assets/hardware/afx1000-s7r-clock.jpg)](../../../../docs/assets/hardware/afx1000-s7r-clock.jpg) | [![Ground via next to the right DAC negative output transition](../../../../docs/assets/hardware/afx1000-s7r-dac.jpg)](../../../../docs/assets/hardware/afx1000-s7r-dac.jpg) |

*Each image centers on the added ground via. Select a view to see the surrounding copper at full resolution.*

Two 0.60 mm ground vias with 0.30 mm drills join LINK_AGND on In1, In4 and In6. Distances below run from each transition center to the nearest ground via center.

| Transition | S07 | S7R | New via X, Y in mm |
| --- | ---: | ---: | --- |
| BCLK at D_J1005 pin 2 | 3.549 mm | 1.509 mm | 208.377, 65.500 |
| Right DAC negative output at X108.35 Y76.45 | 3.444 mm | 1.192 mm | 108.643, 75.295 |

The [KiCad comparison](returns.json) found no changes to existing track or via geometry, placements or pad groups. Eight net and layer fills retained their anchors without splits. [Refill](refill.json) and [reload](reload.json) passed DRC and schematic parity. All 1,739 drill hits matched. The two added vias introduce no mask or paste openings.

These distances describe layout geometry. BCLK still has five signal vias and 165.34 mm of planar copper. The right DAC nets still differ in total planar copper by 13.19 mm, including branches. Do not infer differential delay from those totals. Retain the 33 Ω source resistor for the first comparison. Measure receiver crossings, timing margin and left/right noise and distortion using the [prototype procedure](../qualification/PROTOTYPE.md) before selecting a revision.

Both signal projects retain the provisional ES9292QPRO package and nine exposed bores at A_U201. Confirm the ESS land pattern, stencil and exposed pad treatment before release. The S07 legend correction leaves its copper unchanged.

## Power fabrication review

[Rear of P_C254, centered on the new supply via](../../../../docs/assets/hardware/afx1000-t4-feed.jpg). This view shows the drill location before the specified fill and cap.

[Native and plotted results](t4.json) cover the restored T4, including the added via at P_C254. Saved and refilled DRC passed with zero opens and parity errors. All 3,459 drill hits matched, including 3,253 through vias.

- The sole rear mask and paste via intersection is at P_C254 pad 1. Require resin fill, planarization, copper caps and a solderable rear finish. The two capped P_U20 vias require continuous rear mask. No front opening intersects a T4 via bore.
- With the local clearance exceptions removed on inspection copies, T4 has 16 gaps of 0.15 mm at P_U20 and P_U23. S07 has 22 at four VSSOP devices. Obtain fabricator approval for the actual stackups, finished etch gaps, drilling and via process. See the [baseline review](../qualification/README.md).
- N_U19 and N_U24 still have GND1 warnings on pin 4. Verify the isolated source references and bypass paths independently. Tying them to system ground would change the circuit.

## Assembly sequence to verify

1. Check the [matched T4 shell and thermal kit](../cooling/t4/README.md) without power. Use the [witness sheet](../cooling/t4/fit-template.csv) to record insulation, flatness, edge clearance, gap and imprint before accepting the thermal contacts.
2. Trial-fit the boards with the control stack removed. A vertical [insertion screen](access.json) of 2,070 body and tail boxes found no additional crossings against the T4 shell, frame, rear panel or fan surfaces, including a 0.25 mm expansion. The coarse I_J1 and I_S1 boxes overlap the rear panel in their installed position. Check real jack insertion, switch travel, panel thickness and fastener access.
3. Check the [pin map](pins.csv) against the mating harness before closing the panel. It lists 397 numbered pad positions on 78 J references in native PCB coordinates. It includes direct wiring and probe points. A row does not imply a fitted connector.
4. Trial-fit M_J4, A_J603 and M_J3 first. Check socket height, latch access, bend radius, strain relief and panel motion with the real harness. Keep wires clear of fans, thermal probes and the lever.

| Connector | First overhead surface | First sampled contact above modeled body |
| --- | --- | ---: |
| M_J4 | Display | 6.0 mm |
| A_J603 | Display | 7.5 mm |
| M_J3 | Panel mechanism | 10.0 mm |

The access test extends 61 front vertical connector envelopes upwards in 0.5 mm increments to 30 mm, adding 0.25 mm per side in XY. It uses 33 installed meshes above and around the boards. These values flag cases to check. Actual housing and cable shapes, neighboring cable bundles, tools, board flex, internal volumes and dynamic sweeps remain unverified.

## Sourcing

[Native records](parts.csv) reconcile 1,553 schematic references and 26 board-only mounting features. [Grouped review](sourcing.csv) retains board, value, footprint, reference lists and the origin of each suggestion.

- 539 positions have candidate codes in the KiCad fields or descriptions. Review packaging suffixes, specifications and any hold text in the source values.
- 327 more have suggested parts for common resistors and capacitors, including 291 with an alternate. Check voltage, pulse and power ratings, tolerance, noise, temperature coefficient, effective capacitance under bias, land geometry and availability before approving any part.
- 146 precision resistor positions have proposed codes from [Vishay PLT 60030, pages 1–2](https://www.vishay.com/docs/60030/plt.pdf), revision 11 May 2026. The 0805 series tops out at 260 kΩ and footnote 2 limits the 0.01% grade to values above 250 Ω. T1 is a 1,000-piece reel option. Confirm a practical prototype quantity, long-term drift and working stress separately.
- 534 remain unresolved. The 26 mechanical features, five PCB features, excluded P_J103 probe pads and held A_U201 have no proposed purchase codes.

Quantities count design references for one pair. No supplier, substitution or availability approval is implied.

## Reproduce

Run from the repository root with Python 3.12 and GNU patch. The offline tests check the [input and report hashes](manifest.json). The [CI workflow](../../../../.github/workflows/pcb.yml) also exercises the assembly, gallery, power and cooling regressions. Native KiCad checks run separately.

~~~sh
p=hardware/cad/engineering-07/preflight
work=$(mktemp -d)
python "$p/test_preflight.py"
python "$p/returns.py" --restore "$work/S7R"
python "$p/../cooling/t4/project.py" --restore "$work/T4"
python "$p/bundle.py" "$work/review.zip"
~~~

For a fresh review use KiCad 10.0.8 with matching pcbnew, Gerbonara, Shapely 2, NumPy and SciPy. Use the [studio mesh export](../../studio/README.md#reproduce) for the installed meshes. Use new directories for every run.

~~~sh
python "$p/manufacturing.py"
python "$p/returns.py" "$work/rebuilt"
python "$p/verify_returns.py" "$work/rebuilt"
cmp "$work/S7R/signal_main.kicad_pcb" "$work/rebuilt/signal_main.kicad_pcb"
python "$p/parts.py" "$work/T4"
python "$p/sourcing.py"
python "$p/access.py" "$MESH_DIRECTORY"
~~~

Inspect any refill differences, the saved reports, and the via schedule. If adopting a revised trial, regenerate the zero-context S7R.patch against S07 and copy its refill and reload reports. Refresh the manifest with manifest.py only after reviewing the changes, then rerun the tests. The bundle contains separate native projects, witness forms and offline stimuli. It excludes CAM exports.
