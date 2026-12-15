# C26 · Release record

**Hold PCB orders and powered use.** No hardware results, supplier approval or independent sign-off are recorded. Preserve the date, serials, part lots, firmware hash, equipment and calibration, temperatures, load, raw data and photos. Apply measurement uncertainty against the limit. Record each finding, corrective action and retest.

## Before a prototype order

- [ ] Check the [matched set](README.md). Apply the [C19 inspection and qualification plan](../c19/TEST.md) and [C20 mechanical trials](../c20/TEST.md) including their component checks. Use the C21 panel with 163 factory placements, C15 timing, C26 power, [wires](wires.csv) and [orders](orders.csv). This record supersedes earlier budgets, W circuitry, startup estimates, supply limits and stencil choices. Retain the stereo acceptance limits. Review all board plots independently with the vendor including through slots, drills, paste and panelisation. Record review of all 82 W placements and both hidden packages per the [service scope](service.md).
- [ ] Complete a copy of [quote.csv](quote.csv) with evidence for one complete build including GST, all minimum lots, assembly, inspection, materials and delivery to New Zealand. Verify the actual records and decide on the delivered price. NZ$650 is a target. A validated quote grants no authority to order.
- [ ] On a rated USB-C sink fixture with the intended sealed 5.1 V 3 A adapter and its captive lead, sense at the receptacle pads. Check no load through the recovery peak and up to the 2.88 A upper breaker estimate, steps, ripple, connector temperature, line range and warm operation. Keep mains equipment sealed. Qualify **4.845–5.355 V** including uncertainty and transients. Recalculate for any excursion. A 4.750 V input fails the modelled latch floor. Verify current advertisement and any higher measured startup demand before use.
- [ ] Check A.F1 1206L075/16WR on a coupon after intended reflow and hot soak at 300 mA. Use four-wire measurements. Target ≤200 mΩ, repeat calculations for a higher value. Confirm derating and trip behaviour. Verify timing and supervisor resistors over temperature. Verify U4 capacitor effective values at bias, inductor saturation margin and resistor tolerances over temperature.
- [ ] Independently review regulator stability, switching loops, thermal paths and single faults. In particular, an open R17 can drive excessive output. A current-limited converter may sustain a fault below the A.F1 trip current. Establish safe disconnection or revise protection before release. Review W.U1 trip limits and W.U2 fault response at actual component corners. Do not assume a fuse clears either fault.

### Insert supply review before committing to C26

- [ ] Trace every single fault with an independent reviewer. Include an open or short at R17/R18, a loose insert plug, sense divider opens, a shorted bank capacitor, loss of reference, a failed output switch, disconnection of the common ground, U8 state loss, comparator saturation, stuck KILL, EN leakage and backfeed. Include resistive faults that keep REG5 above the trip point. The latch senses voltage only. Establish current, temperature and safe exposure bounds at each fault or revise the design.
- [ ] **Unplug W.J1 to isolate.** U8–U13 remain powered when SW1 is off. Review all PROTECTED copper and pre-U1 faults with the actual fuse, adapter foldback and worst thermal conditions. Confirm no unexpected start on connection, partial supplies or an intermittent USB-C contact. Measure standby current.
- [ ] Confirm the [window budgets](README.md) using actual supplier limits and samples. Verify C14–16 plus C25–30 ≥50 µF effective locally at the fault voltage, temperature, age and frequency. Exclude the remote insert reservoir from that minimum. Check rated ripple, ESL, stability and inrush at maximum total capacitance with the insert connected. Confirm the C23 output capacitor meets the reference requirement, C24 is 80–120 nF and C1 is 0.8–1.2 µF through their working swings.
- [ ] Review raw PROTECTED and STAR5 coupling into the sense returns. Budget 7 mV total for input offset, noise and ground error. Review the 84.5 mm BAD_N and 118 mm KILL routing for crosstalk, return discontinuities, loading and ringing. Verify R33 at the driver. Confirm front and back clearance, especially under the projecting A1 module, harness, lid, standoffs and tool access to J4.
- [ ] Qualify operation on an independently protected low-energy fixture before ordering. Verify the actual response of U4 to EN, including current decay. Require separate approval of fixture containment, an independent cutoff and the test envelope before fault injection. Start by exercising sense and logic inputs with the energy source disabled. Stop if any limit cannot be established.

### Main and boost protection review

- [ ] Verify R5 54.9 kΩ and R10 130 kΩ at ±1.5% total, and R15 1.30 kΩ at ±0.2% total. Verify R8, R9, R13, R19 and R20 within ±1.5%, R14 and R21 within ±0.2% including drift. Check the actual [TPS259474L](https://www.ti.com/lit/ds/symlink/tps25947.pdf) trip range against 2.252–2.878 A using a suitable fixture. Check U2 limiting within 420–545 mA. Determine whether any source foldback or input sag resets either latch.
- [ ] Confirm the [2.5 A fuse](https://datasheet.lcsc.com/datasheet/pdf/f9d1e619648bc30dba3bcfa2e5e44d0c.pdf) survives the real steady and repetitive loads with temperature derating. Check W.F1, Q1 and U1 combined resistance ≤100 mΩ warm, corresponding to the model's 23 + 12 + 45 + 20 mΩ. At 110 mΩ the recovery case fails. Review the 2.878 A upper trip estimate against every conductor and termination, including the input path ahead of U1. The upstream fuse alone cannot clear all faults.
- [ ] Review the energy exposure at U2, W.A1, R6 and R7 with an independent engineer before any fault trials. Allow for 2.17 J of branch input energy for a fault held from startup at the assumed limit, plus the energy stored on each rail. Determine current and pulse dissipation per component. Include overtemperature resets, interruptions to FAULT_N, reverse current and intermittent faults that can exceed this estimate. Reject uncontrolled restart or damage.

- [ ] Confirm [U5](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf) is the rising delay -1 and [U6](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf) has the table 7-1 pinout with B high. Verify [U7](https://www.ti.com/lit/ds/symlink/tps3808.pdf) is the adjustable G01. Cross-check pin 1 of all three against [placements](service.csv). Check U5 supply decoupling and ground return, DIV below 100 pF, SET below 10 pF desired and clean after reflow. Bound board leakage at SET, DIV, UV and READY. Budget ≤50 nA extra at DIV, ≤25 nA at UV, ≤1 µA at READY and ≤1% combined timing error beyond timer and resistor limits.
- [ ] Independently analyse unreported short pulses, open or shorted R10, R14, R19, R20, R21, open FAULT_N, U5 stuck low, U6 stuck high, missing CT connection and EN during partial supplies. Failures can disable shutdown or arm too soon. A reset of U7 clears the latch. Establish a safe bound on all retries, including thermal and input foldback, or interlock the branch before approval.
- [ ] Before committing to a board, qualify the loose boost module, limiting switch and timing logic on an independently protected fixture. Check for supply starvation, repetitive limiting and source delay. Use a benign open-drain test signal to test the logic. Keep live fault energy tests separate and require review of the fixture and its independent disconnect.

## First article after separate prototype approval

Use current-limited low-voltage fixtures and dummy loads. Leave the mixer, speakers and headphones disconnected. Power down and verify discharge before changing wiring. Use differential probes for different local returns.

- [ ] Inspect joints and polarity, check placement and resistance of R5, R10, R14–R21, C18 and C19, confirm no bridge between REG5 and STAR5, and check J1 shell and CC connections. Follow the [wiring card](wiring.html). Verify every loose lead first. Confirm W.J24 cavity 2 empty, reservoir polarity, strain relief, four lid plugs, isolated RCA sockets and blocked service USB power. Repeat after lid service.
- [ ] Test W in isolation first. Ramp REG5 load from zero to 300 mA, then step the load across source limits. Capture startup, transition between buck and boost, unload, ripple, current and temperature. Compare static regulation with 4.927–5.170 V. Investigate overshoot, instability or excessive dissipation before connecting the insert. Characterise shorts and open feedback only on a protected sacrificial fixture with independent shutdown.
- [ ] Capture W.J1, both sides of W.F1, Q1, U1, STAR5, W.U2, both converters, panel feeds, both sides of A.F1 and local returns simultaneously where possible. Verify the following operating limits through maximum processing, lights, relay switching and hot soak. Check all absolute and recommended device limits separately, including startup and shutdown.

| Local point | C26 operating screen |
| --- | --- |
| W.U3, W.U5–U7, W.A1 input and W.U4 input | ≥4.50 V at latch, timer, logic and supervisor, ≥4.45 V at each converter. Keep all 5 V nodes below 5.50 V. |
| P.A1 and P.U1 | ≥4.25 V at Seed and ≥4.35 V at both display rails. Confirm logic margins, LED current, brightness and touch operation. |
| A.F1 output relative to A.J_PWR1.2 | 4.77–5.25 V at the fuse output and ≥4.75 V locally at U28 and U35. Verify coil pull-in and release. |
| A.C54 and RAW24 | ≥22.10 V trough, additional sag and ripple ≤50 mV, RAW24 ≥23.04 V DC, insert load ≤26 mA and harness ≤0.50 Ω round trip. |

These are engineering screens. The lower controller and boost limits replace C21's blanket 4.75 V allocation. Check the [Seed3 supply range](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf), [LP5866 compliance](https://www.ti.com/lit/ds/symlink/lp5866.pdf) at actual LED forward voltages and boost efficiency ≥70% at the low input. The model assumes ≥80% efficiency for U4 under full load. Hold if assumptions fail and repeat the analysis.

- [ ] Measure cold start, inrush including the panel reservoir, brownout, rapid restart, latch reset, active-effect recovery and loss of each rail. Check display black during boot, coils off until permission, 12.5 s cold hold and 550 ms qualification per firmware. Exercise full lights during recovery. Record peak and sustained temperatures of W.U1–U13, L1, module, resistors, fuses, wires and plugs in the closed case.
- [ ] Record STAR5, READY, BOOST_EN, ARMED, FAULT_N, CLEAR_N, W.U2 input/output, W.A1 input voltage and current, RAW24 and W.J1 current. Verify timed delay from the rising supervisor threshold to READY of 180–420 ms. Check both falling and rising thresholds within the calculated combined 4.072–4.408 V envelope. Verify STAR5 reaches 4.50 V within 50 ms of crossing, stays within 4.50–5.50 V during operation, and U5 initialises with EN low. Verify command to ramp ≤50 ms and total delay from power-up to ramp ≤630 ms. Confirm U2 limit action at the actual module voltage. Check energy, startup timing and latch operation with the highest capacitance and rail load.
- [ ] Sweep supply interruption depth, duration, repetition and phase relative to enable, arming, fault and release. Include precharged rails, switch bounce, resets shorter than the supervisor response, thermal shutdown and load recovery. Verify no backfeed, uncommanded power pulses or repeated starts into a persistent fault. Capture short events with sufficient analogue bandwidth. Stop if any occur. The simulated reset intentionally demonstrates the possibility of re-enabling.
- [ ] Compare maximum measured steady and recovery demand against the modelled 1.8613 A and 2.1817 A including ripple, hot resistance and uncertainty. The main breaker floor has 70.7 mA modelled margin in recovery. Verify the actual margin at both temperature limits. Record all departures and repeat the analysis before acceptance.
- [ ] Run all inherited protection, bypass, return-path, contact bounce and stereo checks with the final firmware. Measure P.A1.20 relative to A.J_AUD1.5 and P.A1.40 relative to A.J_BP2.6 during display activity, service USB use, heartbeat, relay and lever events. Verify the 5 mV peak zero-input transient and 5 ms fault-to-dry limits. Save traces.

## Insert protection captures

Use the [component map](assembly.html) for these front pads. Attach insulated leads with W.J1 disconnected and capacitors discharged. Use low-capacitance differential probes. Record local ground offsets as well as absolute levels. Include bandwidth, loading, channel skew, sample interval and measurement uncertainty in each result.

| Capture group | Signals and pads |
| --- | --- |
| Power and memory | PROTECTED C20.1, RUN R32.1, RESET_N C24.1, READY R8.2, READY_N U13.4, UV_ARM R27.1 |
| Voltage decision | REG5 R22.1 and J3.1, REF25 C23.1, OV_IN R23.1, UV_IN R25.1, UV_REF R28.1, BAD_N R29.2 |
| Shutdown | CUT R33.1, KILL at both U11.2 and U12.2, REG_EN R30.2, ON C1.1, DUMP R31.2, STAR5 C9.1, U4 switching and current |

- [ ] Verify the two static thresholds independently. Expect OV between 5.250 and 5.331 V, armed UV between 3.160 and 4.356 V over the stated corners. Check the unarmed bias, reference rise, leakage and pulse sensitivity. Capture simultaneous /PRE and /CLR assertion and near-coincident release on both halves of U8. Reject any missed trip or accidental restart.
- [ ] Capture the fast shutdown path with suitable ≥100 MHz probes and ≥500 MS/s, increasing both as required. Measure from 20 mV comparator overdrive to cessation of energy delivery by the switches, including sense delay from REG5. Require ≤1 µs, peak inductor and charging currents ≤2.5 A, residual inductance ≤2.64 µH, extra ringing ≤15 mV and all affected rails below their own limits and 5.50 V. Allow for remaining stored energy. An EN edge alone cannot establish this result. Check all downstream ratings and actual peaks at the insert.
- [ ] Separately check U11 holds REG_EN below 0.4 V, U12 takes ON below 0.74 V in ≤1 ms and holds it below 0.13 V. Measure actual main current turn-off. Check R31 pulse stress, stored energy, U4 shutdown and temperature. Confirm U8 holds KILL after fault removal while PROTECTED is valid and SW1 stays on.
- [ ] Exercise all [eight model scenarios](transient.csv) and vary event phase. Include a cold short before READY, a slow discharge, a partial short, a 10 ms switch tap, a full reset, contact bounce, insertion with SW1 on, loss of READY only, collapse of PROTECTED and repeated adapter foldback. Determine worst-case exposure before arming, including a missing READY. Stop on an unsafe retry, excessive temperature or uncontrolled energisation. Confirm clearance before deliberate reset. Record separate high-speed and long-duration traces.

## Three timing captures

Use the [probe map](probes.svg) with Y down from the top left. Shop coordinates use Y up from the lower left. Use differential probes, secure insulated leads with power removed and keep loading within the budgets above. Record four simultaneous voltage channels at ≥10 ksample/s each, with ≥6 ms of stable STAR5 before enable and ≥1.5 s after enable. Use separate high-bandwidth records for narrow pulses, switching edges and current peaks.

1. **Start** from discharged RAW24. Record markers 1–4. Export CSV with the exact header `time_ms,star5_v,fault_n_v,boost_en_v,raw24_v`. Check every reported fault has cleared by 588.25 ms after enable. Investigate any interrupted flag. Independently confirm the actual rail trajectory and stable regulation.
2. **Held** uses markers 1, 2, 3 and 8 with header `time_ms,star5_v,fault_n_v,boost_en_v,armed_v`. On an isolated fixture with a benign load, assert FAULT_N with an open drain within 20 ms after enable, hold through shutdown, then release. Never drive it high. ARMED should rise after 644.70–719.68 ms, followed by EN falling within 1 ms, then ARMED returning low. Capture ≥250 ms of continued shutdown after release.
3. **Armed** uses the same second header. Assert FAULT_N at least 10 ms after ARMED rises. Require EN low within 1 ms after assertion. Independently confirm the ≤11 ms overcurrent reporting delay, latch persistence, and U2 actual turn-off and current decay.
4. Repeat with the low/high pulse widths in [logic.csv](logic.csv), including 10/10, 100/100 and 400/200 ms. Record CLEAR_N and U3 OK as well. Inspect pulse trains separately. Confirm one latched cutoff on the first qualified low after arming. Review isolated startup faults that clear during the grace period. Confirm no chatter, source reset or uncontrolled retry.

Run the [checker](capture.py) outside the simulation data directory. Replace both example uncertainties with calibrated absolute bounds per channel and time interval. It rejects ambiguities and repeated transitions. Passing sampled data cannot rule out missed events, thermal retries or hidden current limiting.

```sh
python3 c26/capture.py --test
python3 c26/capture.py --recordings bench/start.csv bench/held.csv bench/armed.csv --volts 0.005 --ms 0.05
```

## Listen and measure for new supply noise

Use the [bench protocol](../c12/TEST.md) and [analyser](../c12/bench.py). Match gains, sync markers, fixture, cable routing, loads and temperature across captures. Compare the same insert on a low-noise reference rail and on C26. For the reference use an isolated, current-limited fixture with W.J3 disconnected and no backfeed path. Check both ranges, channels, dry and processed, display dark, lit and animated, idle and busy. Repeat at low and high supply. Inspect the high-frequency switching spectrum and audio band for mixing and aliases.

```sh
python3 c12/bench.py --test
python3 c26/tones.py --test
python3 c26/tones.py --compare reference.wav c26.wav
```

The [tone screen](tones.py) uses both half-second idle windows, 2 Hz spacing and five-bin Hann power. It flags repeated 20 Hz–20 kHz peaks above −140 dBr, 12 dB above the local median and 6 dB above the reference within ±6 Hz. Inspect up to ten reported lines per channel and the full recordings. Short bursts and drifting tones can escape it. Hold for any unexplained new tone, noise or THD+N rise over 3 dB, clipping, missing blocks, degraded headroom, crosstalk or latency. Verify gain within ±0.25 dB and response within ±0.5 dB at 40 Hz and 15 kHz. Record independent review and listening results before claiming parity.
