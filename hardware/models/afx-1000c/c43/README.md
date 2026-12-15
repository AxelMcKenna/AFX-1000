# AFX-1000C · C43 passive input study

**Mechanical warning.** The insert paired with this revision lacks the four chassis mounting holes. Keep these files for comparison only. The [C46-M1 review](../c46/README.md) restores the holes and checks the drill exports.

**Do not order, fabricate, flash or power this revision.** A high-level source in the wrong range can exceed the [Seed3 v2.1.0](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf) audio pin limit of ±1.8 V in Table 1. The amplifier shutdown path from [C42](../c42/README.md) is gone. A range error or an open resistor is now the larger concern. Keep both designs for comparison.

[Combined map](assembly.html) · [Schematic](audio/insert.kicad_sch) · [PCB](audio/insert.kicad_pcb) · [Checks](checks.json) · [Relay drawing](relays.svg) · [One-unit estimate](orders.csv)

![C43 passive input taps, gain relay and overload comparison](input.svg)

## What changed

Both ranges attenuate the incoming signal. A fixed ladder now feeds K2, giving each channel a low and a high tap. K2 selects the low tap at rest. The 1.50 kΩ resistor in its path makes the two output resistances similar. At zero source impedance they are about 3.99 kΩ in MAIN and 3.93 kΩ in SEND before the bleed. This keeps the step close to 6 dB even with uncertain codec loading. K3 still changes the output gain. Check the [TE IM drawing](https://www.farnell.com/datasheets/2239850.pdf), pages 2–3, against both physical relays and confirm rest contacts before assembly.

Removing U28, C400, four diodes and six capacitors eliminates the two 10 µF output reservoirs and the U28 reference input path. The divider and C502 remain for U32. Partial power at U32 and the line driver still need investigation. Source DC, transients and a live mixer driving an unpowered Seed now reach the resistive pad directly. The Seed's internal AC coupling leaves its external pin rating in force. The 20 kΩ in its Figure 3.2 describes the example front end. Measure the module itself.

The 100 × 100 mm two-layer board has 132 parts, including [114 SMT placements](insert-positions.csv), [313 paste openings](checks.json) and 18 manual parts. The C40 S2 power board, C21 control board, [21 wires](../c33/wires.csv), jack positions, lever and external case stay unchanged. Use the [mechanical trial](../c42/mechanical/README.md) for the shell and harness only. Always use the C43 map and matching firmware for identification.

One owner-built unit is estimated at **NZ$888.44 including GST and delivery allowances**, down NZ$13.55. The removed order lines are the dual amplifier, four clamp diodes, four radial input capacitors and the 470 Ω resistor lot. Other deleted parts share paid lots. New resistor values come from existing purchases. Check the [SMT parts](insert-bom.csv), [shared quantities](shared-lots.csv) and [manual operations](non-smt.csv). The estimate retains the paid spool and free printer access. It excludes labour, professional inspection and rework. Stock, exchange rates and actual delivered prices need confirmation.

## Audio and overload

The [frequency study](signal.csv) compares the passive pad with C42 at four source impedances from 0 to 1 kΩ, three assumed loads from 10 to 47 kΩ, and 0 to 500 pF shunt capacitance. An independent nodal solution checks the reduced circuit at 20 Hz, 1 kHz and 20 kHz. The load is resistive apart from the stated capacitance. Confirm the actual complex impedance, clipping, distortion, noise, ground offsets and channel separation on a cleared fixture.

| Model result | Implication |
| --- | --- |
| 0.1394 MAIN and 0.2795 SEND at 1 kHz, 100 Ω source, 20 kΩ load and 100 pF | About +0.24 and +0.26 dB relative to C42. Across loads the change spans −0.99 to +1.00 dB. Calibrate per unit. |
| 14.92–17.07 kΩ input impedance at 1 kHz | Heavier mixer load than the earlier 22.1 kΩ input. Check DRY with the receiving load in parallel. |
| Maximum 20 Hz–20 kHz deviation of 0.0351 dB at 200 pF and 0.2148 dB at 500 pF | Use a short low-capacitance harness. Verify both channels with the actual cable. |
| Estimated input network noise 0.81–1.04 µV RMS versus C42's 1.56–2.14 µV RMS for these cases | Excludes codec, power, interference and contact noise. Whole-unit noise remains unknown. |
| At 20 kHz, 0.25 pF between channels gives −81 to −79 dB coupling and 5 pF gives −55 to −53 dB | Illustrative only. Check measured crosstalk with the final shields, displays and cables. |

The [resistor sweep](../c43_signal.py) covers 2,048 cases with ±0.2% ladder elements, ±2% bleeds, 0 or 1 Ω contacts, four source values and four loads including open circuit. The step is 5.985–6.079 dB. Using the older **sine** test levels of 6.6085 V RMS MAIN and 3.3042 V RMS SEND, predicted peaks stay below 1.57 V in the matching setting. The MAIN level in SEND reaches **3.136 V peak**. These levels describe calculations only. Do not apply them to the Seed. Absolute maximum is a stress limit.

The independent [96 ngspice runs](overload.csv) use a 100 Ω source, 100 pF to ground, four 1 kHz phases, a 250 µs open interval, 0.1 Ω closed contacts and 10 kΩ to effectively open loads. The highest wrong-range case reaches 3.107 V peak and the 20 kΩ case reaches 2.612 V. An open R412 or R432 produces up to **8.39 V peak**. These are available voltages without codec clamps. Contact bounce, surge current, real switch charge and power-off paths need separate analysis. Digital limiting starts after the pin.

## A more fault-tolerant option

**Neither fixed option is fitted on this PCB.** A fixed 22.1 kΩ / 4.99 kΩ pad with the 100 kΩ bleed reduces the highest nominal 100 Ω source case to 1.648 V peak. A lost return still defeats that pad.

The second study removes K2 and the bleed, using four 4.99 kΩ resistors in series and four 12.6 kΩ resistors in parallel to independent local returns per channel. With a zero-ohm source and open load, [4,352 combinations](fixed-faults.csv) of ±0.2% corners and one resistor open or short at a time reach **1.630 V peak** at the MAIN sine test level. This calculation assumes a shared reference potential. A lost common return defeats all four shunts. Cable faults, ground shifts and sources above the stated peak remain open risks.

At 100 Ω source, 20 kΩ load and 100 pF the second pad feeds the ADC **1.34 dB less in MAIN and 7.38 dB less in SEND** than C43. Digital gain could restore level and would also raise converter noise. Measure the actual SEND noise floor before accepting that trade. A fixed pad would require a new board and matching range logic.

## Firmware and release

C43 requires the separate `PROFILE=c43` build. [Polarity.h](firmware/Polarity.h) flips both channels before DSP to replace the inversion previously supplied by U28. This keeps sample playback polarity separate from the input correction. The C33 permission guard and C15 timing remain enabled. Unity trim stays provisional. Do not mix this firmware with earlier inserts. Verify latency, sign, gain, limiter onset, both physical relay poles and cancellation in the actual signal path using [the audio procedure](../c36/audio/README.md).

The [host test](firmware/test.cpp) covers 8,256 stereo frames across block sizes 1–128. The [ARM build](firmware/build-check.json) uses 411,456 bytes of application SRAM. The C33 baseline reproduced its checksum and the packed 308,612-byte data region remained unchanged. The application still requires callback timing and physical boot tests. The linker warnings for RWX memory and newlib stubs remain open. No binary is included.

Use the [C43 pickup sheet](pickup.csv) and measure the local supply at K3 pin 1. Earlier sheets referred to the removed U28.

Keep the [C40 power checks](../c40/README.md), [C39 coil checks](../c39/README.md#verify-one-serial) with [C43 bench.py](bench.py), and [system tests](../c37/TEST.md). Recheck the 115 mA supply budget, startup, hot restart, retained charge, 28–33 Ω overload heating and bypass release at the changed load. Use a separate passive dummy load for any independently cleared overload experiment. Keep the Seed disconnected.

## Reproduce

Use the [C40 toolchain](../c40/README.md#reproduce-the-review), NumPy 2, ngspice, Git, Inkscape and sha256sum. From the model directory with the repository root on PYTHONPATH, use fresh output names.

```sh
python3 c43_design.py
python3 verify_c43.py --spice --review /tmp/afx-c43 --archive /tmp/AFX-1000C-C43-REVIEW.zip
cmp c43/checks.json /tmp/afx-c43/checks.json
```

For the separate ARM check, use the [pinned C33 toolchain](../c33/firmware/README.md#reproduction) from a full checkout. From hardware/firmware/full_engine run the following commands.

```sh
make PROFILE=c33 LIBDAISY_DIR="$LIBDAISY_DIR"
make PROFILE=c43 LIBDAISY_DIR="$LIBDAISY_DIR"
python3 ../../models/afx-1000c/c43/firmware/check_image.py build-c33/afx_1000c_c33.elf build-c43/afx_1000c_c43.elf
```
