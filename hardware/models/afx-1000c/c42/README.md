# AFX-1000C · C42 stereo insert

**Hold fabrication, ordering, flashing and powered use.** The C42 candidate uses an input amplifier designed to tolerate a live reference after supply loss. The outputs can still receive current from charged coupling capacitors. Verify that path, hot relay operation, overload heating, mechanical fit and audio before release.

[Assembly map](assembly.html) · [One-unit order](orders.csv) · [Shared purchases](shared-lots.csv) · [Manual work](non-smt.csv) · [Check results](checks.json)

**[Rehearse assembly without power](mechanical/README.md).** Start with 14 small prints. The [left](mechanical/left.svg) and [right](mechanical/right.svg) sheets show all 34 screw locations. Check the eight lower screws individually. Their nominal blind-hole margin is only 0.4 mm. The [21-wire reach calculation](mechanical/reach.csv) still needs a physical opening trial.

| Board | Native files | Assembly |
| --- | --- | --- |
| A · C42 | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) | [122 top placements](insert-positions.csv) · [SMT BOM](insert-bom.csv) · [Relay orientation](relays.svg) |
| W · C40 POWER S2 | [PCB](../c40/power/power.kicad_pcb) · [Schematic](../c40/power/power.kicad_sch) | [100 placements](../c40/power-positions.csv) · [SMT BOM](../c40/power-bom.csv) · [Service](../c40/service.csv) |
| P · C21 | [PCB](../c21/controller/panel.kicad_pcb) · [Schematic](../c21/controller/panel.kicad_sch) | [163 placements](../c21/controller/positions.csv) · [SMT BOM](../c21/controller/assembly-bom.csv) · Factory-163 stencil |

The model keeps the C20 enclosure, swing release, C33 control firmware and 21 wires. Use the existing [loose harness check](../c37/harness.html) and [wiring diagram](../c37/wiring.html) for the connectors. Retain the power board's separate USB shell soldering and hidden joint inspection.

## Three placements to check first

Use the board marked **C42** and its matching order. C42 has the same 335 paste openings and all the original pad locations of [C39](../c39/README.md). Both copper layers, both masks, both paste files, outline and drills match after removing timestamp lines. Only three placement part numbers differ from C39. The C41 stencil has two extra openings.

| Ref | C42 part | Check before fitting |
| --- | --- | --- |
| U28 | Analog Devices ADA4099-2BRZ | B grade, narrow 8-lead SOIC, R-8. Verify the pin 1 mark and both feedback paths. Substituting TLV9062 here would restore the direct capacitor discharge path. |
| R412, R432 | 470 Ω, 0603WAF4700T5E | Two ADC series parts on the top edge, at x = 31 and 43 mm. Confirm the lot with a meter. |
| R417, R437 | 100 Ω, 0603WAF1000T5E | The line outputs stay at 100 Ω. This lot also feeds W.R16. |

**NZ$901.99 per DIY unit**, including GST, order minimums, filament and NZ$209.38 in delivery allowances. The [Mouser NZ listing](https://nz.mouser.com/c/?q=ADA4099-2BRZ) showed 43 units, NZ$9.29 for one 584-ADA4099-2BRZ. Applying 15% GST gives NZ$10.68. Remove the previous NZ$1.23 amplifier lot and reuse the [470 Ω strip](https://www.lcsc.com/product-detail/C23179.html). This adds NZ$9.45 to C41. Assumes the existing Mouser parcel, free printer access, owner labour and tools. Confirm stock, checkout, freight and any paid assembly, inspection or measurement services separately.

## Why use this amplifier?

[C41](../c41/README.md) isolated the stored reference using R542. In its simplified input-clamp model, the 40 voltage flags all came from assuming a 0.5 V diode knee plus a positive slope resistance. That count depends on the assumption. The hardware concern remains because a 100 µF capacitor can hold the reference near 2.8 V when the supply is already at zero.

The [ADA4099-2 data sheet, revision A](https://www.analog.com/media/en/technical-documentation/data-sheets/ada4099-1_ada4099-2.pdf) explicitly covers this condition. Table 1 lists up to 25 µA input bias over temperature at zero supply with positive common-mode input. Page 23 discusses removing +VS. Table 3 lists ±80 V differential and −5 to +80 V continuous at the input pins as stress limits. These ratings apply to the amplifier inputs only. Negative inputs still require a current check. Stay within the limits of the complete assembly.

**Check the pin drawing.** Figure 5 and the Table 7 signal names show pin 5 as +IN2 and pin 6 as −IN2. The prose descriptions in those two rows are reversed. The schematic follows Figure 5. Check pin 5 to VREF, pin 6 to PAD_R and feedback from pin 7 through R431 before power. Check the corresponding pins 3, 2 and 1 on the left. Confirm the exact package and manufacturer clarification before production.

With this part, C42 uses the direct reference connection on the C39 board. A trial retaining 470 Ω in the shared reference produced a minimum modeled phase margin of **33.71°**. The two noninverting inputs share that impedance. Differential input capacitance couples both summing nodes into it. Returning to a direct reference connection increased the modeled minimum to **49.32°**. There is no A.R542 on C42.

## Signal and supply checks

The [288 rows](signal.csv) compare 144 matching conditions per design. The [linear model](../c42_signal.py) includes MAIN and SEND, 0–1 kΩ sources, 10/20/47 kΩ ADC loads, 0/30/60 pF additional input capacitance and 0/500 pF at the ADC. It treats the pair as common and differential signals. Separate seven-node equations check the two outputs at six frequencies from 20 Hz to 9 MHz in each configuration.

| Calculated quantity | C41 | C42 |
| --- | ---: | ---: |
| Largest 20 Hz–20 kHz deviation from 1 kHz | 0.0381 dB | 0.0356 dB |
| Buffer voltage required for 1.8 V peak at ADC | 1.806–1.827 V | 1.827–1.900 V |
| Largest signal current estimate per channel | 0.817 mA | 0.841 mA |
| Highest sinusoidal slew requirement | 0.229 V/µs | 0.238 V/µs |
| Modeled ADC-node noise contribution | 1.97–2.48 µV RMS | 1.56–2.14 µV RMS |

At 20 kΩ the extra series resistance costs **0.19 dB** at 1 kHz, with a full sweep range of 0.10–0.34 dB. This level change can exceed the ±0.25 dB level-match target. Measure actual input impedance, full scale, clipping and available trim on the fitted Seed. The 20 kΩ assumption is a test case. The Daisy example line circuit includes its own resistors. Leave the firmware multipliers unchanged until both channels and both gains pass the [calibration procedure](../c36/audio/README.md). Digital trim cannot restore analogue headroom.

The model uses two open-loop poles normalized to assumed unity frequencies. For stability it varies C42 from 5 to 8 MHz and C41 from 7 to 10 MHz, with respective phase margins of 47° and 55° at unity. Reference wiring is represented by 0.15 Ω with 5 or 40 nH. Noise uses flat 7 and 10 nV/√Hz examples from different data-sheet test frequencies, input current noise and resistor noise at 25 °C. The model excludes output impedance, active loading effects on phase, distortion, PCB coupling, codec noise and supply noise. Its bias feedthrough column isolates the modeled common reference path. Measure real crosstalk and test step response, ringing and oscillation with the final cables and C400 bypass.

The [supply calculation](../c42_loss.py) allows 4.4 mA quiescent for U28 using the B-grade full-temperature 5 V limit, plus the previous allowances for drive, bias, leakage and U39. Total non-coil allocation is 24.6 mA against 25.5 mA. Retain the 115 mA combined limit. Recheck over the actual supply range. With ±0.2% divider errors, 10 µA capacitor leakage, ±2 µA supervisor allowance and 15 nA per positive input the simplified reference spans 2.424–2.763 V. The minimum positive supply span above bias is 2.249 V before signal. Verify at least 1.90 V peak swing on both sides of the measured bias under load. The data sheet's 10 mA swing figures do not establish performance into this network.

## The remaining output risk

The manufacturer's warning on page 23 covers external drive on an unpowered **output**. C412 and C432 can each hold charge. R412 and R432 limit current on the ADC side. They cannot guarantee that the amplifier stays within its rails.

| Assumed return at ADC | Peak with 98 Ω | Peak with 460.6 Ω |
| --- | ---: | ---: |
| 1 Ω fault | 25.481 mA | 5.596 mA |
| 10 kΩ | 0.283 mA | 0.272 mA |
| 20 kΩ | 0.155 mA | 0.152 mA |

The [480 ngspice cases](loss.csv) use the low ends of ±2% total series resistance, one passive branch, the 100 kΩ bleed, 8 or 12 µF starting at 2.5 or 2.8 V, and an imposed drop from 5.25 V to zero in 0.05–500 ms. They assume an inactive driver and a 0.2 or 0.5 V steering diode with 2 or 30 Ω slope. An independent RC calculation checks peak current, charge to rail zero and peak excess voltage in every case. Maximum C42 excess in the 1 Ω test is **0.640 V**. The largest integrated charge to rail zero is 30.50 µC per branch. Neither is a device allowance. The test omits real codec clamps, active drive, feedback injection, rail impedance and stereo interactions. There is no established safe output injection current here.

![Component-side shutdown capture points](probes.svg)

On a separately cleared fixture, start at silence with the rail settled. Record the four single-ended voltages against U28.4, plus the two differential resistor voltages shown. Capture either rail falling first, with both gain settings and the Seed powered and unpowered. Repeat separately with real audio. Review negative input drive, injection at U32, output current and the actual dry contacts independently. Disconnect and verify discharge before moving probes.

Use the header `time_us,vdd_V,ref_V,buf_l_V,buf_r_V,r412_V,r432_V`. Capture at least 15 ms with gaps ≤1 µs, ending with 1 ms at or below 100 mV on the rail. Use the largest absolute error in volts across all channels, including skew. The example assumes 5 mV. The [offline checker](capture.py) reports conservative signed rail excursions and current magnitudes through each resistor. Exit 1 flags a possible excursion, 2 rejects malformed or unsuitable data. Zero still requires waveform and hardware review.

```sh
python3 c42/capture.py --test
python3 c42/capture.py --capture /path/to/silent-shutdown.csv --error-V 0.005
```

Keep the [C40 power limits](../c40/README.md#limits-for-a-separately-cleared-fixture), [relay tests](../c39/README.md#verify-one-serial) using [C42 bench.py](bench.py), and [system checks](../c37/TEST.md). The earlier 700 overload cases used a simplified load. Check heating from sustained 28–33 Ω faults, reverse current, restart, both dry poles within 5 ms of threshold, transient clicks, assembly fit and stereo measurements before release.

## Rebuild the review

Use the [C40 toolchain](../c40/README.md#reproduce-the-review), NumPy 2, Git, Inkscape and GNU sha256sum. Run from the model directory with fresh output paths. The [verifier](../verify_c42.py) checks all three boards, the C39 artwork comparison, positions, shared lots, order and extracted diagnostics. Omit `--spice` to check the stored passive results against the independent equations. The archive contains engineering review material only. Firmware binaries and enclosure parts are excluded.

```sh
python3 c42_design.py
python3 verify_c42.py --review /tmp/afx-c42 --spice --archive /tmp/AFX-1000C-C42-REVIEW.zip
cmp c42/checks.json /tmp/afx-c42/checks.json
```
