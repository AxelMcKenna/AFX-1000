# S06 experimental ES9292QPRO routing

**Hold fabrication, assembly and power-up.** This project connects A_U201 using the [unverified trial footprint](../ess9292_trial/README.md). The pinout comes from ES9292PRO documentation. The land, exposed-pad and stencil dimensions use ES9291Q as a mechanical proxy. Obtain the ES9292QPRO package drawing or written confirmation from ESS before accepting any of this copper.

[Open the KiCad project](signal/signal_main.kicad_pro) · [Board](signal/signal_main.kicad_pcb) · [Codec schematic](signal/A_codec.kicad_sch) · [Geometry audit](signal/audit.json) · [Trial package drawing](../ess9292_trial/ES9292QPRO-trial.pdf)

## What changed

The trial places A_U201 on F.Cu at (92, 72) mm, rotated 90° in KiCad. This puts the serial pins near the three existing series resistors on the back. The copied project releases only the two 16 × 16 mm codec reservation keepouts. [S06](../engineering-06/signal/signal_main.kicad_pro) retains both. All 477 existing placements, 10,473 existing tracks and vias, 414 remaining zone definitions and 1,631 existing netted pads across 425 physical groups are preserved. Fills were recalculated.

A_U201 is excluded from the trial BOM and position files. The board and schematic use the same local Trial footprint. **Fabrication plots would still include the trial copper.** No manufacturing package is provided.

The hand-planned fanout feeds 29 non-ground connections. A grid search found paths from the fanout to existing copper. The final [route coordinates](routes.json) include manual clearance, angle and via corrections. Coordinates are millimeters in KiCad's front view. Each vertex lists X, Y and a layer index. Indices 0–4 mean F.Cu, In2.Cu, In3.Cu, In5.Cu and B.Cu. A change of index at a fixed position is a through via. New tracks are 0.20 mm wide. The layout adds 331 segments, 48 non-ground vias and 18 ground vias.

## Electrical checks

KiCad 10.0.8 reported zero violations, opens and schematic parity findings on both [full refill](signal/drc.json) and [reload](signal/reload.json). [ERC](signal/erc.json) also passed. No checks were ignored or excluded. The saved-board audit confirms that 41 numbered pads reach the intended existing copper. Pins 11, 34, 36 and 39–43 remain intentional no-connects.

| Pin | Path | Added planar length, mm | Through vias | Nearest new ground via at each transition, mm |
| ---: | --- | ---: | ---: | --- |
| 26 | MCLK to A_R213 | 6.933 | 0 | — |
| 31 | BCLK to A_R214 | 6.374 | 1 | 0.85 |
| 32 | WS to A_R215 | 5.645 | 1 | 1.87 |
| 33 | ADC data to A_R216 | 7.899 | 1 | 1.82 |
| 35 | DAC data to existing network | 97.852 | 3 | 1.67, 2.23, 0.82 |

Distances exclude vertical travel and inherited traces. Ground-via distances are center to center. Review the long DAC data path, including its return transitions and receiver waveform. The analog layout also warrants another pass. For example, the two right ADC branches add 28.79 and 19.59 mm to different points in their networks, and the DAC buffer reference adds 28.31 mm. Evaluate bypass placement, reference noise and analog symmetry with the final package and stackup. See the [qualification plan](../engineering-06/qualification.md).

## Ground and assembly

Eleven ground pins route directly inward to pad 49, which shares LINK_AGND. Its nine vias use 0.30 mm drills and 0.65 mm copper on 1.36 mm pitch. Nine additional return stitches use 0.30 mm drills and 0.60 mm copper. All 18 ground vias intersect saved In1 and In4 ground fills. All nine exposed-pad vias also intersect B.Cu ground. Eight intersect In6 ground. The annulus at (93.36, 73.36) has no In6 overlap.

Inside the nominal 7 × 7 mm package projection, saved ground fills cover 49.00 mm² on In1, 49.00 mm² on In4, 33.39 mm² on In6 and 48.28 mm² on B.Cu. The coverage calculation uses the saved fill polygons, before subtracting drills. These checks establish geometry only. Validate actual return impedance, signal integrity and thermal performance separately.

The nine exposed-pad bores sit in the mask opening. Specify and qualify filled, planarized and copper-capped vias with the fabricator and assembler, then review stencil registration and voiding. The minimum distance from any new drill edge to any other numbered land is 0.368 mm, excluding pad 49. Recheck the entire breakout and the [package assumptions](../ess9292_trial/README.md) when ESS responds.

## Reproduce

From the repository root, run the saved-data tests with Python 3. The full rebuild needs KiCad 10.0.8 CLI, matching Python pcbnew bindings, Shapely 2 and the full repository. Keep assertions enabled. The builder refuses to overwrite an existing directory.

~~~sh
trial=hardware/cad/ess9292_routing
python "$trial/test_routing.py"
out=$(mktemp -d)/signal
python "$trial/build.py" "$out"
python "$trial/audit.py" "$trial/signal" > "$out/recheck.json"
diff -u "$trial/signal/audit.json" "$out/recheck.json"
~~~

The builder checks both source hashes, exports the copied schematic's pin map, reconstructs the board, refills and saves it, runs both DRC passes and ERC, and audits the reopened layout. Review the generated reports before adopting any changes.
