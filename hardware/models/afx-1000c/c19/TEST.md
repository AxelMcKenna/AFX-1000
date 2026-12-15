# C19 · Release record

**Fabrication hold.** No physical measurements or supplier approvals have been recorded. Create a dated record for each assembly with serial, component lots, firmware hash, equipment, calibration, uncertainty, supply, ambient, load, raw traces and worst results.

## Before ordering boards

- [ ] Use the [matched set](README.md). Independently check all three sets of copper, mask, plated and non-plated holes, paste, polarity and contours in a second viewer. Confirm the 100 × 100 mm insert, two copper layers, 1.6 mm thickness, 1 oz copper, 0.30 mm finished via drills and solder mask tenting with the board house. Review clearances under the screw heads, capacitors, headers and relay bodies. Check harness lengths on the printed fit pieces.
- [ ] Confirm the factory can supply the LP5866, MPR121QR2 and AS5600-ASOT and verify all 163 placements per panel in the supplier preview. Use the full C12 factory files and a separate power-only foil. Check the power IC joint inspection method before purchasing materials. Include any additional tooling or outside assembly costs.
- [ ] Complete all component and fixture checks under **Before a prototype order** in [C17](../c17/TEST.md) and **Before committing to boards** in [C12](../c12/TEST.md). Use C19 for the insert layout and the C15 timing profile. Use the 163-placement checks only. The C19 [order list](orders.csv) and [quote](quote.csv) supersede older budget, placement and loose-sensor instructions. Recheck the 36.5 kΩ lot and relay suffixes. Obtain evidence for the complete delivered NZD total including GST. Require less than NZ$650.
- [ ] Have an independent reviewer record acceptance or changes for the revised layout, supply protection, actual part drawings, assembly process and vendor files. Hold on any unresolved mismatch.

## First article only after prototype approval

Complete the remaining [C17 electrical checks](../c17/TEST.md) and [C12 bench plan](../c12/TEST.md) with the C19 insert. Use a current-limited low-voltage fixture and dummy loads with the mixer, speakers and headphones disconnected. Do not hot-plug the harness. Check reservoir discharge before handling. The following checks address the layout change.

| Test | Decision | Result |
| --- | --- | --- |
| Local 5 V rails under peak LED, DSP and relay loads, cold and warm | Target at least 4.77 V at F1.2 relative to J_PWR1.2 to reserve 20 mV for distribution. Require at least 4.75 V locally at U28 and U35, valid sensor and logic margins, and confirmed coil pull-in and release across temperature. Check F1, leads, driver and connector drops separately. | Open |
| Incremental coil loading | With matched static loads measure F1.2 to each coil supply and R500.1, U28 and U35 supply across local pins, Q1 and Q2 returns, J_AUD1.5 and every jack return relative to J_PWR1.2. Use differential measurements suitable for µV changes. Compare with [mesh results](copper-mV.json) after adjusting for actual currents and copper. Investigate unexpectedly large shifts. | Open |
| Range control, relay edges, heartbeat and lights | Scope R500.1, VREF_2V5, both jack returns and both loaded outputs through complete events. With zero input require peak ≤5 mV on both outputs, including bounce. Include power loss, restart, reference faults and manual bypass. Check the right channel with SEND and GAIN_LOW switching. Confirm stable dry contacts within 5 ms of a fault threshold crossing. | Open |
| Matched stereo recordings | Use [bench.py](../c12/bench.py) and a calibrated reference with the same source, load and gain. Include both ranges, dry and wet, dark and bright, heartbeat running, idle, maximum processing and thermal soak. Apply the C12 gain, frequency response and noise checks. Reject clipping, lost blocks, audible control leakage or unexplained degradation. Compare THD+N, noise spectra, crosstalk and latency before claiming parity. | Open |

Do not treat a simulated pass as a measured result. Keep the four-layer C17 layout available for comparison if the C19 return paths or switching behaviour fail qualification. Reprice any change.
