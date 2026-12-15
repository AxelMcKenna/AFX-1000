# AFX-1000 · S07 signal board and P06 power candidate

**Engineering review only. Hold fabrication, assembly and power-up.** The codec footprint still uses the unconfirmed ES9291Q mechanical proxy. A_U201 is excluded from trial placement and BOM output, but plotting would include the trial copper. Keep this project separate from S06.

[S7R and T4 prototype review](preflight/README.md) · [Fabrication review, stackups and thermal contacts](qualification/README.md) · [Prototype measurements](qualification/PROTOTYPE.md) · [Underbody cooling and STEP files](cooling/README.md)

[Signal project](signal/signal_main.kicad_pro) · [Power contact candidate](../p06_contact_trial/power/power_protection.kicad_pro) · [Assembly volumes](assembly.scad) · [Copper measurements](audit.json) · [Power models](feeds.json)

[See the P06-T4 analog feed and cooling trial](cooling/t4/README.md) for the additional capped via, revised ceramic bases and measured-fit worksheet. Keep its board, via schedule and mechanical files together.

### Baseline board views

[Front](../../../docs/assets/hardware/afx1000-s07-p06-front.jpg) · [Back](../../../docs/assets/hardware/afx1000-s07-p06-back.jpg) · [P06 thermal contacts](../../../docs/assets/hardware/afx1000-p06-contact-detail.jpg)

## ESS codec routing trial

S07 combines the [ES9292QPRO pinout](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf#page=12) with provisional dimensions from the [ES9291Q drawing](https://www.esstech.com/wp-content/uploads/2026/10/ES9291_DS_v0.3.1.pdf#page=173). The [reopened layout](signal/reload.json) passed the connectivity, design-rule and schematic parity checks. ESS still needs to confirm the package, land pattern and stencil before fabrication.

[Inspect the bare S07 routing around A_U201](../../../docs/assets/hardware/afx1000-s07-detail.jpg)

[![S07 with a provisional A_U201 body and the front reference capacitors](../../../docs/assets/hardware/afx1000-codec-mounted.jpg)](../../../docs/assets/hardware/afx1000-codec-mounted.jpg)

| Front lands and exposed pad | Rear reference capacitors |
| --- | --- |
| [![Forty-eight perimeter pads and nine holes under pad 49](../../../docs/assets/hardware/afx1000-codec-lands.jpg)](../../../docs/assets/hardware/afx1000-codec-lands.jpg) | [![Underside of A_U201 with the 100 nF reference capacitors](../../../docs/assets/hardware/afx1000-codec-back.jpg)](../../../docs/assets/hardware/afx1000-codec-back.jpg) |

*CAD renders from the saved S07 layout. Component bodies and finishes are illustrative.* [Inspect all 49 pads offline](../studio/viewer.html#codec) · [Full board views](../../../AFX-1000.md#current-hardware-two-main-pcbs)

![Planar routes from the codec to the six reference capacitors, with separate scale bars](references.svg)

## What changed

The comparison starts from the [routed S06 experiment](../ess9292_routing/README.md). The published S06 board retains its vacant codec reservation. S07 moves nine capacitors and shifts A_R606 by 0.34 mm to clear the new PLL capacitor courtyard. The values, packages and pin assignments are unchanged. Each reference pair branches directly at its codec escape via. The 100 nF parts on ADC1, ADC2 and DAC are on the back. Their 1 µF partners are on the front.

| Reference | Pin | Part | S06 trial, mm | S07, mm | S07 vias |
|---|---:|---|---:|---:|---:|
| ADC1 | 14 | C212 / C213 | 86.27 / 83.19 | 3.24 / 2.91 | 1 / 0 |
| ADC2 | 21 | C214 / C215 | 22.93 / 25.69 | 3.28 / 2.91 | 1 / 0 |
| DAC | 6 | C203 / C204 | 28.33 / 31.38 | 3.91 / 3.81 | 1 / 0 |
| PLL | 24 | C210 / C211 | 17.84 / 25.14 | 5.58 / 3.86 | 0 / 1 |
| PLL low noise | 23 | C209 | 16.73 | 4.49 | 1 |

Values estimate the shortest connected centreline to pad 1. They include joins inside pads and omit vertical travel. The audit handles small coordinate differences at inherited track ends. Each ground pad is within 2 mm of an In1 ground via in XY. The 4 mm and 6 mm route limits in the tests are local regression targets. [ESS layout guidance, p. 179](https://www.esstech.com/wp-content/uploads/2026/08/ES9292_DS_v0.1.pdf#page=179) gives qualitative placement guidance. Loop impedance, stability and noise require measurements.

## Routing tradeoffs

- **ADC inputs.** Each channel follows one side of the converter. Estimated paths to opposite pads of C103 change from 30.76 / 40.23 mm to 32.65 / 31.82 mm. The two paths to C117 change from 40.01 / 28.31 mm to 35.25 / 38.01 mm. The branches include different via counts and remain electrically asymmetric.
- **DAC outputs.** The paths to U302 pins 6 and 2 shorten from 28.76 / 20.66 mm to 25.60 / 15.00 mm. The mismatch increases from 8.10 to 10.60 mm. Preserve the short paths and review the I/V stage placement and parasitics before release.
- **DAC data.** The run to A_J203.5 gains about 2.1 mm and drops from three vias to two. There is a new ground stitch at each transition. The selected digital and analog copper overlaps all have intervening ground fill in projection. This screen does not establish high-frequency return impedance.
- **Clock.** The inherited 165.345 mm bit clock from A_R214 still has five vias and two inline header pads. Keep 33 Ω pending receiver measurements. Compare 47 Ω using the [clock procedure](../engineering-06/qualification.md#audio-clock-comparison-on-a-qualified-prototype). The word-select source still has 3.83 mm outside the adjacent saved ground projection, including antipads.
- **Remaining analog work.** The separate low-noise reference connections at pins 10 and 13 grew to about 11.8 and 9.3 mm. Review those, the core and supply bypass paths and the right DAC channel before freezing the floorplan.

## Power and mechanical fit

The [P06 insulated contact candidate](../p06_contact_trial/README.md) moves three rear passives. All ten modeled windows accept a patch at ±0.15 mm, four with continuous centre coverage. P_U22 lies over SET and auxiliary copper. Require an electrically insulating interface. Verify pressure, insulation and hot temperatures under load.

The digital via bank in [local23.json](local23.json) preserves the source and sink coordinates from native-routes-3. Both [feed calculations](feeds.json) use the candidate's filled copper. At 85 °C the analog P_U22.10 to P_J24.1 path models at 1.699 mΩ for 35/35/25 µm, 1.093 mΩ for 70/70/25 µm and 0.781 mΩ for 85/70/50 µm on the 0.05 mm mesh. These are outer copper, each main inner sheet and via wall. The target is 1 mΩ. Get guaranteed finished minima, bores, layer depths, etch and spacing limits for the ten-layer construction. Rerun with the quoted values. Check the two isolated negative reference ERC warnings with isolated instrumentation. Confirm local feeds and complete links using four-wire measurements.

[Assembly data](assembly.json) starts with the S06 envelopes already updated from r125. The OpenSCAD file shows board outlines and component and tail volumes. Orange marks the 14 candidate changes, including the provisional codec. Red identifies five inherited box intersections. Check M_C40 with M_R82 and M_R107, P_C201 with P_C211, P_C221 with P_C231, and P_C41 with P_C70. These overlaps need actual body dimensions. The codec height allowance of 1.5 mm is provisional. The screen excludes full harnesses, housing fit, fastener access and cooling qualification.

## Reproduce and qualify

Run from this folder in the full hardware checkout. Use KiCad 10.0.8 CLI and its matching pcbnew Python bindings, NumPy, SciPy and Shapely 2. Leave Python assertions enabled. The builder requires a fresh output path.

~~~sh
python build.py /tmp/afx-s07-check
cmp signal/signal_main.kicad_pcb /tmp/afx-s07-check/signal_main.kicad_pcb
python audit.py
python assembly.py
python power.py
python diagram.py
python test_s07.py
~~~

Before ordering, obtain the actual ES9292QPRO land, exposed-pad and stencil drawing. Confirm the nine 0.30 mm codec bores with the board shop and assembler for filled, planarized and copper-capped processing. Review the 21 inherited LED-driver thermal land intersections separately. Repeat the audits with the approved package and follow the [prototype procedure](../engineering-06/qualification.md). No manufacturing outputs are included.

After electrical and mechanical approval, use settled 48 kHz stereo recordings and a shared-clock 997 Hz source, driving one side at a time through a unity path. Record both directions, terminated silence and analyzer loopback. Repeat with LEDs, SD activity and cooling enabled. Use signed PCM or float. Supply measured F06 counters in the order blocks, maxCallbackUs and deadlineMisses.

~~~sh
python bench.py left.wav left --counters "$BLOCKS" "$MAX_US" "$MISSES"
python bench.py right.wav right
python bench.py terminated.wav silence
~~~

The utility reports per-second, unweighted 20 Hz–20 kHz results. It checks for clipping and adjacent-bin leakage. A null dB value means zero calculated amplitude. Noise is relative to a full-scale sine. Calibrate gain and check the analyzer floor separately. The 2,400 µs firmware guard leaves margin within the nominal 2,667 µs block period. These counters measure the processing callback only. Also check DMA errors, startup, loss of clocks, bypass, brownouts, timing under peak DSP load and sustained thermal behavior on the assembled unit.
