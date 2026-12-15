# C48B · Adapter and startup qualification

**A 5.1 V, 3 A label cannot establish compatibility.** Keep orders, fabrication, flashing and powered use on hold. The first check can be done by a qualified lab with a sealed adapter and a USB-C load fixture before committing to PCBs. The remaining checks require an independently cleared prototype. No hardware readings have been recorded.

[Fixture card](supply.svg) · [Trace checker](adapter.py) · [Supply cases](source.csv) · [Startup cases](startup.csv) · [Display current](POWER.md) · [Bypass test](LOSS.md)

![USB adapter load steps and recovery estimates](supply.svg)

## What the adapter must deliver

The [official Raspberry Pi supply specification](https://www.farnell.com/datasheets/2875936.pdf), pp. 3–4, lists 5.1 V at 3 A, load regulation ±5%, line regulation ±2%, ripple and noise 120 mV peak-to-peak, and a captive 1.5 m 18 AWG lead. Check the Type I plug, local approval and 0–40 °C adapter ambient limit. For the combined NZ order verify [SC0523](https://nz.element14.com/raspberry-pi/sc0523/rpi-power-supply-usb-c-5-1v-3a/dp/3106943) and record the actual label. Keep the adapter sealed. W.U1 has no input overvoltage cutoff in this configuration.

The [existing input requirement](../c37/TEST.md) is **4.845–5.355 V across the receptacle pads**, including cable loss, ripple, load transitions and measurement uncertainty once the source is in regulation. Applying ±5% about nominal already uses that entire span. The data sheet gives no combined limit at the board. Do not double-count captive-lead loss or assume the listed terms always add. The adapter's AC turn-on delay and rise time are separate from the board's RUN, READY and BOOST_EN intervals.

## Before PCB orders

1. Have the lab record the adapter model and serial or asset ID, fixture, instrument setup, orientation, temperature, line conditions, uncertainty budget and raw traces. Use an independently rated USB-C sink. Check 3 A advertisement before loading and sense the voltage right across its receptacle pads. No AFX board or secondary supply is connected for this test.
2. With output settled, use the step sequence on the card. Start at zero, step to 1.60, 1.95, 2.10, 2.92 and back to 0 A at 0, 3, 6, 9 and 12 ms respectively. The short top step covers at least 2.88 A including uncertainty while staying below 3 A. Check load edges and overshoot separately. Stop for foldback, overheating, unexpected resets or out-of-range current.
3. Export a continuous, unaveraged CSV headed `time_us,voltage_mV,current_mA`. Reference time to the first step and include −3 to +15 ms. Use at least 1 MS/s for this screen. Capture faster edges and ripple separately with adequate bandwidth. Use conservative absolute errors including probe, time alignment, fixture and sampling effects.
4. From this directory run `python3 adapter.py --trace sweep.csv --error 10 5 1`. Replace the illustrative 10 mV, 5 mA and 1 µs with actual error bounds. The checker verifies every voltage and current sample, the timestamps and six 2 ms plateaus widened by the time uncertainty. Plateau tolerance is ±20 mA including uncertainty, except ±40 mA at 2.92 A. The near-zero window permits measurement error only. Investigate any real reverse current.
5. Repeat at the intended line and thermal extremes and both plug orientations. Retain slow captures for temperature, prolonged steady load, source start, reconnection and repeated load changes. A passing CSV covers only that sampled sweep. Reject or re-evaluate an adapter that misses the limits. Repeat the pad measurement on W.J1 when an independently reviewed board exists.

## What the model found

The [calculation](../c48_source.py) evaluates 1,120 cases across the two harnesses, seven input levels, five combinations of loads, both regulator set points, two copper grids, 10 or 20 mΩ contacts and 0 or 20 mΩ extra path loss. It uses the same extracted boards as the [controller review](README.md). Each CSV row reports separate extrema over 16 cases. The 95 mA insert allocation includes both coils in steady operation and recovery. Remaining current is placed at A.C500. The LED feed uses 350 mA lit or an assumed 30 mA dark. The Seed allowance is 851.36 mA. Boost start uses 25.5 mA of insert electronics with both relays off.

At 4.845 V with equal leads, regular recovery leaves **54.4 mV** above the 4.45 V boost input floor. A hypothetical 60 mV downward excursion to 4.785 V puts the boost input **5.9 mV below** its floor in the static model. The 4.683 V and 5.517 V rows additionally stack a 2% line term. These are sensitivity cases. They cannot predict how a short ripple pulse propagates. Low-load overvoltage must also be checked independently. The operating margin column covers the upstream logic, two converter inputs and controller. Use the separate insert rail and relay checks for the downstream circuit.

**Full display plus two simultaneous current limits is outside the budget.** With 545 mA at W.U2, 456 mA at W.U15 and the display lit, calculated W.J1 current reaches 2.413 A. That exceeds the provisional 2.252 A lower breaker estimate. W.A1 input also falls to 4.435 V. The current comparison conservatively includes small pre-breaker loads. With a dark display the same calculation gives 2.087 A and 4.478 V. Neither value accounts for a fresh charge of the controller and W.U4 reservoirs.

The [display load sweep](overlap.csv) holds W.J1 at 4.845 V, uses equal harness lengths and runs 16 network corners per row. At the upper U15 limit, a 190 mA display load leaves just 2.5 mA below the breaker estimate. At 200 mA the estimate is exceeded by 7.7 mA. Even the lower 362 mA U15 limit exceeds the breaker estimate with the full 350 mA display allowance. The [sampled active frame](../c46/SCAN.md) averages 181.2 mA in the LEDs alone. Driver overhead, row peaks and capacitor current still matter. Do not depend on dimming to prevent a trip.

On a clean cold start W.U7 delays READY by a required 180–420 ms after the sense crossing. U3 gates BOOST_EN. U15 enables from REG5 independently. The [display initializer](../c09/firmware/Matrix.h) writes a black frame and the firmware uses a [12.5 s hold](../c15/firmware/Timing.h). A partial interruption can leave the controller running, so cold-start blanking cannot guarantee separation. The simultaneous-limit rows test an adverse overlap. Establish its duration and likelihood on hardware.

## Independent check during slew

The [24 ramp examples](startup.csv) estimate input demand near the upper end of two simultaneous linear ramps, before boost enable. They use 564 µF for P.C26, 120% of the nominal 24 µF panel ceramics and 26.1 µF on W, and either 50 or 108 µF on REG5. STAR5 charges through 5.355 V and REG5 through 5.17 V. Each bank contributes C × ΔV / Δt. Add the 456 mA switch ceiling to REG5 charging, reflect that power to a 4.45 V converter input at 80% efficiency, then add the STAR5 charging, Seed, dark display and 20 mA for bias and supervision. U15 already covers downstream insert charge.

At 21 ms on STAR5 with 108 µF on REG5, changing the assumed REG5 time from 2 ms to 1 ms raises calculated demand from 2.128 to 2.534 A. The [TPS259474L data sheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) describes active current limiting during startup and circuit breaking after startup with ITIMER open. [TPS63000 §7.4.1](https://www.ti.com/lit/ds/symlink/tps63000.pdf) describes a voltage-dependent startup limit. The calculation combines adverse slopes and voltages independently. It omits switching transients, internal module storage, current-limit dynamics and upstream plug-in inrush. It cannot establish actual ramp timing or a trip.

## Required prototype evidence

- Measure W.J1, STAR5, REG5, INSERT5, READY, BOOST_EN, U2 and U15 current, display feed and W.A1 input together. Confirm the display is dark at boot. Verify insert charging has cleared before a normal boost start. Record U1 current separately to distinguish input load from breaker load.
- Confirm the [power sequencing and fault checks](../c37/TEST.md) with C48B hardware and the [updated insert limits](../c45/README.md#current-and-startup). Retain the 95 mA running limit and the sliding 90 ms charge check. Check U1 current limiting during slew, ramp completion, regulator stability, hot resistance, fault retention, 5 V rail ceilings and actual trip spread. Keep W.F1, Q1 and U1 together within 100 mΩ warm.
- Repeat rapid interruption and recovery with a bright display. A latched shutdown requires investigation. Reject unintended restart, repeated pulses, unstable rails or failure to settle dry within the [bypass limits](LOSS.md). If a normal transition reproduces the overlap, hold release and revise sequencing. Do not increase the breaker setting to hide the problem. Audio noise, headroom, thermal and other release tests still apply.
