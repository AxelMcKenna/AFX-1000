# C22 · Release record

**Hold PCB orders and powered use.** No hardware results, supplier approval or independent sign-off are recorded. Preserve the date, serials, part lots, firmware hash, equipment and calibration, temperatures, load, raw data and photos. Apply measurement uncertainty against the limit. Record each finding, corrective action and retest.

## Before a prototype order

- [ ] Check the [matched set](README.md). Apply the [C19 inspection and qualification plan](../c19/TEST.md) and [C20 mechanical trials](../c20/TEST.md) including their component checks. Use the C21 panel with 163 factory placements, C15 timing, C22 power, [wires](wires.csv) and [orders](orders.csv). This record supersedes earlier budgets, W circuitry, startup estimates, supply limits and stencil choices. Retain the stereo acceptance limits. Review all board plots independently with the vendor including through slots, drills, paste and panelisation. Record review of all 43 W placements and both hidden packages per the [service scope](service.md).
- [ ] Complete a copy of [quote.csv](quote.csv) with evidence for one complete build including GST, all minimum lots, assembly, inspection, materials and delivery to New Zealand. Verify the actual records and decide on the delivered price. NZ$650 is a target. A validated quote grants no authority to order.
- [ ] On a rated USB-C sink fixture with the intended sealed 5.1 V 3 A adapter and its captive lead, sense at the receptacle pads. Check no load through 2.23 A, steps, ripple, connector temperature, line range and warm operation. Keep mains equipment sealed. Qualify **4.845–5.355 V** including uncertainty and transients. Recalculate for any excursion. A 4.750 V input fails the modelled latch floor. Verify current advertisement and any higher measured startup demand before use.
- [ ] Check A.F1 1206L075/16WR on a coupon after intended reflow and hot soak at 300 mA. Use four-wire measurements. Target ≤200 mΩ, repeat calculations for a higher value. Confirm derating and trip behaviour. Measure W.C11 effective 4.15–5.17 µF over timing voltage, ageing and temperature. Verify U4 capacitor effective values at bias, inductor saturation margin and resistor tolerances over temperature.
- [ ] Independently review regulator stability, switching loops, thermal paths and single faults. In particular, an open R17 can drive excessive output. A current-limited converter may sustain a fault below the A.F1 trip current. Establish safe disconnection or revise protection before release. Review W.U1 trip limits and W.U2 fault response at actual component corners. Do not assume a fuse clears either fault.

## First article after separate prototype approval

Use current-limited low-voltage fixtures and dummy loads. Leave the mixer, speakers and headphones disconnected. Power down and verify discharge before changing wiring. Use differential probes for different local returns.

- [ ] Inspect joints and polarity, check placement and resistance of R16–R18 and C18, confirm no bridge between REG5 and STAR5, and check J1 shell and CC connections. Follow the [wiring card](wiring.html). Verify every loose lead first. Confirm W.J24 cavity 2 empty, reservoir polarity, strain relief, four lid plugs, isolated RCA sockets and blocked service USB power. Repeat after lid service.
- [ ] Test W in isolation first. Ramp REG5 load from zero to 300 mA, then step the load across source limits. Capture startup, transition between buck and boost, unload, ripple, current and temperature. Compare static regulation with 4.927–5.170 V. Investigate overshoot, instability or excessive dissipation before connecting the insert. Characterise shorts and open feedback only on a protected sacrificial fixture with independent shutdown.
- [ ] Capture W.J1, both sides of W.F1, Q1, U1, STAR5, W.U2, both converters, panel feeds, both sides of A.F1 and local returns simultaneously where possible. Verify the following operating limits through maximum processing, lights, relay switching and hot soak. Check all absolute and recommended device limits separately, including startup and shutdown.

| Local point | C22 operating screen |
| --- | --- |
| W.U3, W.A1 input and W.U4 input | ≥4.50 V latch, ≥4.45 V at each converter. Keep all 5 V nodes below 5.50 V. |
| P.A1 and P.U1 | ≥4.25 V at Seed and ≥4.35 V at both display rails. Confirm logic margins, LED current, brightness and touch operation. |
| A.F1 output relative to A.J_PWR1.2 | 4.77–5.25 V at the fuse output and ≥4.75 V locally at U28 and U35. Verify coil pull-in and release. |
| A.C54 and RAW24 | ≥22.10 V trough, additional sag and ripple ≤50 mV, RAW24 ≥23.04 V DC, insert load ≤26 mA and harness ≤0.50 Ω round trip. |

These are engineering screens. The lower controller and boost limits replace C21's blanket 4.75 V allocation. Check the [Seed3 supply range](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf), [LP5866 compliance](https://www.ti.com/lit/ds/symlink/lp5866.pdf) at actual LED forward voltages and boost efficiency ≥70% at the low input. The model assumes ≥80% efficiency for U4 under full load. Hold if assumptions fail and repeat the analysis.

- [ ] Measure cold start, inrush including the panel reservoir, brownout, rapid restart, latch reset, active-effect recovery and loss of each rail. Check display black during boot, coils off until permission, 12.5 s cold hold and 550 ms qualification per firmware. Compare charging with the measured earliest latch. Only 10.9 ms of estimated energy margin remains. Exercise full lights during recovery. At 595 mA boost limit the model gives 2.025 A with coils off and 2.229 A fully loaded against a provisional 2.048 A breaker floor. Require uninterrupted valid operation and safe fault shutdown. Reject cycling or nuisance trips. Record peak and sustained temperatures of W.U1/U2/U4, L1, module, resistors, fuses, wires and plugs in the closed case.
- [ ] Run all inherited protection, bypass, return-path, contact bounce and stereo checks with the final firmware. Measure P.A1.20 relative to A.J_AUD1.5 and P.A1.40 relative to A.J_BP2.6 during display activity, service USB use, heartbeat, relay and lever events. Verify the 5 mV peak zero-input transient and 5 ms fault-to-dry limits. Save traces.

## Listen and measure for new supply noise

Use the [bench protocol](../c12/TEST.md) and [analyser](../c12/bench.py). Match gains, sync markers, fixture, cable routing, loads and temperature across captures. Compare the same insert on a low-noise reference rail and on C22. For the reference use an isolated, current-limited fixture with W.J3 disconnected and no backfeed path. Check both ranges, channels, dry and processed, display dark, lit and animated, idle and busy. Repeat at low and high supply. Inspect the high-frequency switching spectrum and audio band for mixing and aliases.

```sh
python3 c12/bench.py --test
python3 c22/tones.py --test
python3 c22/tones.py --compare reference.wav c22.wav
```

The [tone screen](tones.py) uses both half-second idle windows, 2 Hz spacing and five-bin Hann power. It flags repeated 20 Hz–20 kHz peaks above −140 dBr, 12 dB above the local median and 6 dB above the reference within ±6 Hz. Inspect up to ten reported lines per channel and the full recordings. Short bursts and drifting tones can escape it. Hold for any unexplained new tone, noise or THD+N rise over 3 dB, clipping, missing blocks, degraded headroom, crosstalk or latency. Verify gain within ±0.25 dB and response within ±0.5 dB at 40 Hz and 15 kHz. Record independent review and listening results before claiming parity.
