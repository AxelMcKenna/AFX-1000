# AFX-1000C · C41 insert and C40 S2 power

**Engineering review only. Hold ordering, fabrication, flashing and powered use.** C41 adds one resistor to limit discharge from a 100 µF capacitor through the audio input amplifier. Voltage across the amplifier inputs during shutdown still needs verification. This pairs the new insert with the unchanged C40 POWER S2, C21 controller, C33 firmware, C20 enclosure and 21 wires. Keep the H1 bypass and the swing release.

[Assembly map](assembly.html) · [One-unit order](orders.csv) · [Manual operations](non-smt.csv) · [Checks](checks.json) · [Shutdown cases](collapse.csv)

| Board | Design | Assembly |
| --- | --- | --- |
| A · C41 | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) | [123 top placements](insert-positions.csv) · [BOM](insert-bom.csv) · [Relay orientation](relays.svg) |
| W · C40 S2 | [PCB](../c40/power/power.kicad_pcb) · [Schematic](../c40/power/power.kicad_sch) | [100 placements](../c40/power-positions.csv) · [BOM](../c40/power-bom.csv) · [Service notes](../c40/service.csv) |
| P · C21 | [PCB](../c21/controller/panel.kicad_pcb) · [Schematic](../c21/controller/panel.kicad_sch) | [163 placements](../c21/controller/positions.csv) · [BOM](../c21/controller/assembly-bom.csv) · Factory-163 stencil only |

Use the C41 insert stencil with **337 paste openings**. Its new resistor sits just below U28 on the front face. The remaining 122 insert placements match C39. Inspect the USB shell hand joints and hidden power joints separately. Use the existing [harness check](../c37/harness.html) and [wiring map](../c37/wiring.html) for the unchanged interfaces.

**NZ$892.54 for one DIY unit** includes 15% GST, supplier minimums, filament, free printer access and NZ$209.38 in delivery allowances. The [UNI-ROYAL 0603WAF4700T5E listing](https://www.lcsc.com/product-detail/C23179.html) showed 100 pieces minimum at US$0.0020 each. At NZ$1.856944 per US dollar, adding this strip to the same parcel costs NZ$0.43 including GST. Allow for exchange rates and confirm actual stock and freight. Owner labour and tools are assumed. Professional assembly, inspection and bench services remain unpriced.

## What happens at shutdown

The 5 V supply and the audio reference have separate reservoirs. If the rail falls first, A.C502 can drive the two positive inputs of A.U28 while the chip loses power. C39 connects them directly. C41 puts **A.R542, 470 Ω** between VREF_2V5 and a new short BIAS_IN trace to U28.3 and U28.5. The reference supervisor remains on the capacitor side. Only these two reference nets changed routing. The feedback networks, gain switches, relay drive and power feeds retain their existing tracks.

![C41 reference and input measurement points](probes.svg)

The [TI TLV9062 data sheet](https://www.ti.com/lit/ds/symlink/tlv9062.pdf), sections 6.1 and 8.3.1, describes the input clamps and series resistance. Its 10 mA input limit is an absolute maximum. With the reference at or below 2.80 V and BIAS_IN at or above −0.20 V, a 460.6 Ω minimum resistor limits that source to **6.514 mA** and **19.54 mW**. Verify ±2% total resistance including drift. The ideal divider reaches 2.753 V at 5.25 V with ±0.2% resistor errors. Check dynamic voltages and all other sources separately. No sharing between the two input clamps is assumed.

### Current and voltage give different answers

The [model](../c41_reference.py) forces a 5.25 V rail linearly to zero in 0.05, 1, 10, 100 or 500 ms. It includes R500, R60 and R501, 80 or 120.11 µF of reference capacitance initially at 2.5 or 2.8 V and a single equivalent input clamp with a 0.2 or 0.5 V knee and 2 or 30 Ω slope resistance. Each revision gets 80 matching cases. The ten C41 cases with 2.8 V, 0.2 V and 2 Ω repeat at four times the time resolution with a live simulation run.

| Screen | C39 | C41 |
| --- | ---: | ---: |
| Combined path above 10 mA | 48/80 | 0/80 |
| Input more than 0.5 V above the rail when it reaches zero | 60/80 | 40/80 |
| Highest input voltage at that instant | 2.793 V | 0.641 V |

The highest C41 path current is **5.619 mA**. All 40 voltage flags use the assumed 0.5 V knee, where any positive current through the model slope adds voltage. The model deliberately tests that uncertainty. The ideal supply sink and arbitrary clamp slope can produce extreme C39 peaks. These are sensitivity results. They do not establish real clamp currents, failure rates, or pin safety. The model omits the inverting inputs, other powered devices, contact motion, parasitics and amplifier dynamics. Even with limited current, verify the differential limit of supply span plus 0.2 V on both channels and investigate excursions beyond either rail by 0.5 V.

### Dry return

The [C40 connector study](../c40/README.md#shutdown-leaves-stored-energy) exercised a lightly loaded insert. A separate two-capacitor calculation starts with 124.83 µF at 5.25 V and 120.11 µF at 2.8 V. It includes both divider networks and R500, with all other loads removed except for the indicated equivalent K1 resistance.

| Assumed K1 path | Time to 4.55 V | Time to 4.351 V |
| --- | ---: | ---: |
| Open | 103.73 ms | 137.15 ms |
| 136.47 Ω | 2.38 ms | 3.13 ms |
| 229 Ω | 3.94 ms | 5.17 ms |

These are times from feed isolation to illustrative U26 threshold levels, assuming fixed resistance and no injection. A charged rail can persist after J3 falls. A disconnected coil cannot hold wet audio. With the coil engaged, U26 can take several milliseconds to detect the loss. Other supervisors may act first. The [5 ms stable dry requirement](../c37/TEST.md#wet-to-dry-fault-recording) begins at the measured fault threshold crossing. Record the full interruption from feed loss too. Capture both K1 poles, Q1 gate, PG_OK, both supplies and K2/K3 movement under either rail order. Check for gain changes before bypass. D28 alone cannot prove contact transfer.

### Audio impact

At 25 °C, 479.4 Ω contributes 2.81 nV/√Hz of thermal noise. Using ideal low-frequency noise gains of 1.140 and 1.280 over 20 Hz–20 kHz gives **0.453 µV RMS MAIN** and **0.509 µV RMS SEND** added at the buffer. Combining that resistor with a flat 10 nV/√Hz amplifier alone gives a 0.33 dB increase. This comparison uses TI's typical 10 kHz density. It does not predict whole-unit SNR. The resistor is common to both channels. Check correlated noise, stereo leakage, frequency response, stability and shutdown clicks in the [audio measurements](../c36/audio/README.md). No gain or DSP compensation has been applied.

## What still needs evidence

- On a separately cleared fixture capture the five voltages in the diagram simultaneously relative to U28.4, including true differential uncertainty and channel skew. Check R542 resistance separately. Repeat in both ranges with audio present and absent, either supply falling first, rapid restarts and powered external cables. Check for injection via U32, the audio inputs, outputs and codec. Verify discharge before moving probes.
- Save a CSV with header `time_us,vdd_V,ref_V,bias_V,pad_l_V,pad_r_V`. Use U28.8, R542.1, R542.2, U28.2 and U28.6 in that order. Start settled. Capture at least 15 ms with gaps ≤1 µs, ending with at least 1 ms below 0.10 V on VDD. Use the actual positive absolute per-channel uncertainty in volts. The [offline checker](capture.py) screens the measured samples. Review raw high-bandwidth peaks, supply undershoot, pins 3 and 5 individually and long residual tails separately.
- Retain [C40 current limits and test sheets](../c40/README.md#limits-for-a-separately-cleared-fixture), [both relay gain checks](../c39/README.md#verify-one-serial) using [C41 bench.py](bench.py), and the remaining [system tests](../c37/TEST.md). C40's previous 700 simulation cases used the earlier simplified load. Repeat physical overload, regulator dynamics, charging, backfeed and thermal checks with this assembly. Some 28–33 Ω faults can stay powered. Obtain relay drive, mechanical fit and manufacturing evidence before release.

```sh
python3 c41/capture.py --test
python3 c41/capture.py --capture /path/to/shutdown.csv --error-V 0.005
```

The 5 mV uncertainty above is an example only. To rebuild from the model directory, use the [C40 dependencies](../c40/README.md#reproduce-the-review), Inkscape and a fresh output directory. Omit `--spice` to check the stored table. The [verifier](../verify_c41.py) regenerates all three board reviews and checks the extracted ZIP. The ZIP contains review files and offline diagnostics. Full regeneration requires the repository.

```sh
python3 c41_design.py
python3 verify_c41.py --review /tmp/afx-c41 --spice --archive /tmp/AFX-1000C-C41-REVIEW.zip
cmp c41/checks.json /tmp/afx-c41/checks.json
```
