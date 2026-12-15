# C24 · Release record

**Hold PCB orders and powered use.** No hardware results, supplier approval or independent sign-off are recorded. Preserve the date, serials, part lots, firmware hash, equipment and calibration, temperatures, load, raw data and photos. Apply measurement uncertainty against the limit. Record each finding, corrective action and retest.

## Before a prototype order

- [ ] Check the [matched set](README.md). Apply the [C19 inspection and qualification plan](../c19/TEST.md) and [C20 mechanical trials](../c20/TEST.md) including their component checks. Use the C21 panel with 163 factory placements, C15 timing, C24 power, [wires](wires.csv) and [orders](orders.csv). This record supersedes earlier budgets, W circuitry, startup estimates, supply limits and stencil choices. Retain the stereo acceptance limits. Review all board plots independently with the vendor including through slots, drills, paste and panelisation. Record review of all 47 W placements and both hidden packages per the [service scope](service.md).
- [ ] Complete a copy of [quote.csv](quote.csv) with evidence for one complete build including GST, all minimum lots, assembly, inspection, materials and delivery to New Zealand. Verify the actual records and decide on the delivered price. NZ$650 is a target. A validated quote grants no authority to order.
- [ ] On a rated USB-C sink fixture with the intended sealed 5.1 V 3 A adapter and its captive lead, sense at the receptacle pads. Check no load through the recovery peak and up to the 2.88 A upper breaker estimate, steps, ripple, connector temperature, line range and warm operation. Keep mains equipment sealed. Qualify **4.845–5.355 V** including uncertainty and transients. Recalculate for any excursion. A 4.750 V input fails the modelled latch floor. Verify current advertisement and any higher measured startup demand before use.
- [ ] Check A.F1 1206L075/16WR on a coupon after intended reflow and hot soak at 300 mA. Use four-wire measurements. Target ≤200 mΩ, repeat calculations for a higher value. Confirm derating and trip behaviour. Measure W.C11 effective 4.15–5.17 µF over timing voltage, ageing and temperature. Verify U4 capacitor effective values at bias, inductor saturation margin and resistor tolerances over temperature.
- [ ] Independently review regulator stability, switching loops, thermal paths and single faults. In particular, an open R17 can drive excessive output. A current-limited converter may sustain a fault below the A.F1 trip current. Establish safe disconnection or revise protection before release. Review W.U1 trip limits and W.U2 fault response at actual component corners. Do not assume a fuse clears either fault.

### C24 protection review

- [ ] Verify R5 54.9 kΩ and R10 100 kΩ at ±1.5% total, and R15 1.30 kΩ at ±0.2% total. Check R9 and R14 within ±1.5%. R10 and R11 both use 100 kΩ. Check the actual [TPS259474L](https://www.ti.com/lit/ds/symlink/tps25947.pdf) trip range against 2.252–2.878 A using a suitable fixture. Check U2 limiting within 420–545 mA. Determine whether any source foldback or input sag resets either latch.
- [ ] Confirm the [2.5 A fuse](https://datasheet.lcsc.com/datasheet/pdf/f9d1e619648bc30dba3bcfa2e5e44d0c.pdf) survives the real steady and repetitive loads with temperature derating. Check W.F1, Q1 and U1 combined resistance ≤100 mΩ warm, corresponding to the model's 23 + 12 + 45 + 20 mΩ. At 110 mΩ the recovery case fails. Review the 2.878 A upper trip estimate against every conductor and termination, including the input path ahead of U1. The upstream fuse alone cannot clear all faults.
- [ ] Review the energy exposure at U2, W.A1, R6 and R7 with an independent engineer before any fault trials. Allow for 2.71 J of branch input energy during a continuous fault at the assumed limit, plus the energy stored on each rail. Determine current and pulse dissipation per component. Include overtemperature resets, interruptions to FAULT_N, reverse current and intermittent faults that can exceed this estimate. Reject uncontrolled restart or damage.

- [ ] Verify U5 is the push-pull TLV7011DBVR, marked 1IC2, including the actual reel orientation. On the front, pin 1 is lower right and drives U3.5. R14 pad 2 now goes to U5.3. Check R19 at 100 kΩ ±1.5% total and R20 at 36.5 kΩ ±0.2% total. Verify the pulldown, shutoff and reset states against single faults including an open R14, open R19, shorted R20 and U5 output stuck high. Some failures can prevent latching. Keep a separate current limit and disconnect on every test fixture.
- [ ] Review the [comparator limits](https://www.ti.com/lit/ds/symlink/tlv7011.pdf) at actual voltage and common mode. The model allows 40 mV combined input error including offset, hysteresis, local grounds and reference leakage. Check negative clamp current on supply loss against the estimated 2.54 mA through R14. Verify time to valid output relative to READY on slow starts and partial restarts. Input leakage including capacitor and board contamination must stay within the 1 µA timing budget. Qualify at temperature.

## First article after separate prototype approval

Use current-limited low-voltage fixtures and dummy loads. Leave the mixer, speakers and headphones disconnected. Power down and verify discharge before changing wiring. Use differential probes for different local returns.

- [ ] Inspect joints and polarity, check placement and resistance of R5, R10, R15–R20, C18 and C19, confirm no bridge between REG5 and STAR5, and check J1 shell and CC connections. Follow the [wiring card](wiring.html). Verify every loose lead first. Confirm W.J24 cavity 2 empty, reservoir polarity, strain relief, four lid plugs, isolated RCA sockets and blocked service USB power. Repeat after lid service.
- [ ] Test W in isolation first. Ramp REG5 load from zero to 300 mA, then step the load across source limits. Capture startup, transition between buck and boost, unload, ripple, current and temperature. Compare static regulation with 4.927–5.170 V. Investigate overshoot, instability or excessive dissipation before connecting the insert. Characterise shorts and open feedback only on a protected sacrificial fixture with independent shutdown.
- [ ] Capture W.J1, both sides of W.F1, Q1, U1, STAR5, W.U2, both converters, panel feeds, both sides of A.F1 and local returns simultaneously where possible. Verify the following operating limits through maximum processing, lights, relay switching and hot soak. Check all absolute and recommended device limits separately, including startup and shutdown.

| Local point | C24 operating screen |
| --- | --- |
| W.U3, W.U5, W.A1 input and W.U4 input | ≥4.50 V at latch and comparator, ≥4.45 V at each converter. Keep all 5 V nodes below 5.50 V. |
| P.A1 and P.U1 | ≥4.25 V at Seed and ≥4.35 V at both display rails. Confirm logic margins, LED current, brightness and touch operation. |
| A.F1 output relative to A.J_PWR1.2 | 4.77–5.25 V at the fuse output and ≥4.75 V locally at U28 and U35. Verify coil pull-in and release. |
| A.C54 and RAW24 | ≥22.10 V trough, additional sag and ripple ≤50 mV, RAW24 ≥23.04 V DC, insert load ≤26 mA and harness ≤0.50 Ω round trip. |

These are engineering screens. The lower controller and boost limits replace C21's blanket 4.75 V allocation. Check the [Seed3 supply range](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf), [LP5866 compliance](https://www.ti.com/lit/ds/symlink/lp5866.pdf) at actual LED forward voltages and boost efficiency ≥70% at the low input. The model assumes ≥80% efficiency for U4 under full load. Hold if assumptions fail and repeat the analysis.

- [ ] Measure cold start, inrush including the panel reservoir, brownout, rapid restart, latch reset, active-effect recovery and loss of each rail. Check display black during boot, coils off until permission, 12.5 s cold hold and 550 ms qualification per firmware. Exercise full lights during recovery. Record peak and sustained temperatures of W.U1/U2/U4/U5, L1, module, resistors, fuses, wires and plugs in the closed case.
- [ ] During cold start and recovery record W.U2 input and output, W.A1 input current, RAW24, STAR5, HOLD, TIME_IN, TIME_REF, CLEAR_N, FAULT_N, BOOST_EN and W.J1 current. Separate the low-voltage ramp from regulated operation. Check that the source actually delivers enough energy during limiting. Nominal resistance across U2 applies only when fully on. Recalculate if W.A1 drops below the model input. Check the real charging interval against the earliest latch with at least the modelled 49.47 ms margin. Stop on brownout, nuisance trip, oscillation or stalled startup.
- [ ] Before a fresh cycle check voltage across C11 within ±121.8 mV. Confirm the local supply varies by ≤100 mV throughout the timed fault interval. Test the assumed 467.27–905.25 ms continuous fault timing window, including initial deglitch on the upper end. Record whether a sustained fault stays off. Test precharged, partially discharged, intermittent and rapid restart cases separately. Hold if the bounded model does not cover actual behaviour. Monitor the controller and 24 V branch for any reset. Use protected low-voltage load fixtures only.
- [ ] Compare maximum measured steady and recovery demand against the modelled 1.859 A and 2.179 A including ripple, hot resistance and uncertainty. The main breaker floor has 73 mA modelled margin in recovery. Verify the actual margin at both temperature limits. Record all departures and repeat the analysis before acceptance.
- [ ] Run all inherited protection, bypass, return-path, contact bounce and stereo checks with the final firmware. Measure P.A1.20 relative to A.J_AUD1.5 and P.A1.40 relative to A.J_BP2.6 during display activity, service USB use, heartbeat, relay and lever events. Verify the 5 mV peak zero-input transient and 5 ms fault-to-dry limits. Save traces.

## Paired timing captures

Use the [front-side probe map](probes.svg). Markers 1–4 match the data columns after time. The map uses Y down from the upper left. The placement file uses Y up from the lower left. Solder insulated leads with power disconnected where a component covers the point. Check for shorts and secure leads before testing.

**Open.** The [reduced-power cases](reduced.csv) meet the timing screen in simulation. The actual current-limited boost behaviour is unknown. Verify a loose module and a protected test fixture before approving boards. Reproduce high capacitance, high output, maximum line load and rapid ramp. If the limiter starves the module or the latch cuts out, keep the hold. Do not increase the delay until a new fault-energy analysis supports it.

Measure TIME_IN and TIME_REF directly at U5 with high-impedance, low-capacitance probes in an additional run. Confirm a falling crossing near 26.7% of STAR5. Compare the actual divider to the 26.41–27.08% calculated range and the crossing to the ±40 mV allowance. Capture CLEAR_N and BOOST_EN through the crossing. Check for chatter, backfeed, a high output during a held fault and a delayed release after thermal cycling. Verify no false trips from display activity or switching loads. Confirm propagation from the input threshold to loss of boost enable within 1 ms.

Use four time-aligned analogue channels referenced to the power board with suitable isolated probes. Export volts in CSV with this exact header. Record at least 10 ksample/s per channel with no decimation or missing intervals. Keep the higher bandwidth raw waveforms for ringing, current peaks and fast shutdown review.

```csv
time_ms,star5_v,fault_n_v,boost_en_v,raw24_v
```

1. For startup, capture a stable STAR5 for at least 5 ms before BOOST_EN rises, with RAW24 discharged. Continue for at least 1.5 s. Record the U2 current and W.A1 input voltage separately with matching trigger references.
2. For the latch test, use a qualified open-drain fixture on FAULT_N with a benign load. Start with BOOST_EN high. Record at least 5 ms before assertion, hold the line low through disable, release it and record at least 250 ms of continued shutdown. Avoid forcing the line high. This exercises the latch without deliberately shorting a power rail. Check actual U2 behaviour separately.
3. Replace the example uncertainties with calibrated absolute bounds per voltage channel and per measured interval. Repeat for cold and hot operation and source extremes. Compare the worst startup with the fastest trip across all results. Require ≥49.47 ms reserve. Save both captures, measured currents and the result for each condition.

```sh
python3 c24/capture.py --test
python3 c24/capture.py --compare captures/startup.csv captures/held.csv --volts 0.005 --ms 0.05
```

Use a separate recording directory. The design folder already contains a simulated startup table. The [checker](capture.py) brackets edges by adjacent samples and reserves 11 ms for FAULT deglitch. Ambiguous logic levels, repeated pulses, a missing fault release test and inadequate margins require review. A short unreported pulse, cycling between samples, an interrupted current limit or a fault outside the capture can evade this check. A passing trace alone cannot qualify the board.

## Listen and measure for new supply noise

Use the [bench protocol](../c12/TEST.md) and [analyser](../c12/bench.py). Match gains, sync markers, fixture, cable routing, loads and temperature across captures. Compare the same insert on a low-noise reference rail and on C24. For the reference use an isolated, current-limited fixture with W.J3 disconnected and no backfeed path. Check both ranges, channels, dry and processed, display dark, lit and animated, idle and busy. Repeat at low and high supply. Inspect the high-frequency switching spectrum and audio band for mixing and aliases.

```sh
python3 c12/bench.py --test
python3 c24/tones.py --test
python3 c24/tones.py --compare reference.wav c24.wav
```

The [tone screen](tones.py) uses both half-second idle windows, 2 Hz spacing and five-bin Hann power. It flags repeated 20 Hz–20 kHz peaks above −140 dBr, 12 dB above the local median and 6 dB above the reference within ±6 Hz. Inspect up to ten reported lines per channel and the full recordings. Short bursts and drifting tones can escape it. Hold for any unexplained new tone, noise or THD+N rise over 3 dB, clipping, missing blocks, degraded headroom, crosstalk or latency. Verify gain within ±0.25 dB and response within ±0.5 dB at 40 Hz and 15 kHz. Record independent review and listening results before claiming parity.
