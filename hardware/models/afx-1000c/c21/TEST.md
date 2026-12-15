# C21 · Release record

**Open. Hold PCB orders and powered use of the unit.** Record serial numbers, lot codes, date, equipment, calibration, test conditions, photos and raw traces. Apply measurement uncertainty against the limit. Each result needs evidence. Update the outcome after any part, board, cable or firmware change.

## Before ordering the prototype

- [ ] Confirm the [matched set](README.md). For the inherited [C19 checks](../c19/TEST.md), substitute C21 panel, [wiring](wiring.html), [power fitting list](power-parts.csv) and [quote](quote.csv). Retain the C19 stereo board, C14 power PCB, C15 timing and [C20 case checks](../c20/TEST.md). Complete the mechanical, supplier and loose-component checks referenced there.
- [ ] Establish the source voltage with the actual sealed 5.1 V 3 A supply, captive lead, representative rated USB-C sink fixture and calibrated electronic load. Sense directly at the fixture receptacle pads with separate probes. Record the loaded minimum, ripple, connector heating, load-step response and voltage after warm-up through 1.716 A. Use a fixture appropriate to the source and its advertised current. Leave mains equipment sealed. No unit PCBs are needed.
- [ ] Use **5.061 V minimum after uncertainty** at the pads for the initial 200 mΩ A.F1 screen. This rounds up the larger of the two mesh thresholds. If the warm A.F1 resistance exceeds 200 mΩ, or the supply misses this screen, hold and repeat the budget with measured values. Do not raise the adapter voltage, bypass protection or assume the operating load is smaller. The screen leaves very little reserve. Check the highest no-load and transient voltages against every part limit too. Confirm the 5.25 V upper assumption in the circuit analysis or repeat it at the measured maximum. Record the supply serial and keep it paired with the build.
- [ ] Check 1206L075/16WR marking, pad fit, rating, derating and trip behaviour. Measure four-terminal resistance after intended reflow and thermal soak at 300 mA on a coupon. Include lot spread and cold starts. The preliminary allocation allows at most 60 mV drop at 300 mA. Separately review W.F1, the eFuse, fault current and switch timing under the C17 plan.
- [ ] Check the gauges, insulation diameters, terminal series, lengths, retention and fitted resistance of the six preterminated assemblies. Use the actual housing drawings. Prove 22 AWG fit on a plated 0.95 mm sample including tolerances. Test lid opening and unplugging with dummy boards. Confirm that W.J4 strain relief prevents load on the joints and that the P.J4 reservoir cannot foul the lid.
- [ ] Independently inspect Gerbers, drills, assembly preview, stencil apertures, both sensor orientations and the W.J4 fit exception. Confirm two 163-placement panels, input fuse stock, all tooling, MOQ, GST and delivery. Complete the [nine-group quote](quote.csv) with supporting records and verify a total below NZ$650. Independent engineering acceptance of the revised routing and harness is pending.

## After prototype approval

Perform the [C19 first article sequence](../c19/TEST.md) including its earlier protection, recovery, timing and stereo tests. Disconnect speakers, headphones and mixer. Use current-limited fixtures. Do not hot-plug internal cables. Also record the following.

| Measurement | Acceptance | Result |
| --- | --- | --- |
| Loose harness and assembled dry test | Check every wire before soldering. Confirm both returns, empty W.J24 cavity 2, no stray strands, correct reservoir polarity, isolated RCA mounts and no unintended service USB power path. | Open |
| Loaded rails | Capture W.J1, W.F1, Q1, U1, STAR5, U2, boost input, P.J4, Seed, LED driver and both sides of A.F1 with local returns. Measure branch currents together during cold start, maximum processing, all LEDs and relay operation. Repeat warm. Require 4.77 V at A.F1.2 relative to A.J_PWR1.2 and 4.75 V locally at U28, U35, Seed, driver and boost input during normal operation. Verify coil pull-in, logic levels and relay release. | Open |
| Return paths | Use high-impedance differential probes to avoid shorting grounds through the scope. Record P.A1.20 relative to A.J_AUD1.5 and P.A1.40 relative to A.J_BP2.6. Capture display dark, maximum, animation and changes with touch, lever, heartbeat, relay edges and service USB. Reconcile any excess over the model at the measured currents. | Open |
| Audio | Repeat both channels and gain ranges with terminated inputs and active signals. Compare dry and wet paths, FFT noise, LED-related tones, crosstalk, headroom, latency and switching transients at each display state against the inherited limits. Record raw data. DC offsets alone cannot establish an audio pass. | Open |
| Service | Cycle lid removal with power disconnected and capacitors discharged. Recheck strain relief, cable insulation, solder joints, plug seating, contact drop and RCA clearance after reassembly. | Open |

No clean CAD report or calculated voltage qualifies the hardware for performance use.
