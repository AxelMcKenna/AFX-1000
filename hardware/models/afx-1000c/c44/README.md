# AFX-1000C · C44 fixed stereo input

**Mechanical warning.** The insert paired with this revision lacks the four chassis mounting holes. Keep these files for comparison only. The [C46-M1 review](../c46/README.md) restores the holes and checks the drill exports.

**Engineering review only. Hold orders, fabrication, flashing and powered use.** The same input divider serves MAIN and SEND, so selecting the wrong range cannot increase the voltage at the converter. Excessive source peaks, ground faults and unpowered operation can still damage the module. SEND also gives up about 6.6 dB of converter signal-to-noise ratio in the example below.

[Assembly map](assembly.html) · [Schematic](audio/insert.kicad_sch) · [Routed PCB](audio/insert.kicad_pcb) · [Checks](checks.json) · [One-unit estimate](orders.csv)

![C44 resistor banks and maximum calculated peaks](input.svg)

## Where the margin ends

The [Seed3 v2.1.0 data sheet](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf) gives **±1.8 V absolute maximum** at the audio pin in Table 1. Internal AC coupling does not remove this constraint. Linear operating range and powered-off limits need separate confirmation.

At the previous 6.6085 V RMS sine test level, [C43](../c43/README.md) could present 3.136 V peak in SEND and 8.39 V with a failed shunt. With the same ideal source, an unloaded C44 input reaches 1.358 V peak healthy and **1.638 V peak** at the worst single resistor fault. Even adding an illustrative 100 mV between the board and converter grounds leaves 62 mV margin in that calculation. No credit is taken for converter clamps. **These stress levels are simulations only. Do not apply them to the module.**

The [21,504 cases](corners.csv) cover every combination of ±0.2% element errors with no fault or one of ten resistors open or shorted. Both channels use the same circuit. A shorted series resistor and a missing shunt tie for worst case. The [84 ngspice cases](transient.csv) check both sine polarities across four source and load combinations. They model steady 1 kHz waves. They exclude plug transients, protection currents and active source behaviour.

| Source sine | Healthy peak | Worst single fault | Margin after 100 mV offset under fault |
| --- | ---: | ---: | ---: |
| +18 dBu | 1.265 V | 1.526 V | +174 mV |
| +20 dBu | 1.592 V | 1.921 V | −221 mV |
| +22 dBu | 2.005 V | 2.418 V | −718 mV |

Use the [source sweep](sources.csv) to check compatibility. Verify the actual mixer's maximum peak, offset, plugging and startup behaviour independently. Music RMS alone cannot establish this. A 9.702 V source peak consumes the whole modelled single-fault allowance with that offset. Two missing shunts can give 2.057 V peak at the earlier test level. Each shunt has its own via, but the plane and harness return are shared. Losing the common return can expose the pin to the full source. Establish fault behaviour with a passive substitute and the module disconnected before considering a hardware trial.

## Audio tradeoff

[48 load cases](levels.csv) sweep 0–1 kΩ source resistance, 10–47 kΩ assumed ADC resistance and 50–500 pF to ground. The 20 kΩ in the module's example circuit does not establish its actual impedance. At 100 Ω, 20 kΩ and 100 pF, the divider gives 0.13117 V/V, about 15.38 kΩ at the mixer and 1.93 kΩ driving the cable. The largest calculated loss at 20 kHz relative to 1 kHz is 0.060 dB. Extra dry-path loss with a 10 kΩ receiving load is 0.056 dB in the example and up to 0.505 dB across the sweep.

| Input | C44 pin RMS | Pin change from C43 | C43 → C44 illustrative input SNR | C44 headroom to DSP full scale |
| --- | ---: | ---: | ---: | ---: |
| MAIN at +4 dBu | 161.1 mV | −0.53 dB | 84.6 → 84.1 dB | 15.9 dB |
| SEND at −10 dBV | 41.5 mV | −6.57 dB | 78.9 → 72.3 dB | 21.6 dB |

The [noise model](noise.csv) assumes a 1 V RMS full-scale sine and, for this table, 10 µV RMS input noise added in quadrature to resistor noise over 20 Hz–20 kHz at 25 °C. Actual performance is unknown. The model excludes output noise, interference, distortion, the limiter and effects. At the other assumed converter noise levels of 5 and 30 µV, C44 SEND gives 78.3 and 62.8 dB. Software restores level and amplifies captured noise with it. Prefer MAIN when appropriate for the mixer. Measure SEND hiss, clipping, latency, channel separation and dry/wet level with the real source before accepting this trade.

## Assembly review

Pair **C44 insert, C40 S2 power, C21 controller and PROFILE=c44**. Keep the [21-wire harness](../c33/wires.csv), swing release, rear slider and shell. The [mechanical trial](../c42/mechanical/README.md) is a fit reference. Recheck against these boards and real parts. The 100 × 100 mm two-layer insert has [122 SMT placements](insert-positions.csv), 323 paste openings and 18 manual parts. It loses K2 and R540 and adds eight SMT placements net. Use the [SMT list](insert-bom.csv), [shared purchases](shared-lots.csv) and [manual operations](non-smt.csv). Do not bridge vacant areas using a previous layout.

One owner-built unit is estimated at **NZ$877.25 including GST, minimum purchases and delivery allowances**, NZ$11.19 below C43. Both resistor values come from paid lots. Printer access is free and filament is included. Allow separately for tools, labour, professional assembly, hidden-joint inspection and rework. Check actual stock, exchange, freight and checkout totals before ordering.

![C44 relay pin orientation and contact pairs viewed from above](relays.svg)

For inspection of an independently cleared sample, start fully disconnected, with no cables, module, power or stored charge. Check the 0603 lots before placement. R600–604 and R610–614 are 2.67 kΩ. R605–609 and R615–619 are 11.3 kΩ. Trace each return to its own via and verify both K1 dry poles. Check the [TE contact drawing](https://www.farnell.com/datasheets/2239850.pdf) and [Omron drawing](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) for view direction.

| Isolated resistance check | Left endpoints | Right endpoints | Nominal |
| --- | --- | --- | ---: |
| Series | J_IN1.1 to J_AUD1.1 | J_IN2.1 to J_AUD1.2 | 13,350 Ω |
| Shunt | J_AUD1.1 to J_AUD1.5 | J_AUD1.2 to J_AUD1.5 | 2,260 Ω |
| Total | J_IN1.1 to J_AUD1.5 | J_IN2.1 to J_AUD1.5 | 15,610 Ω |

Copy [pads.csv](pads.csv) and enter ohms with a conservative absolute meter error covering all three readings. The 1% assembly screen includes that error and checks the sum. It cannot prove each individual value or via. Use [pickup.csv](pickup.csv) for room and hot K1 and K3 records only, measuring local supply at U27.6 and K3.1. Keep a separate copy of [ranges.csv](../c38/ranges.csv) for both channels at both temperatures with effects off and unity trim. At 1 kHz expect 0 dB input change, +6.02 dB DAC/ADC change and −6.02 dB output gain change in SEND. Require each within 0.25 dB including uncertainty and a return to baseline. Measurements involving power require separate clearance.

```sh
python3 c44/bench.py --pads /path/to/pads.csv
python3 c44/bench.py --records /path/to/pickup.csv /path/to/ranges.csv
```

## Firmware and remaining release checks

[Input.h](firmware/Input.h) inverts both inputs before DSP, snapshots the range once per block and doubles SEND. SEND hard clips at an incoming normalised magnitude of 0.5. The warning starts at 0.45 in SEND and 0.90 in MAIN. The linked output ceiling remains 0.94. The [host test](firmware/test.cpp) exercises 24,768 stereo frames and invalid inputs. The [ARM build](firmware/build-check.json) occupies 411,584 bytes of application SRAM and retains all 308,612 packed data bytes from C43. Check actual callback time, boot, rail permission, range switching and polarity. RWX and newlib linker warnings remain open.

Retain the [C40 power tests](../c40/README.md), [coil criteria](../c39/README.md#verify-one-serial), [system checks](../c37/TEST.md) and [audio measurements](../c36/audio/README.md) where applicable. Earlier board selections, pickup sheets and C33 image builders do not apply to C44. Validate the 115 mA branch budget, 28–33 Ω overload heating, retained charge, hot pickup, dry transfer within 5 ms, U32 and C502 injection, unpowered inputs and switching noise. Verify real connector clearance, controller response and printed fits. No physical tests or purchasing clearance are implied by the reports.

## Reproduce

Use the [C40 toolchain](../c40/README.md#reproduce-the-review), ngspice, Git, Inkscape and sha256sum. From the model directory with the repository root on PYTHONPATH, choose fresh output paths.

```sh
python3 c44_design.py
python3 verify_c44.py --spice --review /tmp/afx-c44 --archive /tmp/AFX-1000C-C44-REVIEW.zip
cmp c44/checks.json /tmp/afx-c44/checks.json
```

From hardware/firmware/full_engine in a full checkout, use the [pinned toolchain](../c33/firmware/README.md#reproduction).

```sh
make PROFILE=c43 LIBDAISY_DIR="$LIBDAISY_DIR"
make PROFILE=c44 LIBDAISY_DIR="$LIBDAISY_DIR"
python3 ../../models/afx-1000c/c44/firmware/check_image.py build-c43/afx_1000c_c43.elf build-c44/afx_1000c_c44.elf
```
