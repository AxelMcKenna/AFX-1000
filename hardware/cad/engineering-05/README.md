# AFX-1000 · Signal S05 and power P05

**Engineering review only. Hold fabrication and power-up.** The signal board still needs the ESS ES9292QPRO package drawing, A_U201 placement and breakout. The power board needs a confirmed stack, thermal solution and installed tests.

[Signal project](signal/signal_main.kicad_pro) · [Power project](power/power_protection.kicad_pro) · [Trace and clock comparison](review.html) · [Component and pin locator](bench.html) · [Qualification plan](qualification.md) · [Previous review](../engineering-04/README.md)

## What changed

I kept the component placements, via positions, pad assignments and schematic connections from S04 and P04. Each change replaces a chain of tracks on one layer, preserving its endpoints, net and width. The comparison replays the edits against the preceding boards and checks the result against the saved KiCad tracks. The offline trace viewer shows one edit at a time in sequence. Open the projects to see nearby copper and pours.

| Layout | Chains revised | Nets touched | Total planar length removed | Acute joints before | Remaining |
|---|---:|---:|---:|---:|---:|
| [Signal](signal/verification.json) | 84 | 53 | 64.69 mm | 99 | [12](signal/bends.json) |
| [Power](power/verification.json) | 163 | 99 | 120.46 mm | 228 | [64](power/bends.json) |

These totals sum changes across different nets. The angle screen counts joints with exactly two same-net track endpoints on one layer, outside that net's pads and vias, with an included angle under 89.99°. It excludes 94 signal and 176 power joints covered by pads or vias. No new sites appeared. Some remaining tracks overlap or join a pour. Inspect the merged copper at the listed coordinates before changing those routes. The count alone cannot predict etch defects or electrical performance.

- **ADC data** fell from 163.455 to 157.262 mm. Two turns of 10.1° and 8.4° became 135° and 134.5°.
- **Word select** fell from 157.457 to 155.766 mm, **DAC data** from 86.638 to 85.229 mm and **SDA** from 189.805 to 189.158 mm. The screened serial paths kept their transitions and none gained length outside projected adjacent ground.
- **Negative bias monitor** near (12.02, 95.91) mm on P05 now has two 122.3° turns in place of the 64.6° turn flagged in P04. The Kelvin sense separation check also passed.

## Audio clock

The [bit clock route](signal/clock.svg) is unchanged. From A_R214.2 to D_U1001.35 it spans 165.345 mm in plane with five vias and two inline header pads. The 3.072 MHz operating example uses two 32-bit slots at 48 kHz. Edge speed and loading matter even at this clock rate.

The [receiver model](signal/clock-load.json) compares 216 combinations for each series resistor. Peaks are relative to the unloaded source step. Settling is the final entry into a ±10% band through 40 ns, measured from the center of the source edge. The thresholds are for comparison. The grid has no probability weighting.

| A_R214 | Peak over 110% | Highest peak | Longest settling time | Multiple 50% crossings |
|---|---:|---:|---:|---:|
| 22 Ω | 61 | 139.2% | 8.05 ns | 0 |
| **33 Ω design** | **20** | **123.2%** | **9.28 ns** | **0** |
| 47 Ω | 0 | 107.5% | 11.69 ns | 0 |
| 68 Ω | 0 | 100.05% | 14.19 ns | 4 |

Keep 33 Ω pending measurements. Compare 47 Ω on the prototype because it reduces peak overshoot across the grid at the cost of longer worst-case settling. Check both edges against real device ratings and timing.

The model cascades eight lossless sections with 40, 55 or 70 Ω impedance and 5.5 or 7 ps/mm propagation delay. It assumes 0.5 pF per via, 1 or 6 pF per header, 5 or 15 pF at the input, 10, 25 or 40 Ω driver resistance and 0.5, 1 or 2 ns rise time. A synthetic 128 ns period separates edges for Fourier reconstruction. The model omits clamping, trace loss, via inductance, coupling, pre-resistor routing, module traces and package parasitics. Replace these assumptions with supplier data and validate using the [prototype procedure](qualification.md).

## Copper and assembly

All 13 [power fills](power/pours.json) on PWR_DC_IN, PWR_V5_REG_SRC and PWR_5V_DIG_SRC retained their geometry. Of four [signal digital 5 V fills](signal/pours.json), only In2 changed, gaining 1.4534 mm² and losing 0.0010 mm². At each inward offset of 0, 0.1, 0.2 and 0.3 mm, each pair of via centers in one continuous fill before the edit remained together after it. This screen compares geometry at equal offsets. Actual impedance, current density and temperature still require verification.

The [local analog feed](power/analog-stack.json) from P_U22.10 to P_J24.1 has a 1 mΩ target. The model uses F.Cu and two inner layers at assumed depths of 0.70 and 0.90 mm, a 0.30 mm bore, 18 and 20 nΩ·m trace and barrel resistivities at 20 °C and a 0.0041 per °C temperature coefficient. The 21 cases cover seven constructions at three mesh pitches.

| Outer / each inner / barrel wall, µm | 85 °C at 0.050 mm mesh | Margin to target |
|---|---:|---:|
| 35 / 35 / 25 | 1.699 mΩ | -0.699 mΩ |
| 70 / 70 / 25 | 1.093 mΩ | -0.092 mΩ |
| 70 / 70 / 35 | 0.944 mΩ | +0.056 mΩ |
| 70 / 70 / 50 | 0.832 mΩ | +0.168 mΩ |
| 85 / 70 / 25 | 1.041 mΩ | -0.041 mΩ |
| 85 / 70 / 35 | 0.893 mΩ | +0.107 mΩ |
| 85 / 70 / 50 | 0.781 mΩ | +0.219 mΩ |

For comparison, the [digital path](power/local-feed.json) P_L20.2 to P_J23.1 with three inner pours and 85/70/50 µm construction models at 0.439 mΩ at 85 °C using the same resistivities and a 0.075 mm mesh. Both estimates exclude joints, external links, self-heating and return paths. Use guaranteed finished copper and bore dimensions to rerun the model. Check the etch clearances for that copper weight, then measure the assembled paths under load.

- The [22 main washer locations](mounts.json) clear a 2.40 mm radius allowing for 4.50 mm outside diameter and 0.15 mm offset. H_NEW3 has 0.116 mm margin. D_H2 and D_H5 still need separate sensor assembly review.
- The [board edges](pair.json) are 1.60 mm apart in the shared XY coordinates. The [housing comparison](power/mechanical-freshness.json) found 338 power and 33 signal placement differences from the old capture. Update the housing model and rerun assembly checks. The [fit study](power/fit-review.scad) uses inherited heights.
- The [ten rear thermal contact options](power/contact-options.svg) still require insulation, compression and loaded temperature checks. Verify the final interface before using the rear plate.
- No through-via drill intersects a plotted mask or paste aperture on [signal](signal/openings.json) or [power](power/openings.json). The [21 signal thermal land intersections](signal/lands.json) on D_U3001 through D_U3004 require agreement on via treatment, stencil and voiding.

## KiCad and reproducibility

KiCad 10.0.8 found zero geometry violations and zero opens among placed parts at refill and reload. [Signal reload](signal/reload.json) retains one schematic mismatch for A_U201. [Signal ERC](signal/erc.json) is clean. [Power reload](power/reload.json) has clean parity. [Power ERC](power/erc.json) retains two ground-pin warnings. N_U19 and N_U24 pin 4 reference PWR_N19_SOURCE and PWR_N12_SOURCE respectively. Pin 5 on both is PWR_AGND. A grounded probe clip on pin 4 could short a negative supply. Verify with suitable isolated instrumentation.

Extract the full archive before testing. From this directory, run `python test_engineering.py` with Python 3.10+ for the frozen reports and `python test_clock_load.py` with NumPy for model controls. The [manifest](manifest.json) pins the delivered files. The following calculations use the repository, KiCad 10 Python bindings, Shapely 2, NumPy and SciPy. Compare their JSON output to the saved reports before refreshing the offline views. The clock plot, review and locator scripts also write local files.

~~~sh
python clock.py
python clock_load.py
for board in signal power
do
    python check.py "$board"
    python bends.py "$board"
    python pour_check.py "$board"
done
python analog_stack.py
python review.py
python bench.py
~~~
