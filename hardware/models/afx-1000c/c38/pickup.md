# Will the gain relays switch after a warm restart?

**Hold fabrication and powered use.** The C38 model has enough DC voltage at room temperature with a 50 mV loss across U39. At a winding temperature of 75 °C the two gain relays can run out of pickup margin in the model. This is a stress case. No enclosure temperature, contact behaviour or U39 loss has been measured.

The practical risk is a wrong gain setting on one or both channels. K2 and K3 share a driver. A valid command cannot prove that both relays moved. Check both poles of all three relays, starting from released contacts. A relay that stays closed once energised can still fail to pick up again.

[Pin locator](assembly.html) · [Results under loaded_dc](checks.json) · [Copper matrices](copper.json) · [Blank readings](pickup.csv) · [Offline checker](pickup.py) · [C38 overview](README.md)

## Where to measure

All pins are on the **insert**, viewed from the component side. Read the voltage across the two named pins. The second pin is the local reference. Neither end of a coil is a probe ground. Use isolated differential measurements on a separately reviewed, current- and energy-limited fixture. Keep the mixer disconnected during fixture checks.

| Quantity | Positive | Negative | Lowest modelled voltage at 125 mA | Required check |
| --- | --- | --- | ---: | --- |
| Fuse output | F1.2 | J_PWR1.2 | 4.8477 V | Record as upstream reference |
| U39 loss | U39.1 | U39.5 | 50 mV assumed | ≤50 mV in forward operation |
| U39 output | U39.5 | J_PWR1.2 | 4.7968 V | 4.77–5.25 V |
| U27 supply | U27.6 | U27.2 | 4.7917 V | 4.75–5.25 V |
| U28 supply | U28.8 | U28.4 | 4.7940 V | 4.75–5.25 V |
| K1 bypass | K1.1 | K1.16 | 4.7874 V | Both outputs change from dry to wet |
| K2 gain | K2.1 | K2.8 | 4.7826 V | Both input pad paths open |
| K3 gain | K3.1 | K3.8 | 4.7824 V | Both feedback paths close |

Each pair below is written common–throw. Follow the contact itself. Parallel paths on a populated board can mislead a continuity meter. Confirm the unused throw on an isolated part and verify the actual signal transfer after soldering.

| Relay | Released left / right | Energised left / right | Orientation |
| --- | --- | --- | --- |
| K1 | 4–6 / 13–11 | 4–8 / 13–9 | G5V-2-H1 DC5, pin 1 at (80, 32) mm, non-polar coil |
| K2 | 3–2 / 6–7 | 3–4 / 6–5, spare throws | G6K-2F-Y DC5, positive pin 1 at (24.5, 38.2) mm |
| K3 | 3–2 / 6–7, spare throws | 3–4 / 6–5 | G6K-2F-Y DC5, positive pin 1 at (51.5, 38.2) mm |

Coordinates start at the top left and increase down and right. Check the orientation mark at the coil end. The [Omron G5V-2 drawing, page 4](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) shows a **bottom** view. The [G6K-2F-Y drawing, page 6](https://components.omron.com/sites/default/files/datasheet_pdf/K106-E1.pdf) shows a **top** view. The verifier compares all 24 land positions, sizes, drills, mask, paste membership and net assignments against those conventions. K2 and K3 are in the [SMT BOM](insert-bom.csv). Arrange any preselection before placement. K1 is on the [through-hole list](non-smt.csv).

## How close is the limit?

At 23 °C, the catalogue maximum must-operate voltages are 3.75 V for K1 and 4.00 V for K2 and K3. Omron warns that hot-start pickup can require more voltage. For sensitivity, multiply both winding resistance and the room pickup limit by `1 + 0.004 × (winding °C − 23)`. This assumes constant pickup current and the approximate copper coefficient. At 75 °C the gain pair then requires 4.832 V. Magnetic behaviour, ageing, self-heating over time, contact dynamics and production variation need separate tests.

The table gives available voltage minus estimated pickup voltage, in mV. For each single hot winding, hold the other two at 0 °C to load the supply. For the last column set all three to the row temperature and take the smallest margin. Use the lower result of the two copper grids.

| Winding | K1 alone hot | K2 alone hot | K3 alone hot | All same temperature |
| ---: | ---: | ---: | ---: | ---: |
| 23 °C | +1049.3 | +794.4 | +794.3 | +797.8 |
| 50 °C | +646.7 | +364.4 | +364.2 | +371.1 |
| 65 °C | +422.9 | +125.3 | +125.1 | +133.7 |
| 70 °C | +348.3 | +45.6 | +45.4 | +54.5 |
| 75 °C | +273.6 | −34.2 | −34.3 | −24.8 |
| 80 °C | +199.0 | −113.9 | −114.0 | −104.0 |

These 48 calculations hold the supply conditions of the lowest fixed-current K3 case on each grid. They solve winding currents as voltage divided by resistance, starting at 90% of nominal resistance at 23 °C (166.7 Ω for K1, 237 Ω each for K2 and K3). Other loads stay at 25.5 mA. The warmer coils draw less and recover some voltage. The table cannot establish a maximum operating temperature.

**First option for a one-off build** — If the actual hot margin is small, select two 5 V gain relays that pick up by 3.75 V including uncertainty at 23 °C. Under the same approximation this projects to 4.53 V at 75 °C, about 252 mV below the fixed-load K3 floor. Recheck both after soldering and hot soak. The [estimate](orders.csv) includes two relays. Another pair at the same rate would add about NZ$6.58 before any extra freight. Do not substitute a 4.5 V winding. It draws more current and Omron specifies rated drive.

## What the supply model covers

- Solve 1,728 combinations of four load states, three inputs (4.845, 5.100 and 5.355 V), two REG5 limits, three insert fuse resistances (100, 200 and 290 mΩ), two grids, two contact values (10 and 20 mΩ), two extra input path resistances (0 and 20 mΩ) and three boost loads. The boost cases represent fixed demand or either current limit.
- The insert draws 25.5 mA with coils off, 64.5 mA with K1, 80.5 mA with the gain pair and 125 mA in the all-on stress case. The last case includes 39 mA for K1, 27.5 mA each for K2 and K3 and 31 mA for everything else including U39. Use 100 mΩ per driver, with Q2 carrying both gain currents. These are design allowances.
- Model the six shared returns with the existing power and panel matrices. Split insert currents between the drivers, dividers and local devices. Use 30 µm copper at 50 °C and 20 µm barrel plating. Compare 8 and 10 cells/mm for ground and 20 and 22 for other insert nets. The largest paired voltage change was 0.484 mV and the largest sampled ground offset relative to J_PWR1.2 was 0.520 mV. Grid agreement checks numerical sensitivity only.
- At 125 mA with the 290 mΩ fuse, U39 has **26.85 mV** of output margin above 4.77 V after the assumed 50 mV forward drop. An 80 mV drop would miss the limit by 3.15 mV. Keep the separate conservative 17.69 mV planning margin from the C38 overview. Both estimates spend the same voltage budget.
- Excludes switching ripple, pickup transients, mixer ground paths and changes in 3.3 V return distribution. The grids do not predict temperature rise. Record the actual U39 drop across load and temperature. Its turn-on threshold does not specify the loaded drop at 5 V.

## How to record a test

1. Copy [pickup.csv](pickup.csv) for one assembly serial. Keep all six rows. Record winding temperature at pickup, with a 23 ±1 °C reference and the highest relevant hot restart condition. Document the winding temperature measurement method and uncertainty, enclosure state, hot dwell, off time, load, serials and relay lots. External case temperature alone cannot establish winding temperature.
2. Use an isolated relay fixture to characterise pickup from fully released contacts. Do not inject a test voltage into the populated driver. Record the largest voltage needed for both poles to transfer across repeated trials, including the hottest credible restart. Preserve the link between each part and its installed position. Repeat the transfer checks after assembly.
3. Capture minimum available coil voltage **during commanded drive after the edge**, including droop through transfer, and local forward supply extremes. Keep the edge, timing and release waveforms for separate review. Use mV throughout. Give one positive absolute error bound covering each differential reading in that row. Include instrument, probe and repeatability errors. Use the worst combination across trials.
4. Enter `yes` only when the named pole transfers reliably and returns on release. Use `no` for a failure. Point `evidence` to the raw captures and test notes. Keep the originals. From this directory run `python3 pickup.py --record /path/to/readings.csv`.
5. Exit 2 means incomplete or malformed data. Exit 1 flags a limit or transfer issue. Exit 0 requires positive `coil_min_mV − pickup_max_mV − 2 × voltage_error_mV` for every row, the room pickup limits, both transfers and the listed loss and minimum rail checks. The script cannot authenticate captures or judge whether the hot test was severe enough.

**An exit of 0 keeps the engineering hold.** Independently check peak rail voltages, the 125 mA current ceiling, turn-off, contact bounce, inter-relay skew, mixed gain states, audio transients, delayed dry return, thermal limits and the remaining [qualification work](README.md#evidence-needed-before-adoption).

## Catch two stuck relays that sound the right volume

A final output reading alone can miss a range failure. At 1 kHz, changing MAIN to SEND should nearly double the signal reaching the ADC and halve the gain after the DAC. If both relays stay in MAIN, the end-to-end level can still look correct. The ADC then gets about **6 dB less signal** than intended in SEND. If both stay in SEND, MAIN can run out of ADC headroom about **6 dB earlier**.

| Transfer on one channel from a correct MAIN state | Change in ADC / input | Change in output / DAC | Combined analogue change |
| --- | ---: | ---: | ---: |
| Both transfer | +6.02 dB | −6.02 dB | ≈0 dB |
| K2 only | +6.02 dB | 0 dB | +6.02 dB |
| K3 only | 0 dB | −6.02 dB | −6.02 dB |
| Neither transfers | 0 dB | 0 dB | 0 dB |

These are settled, linear estimates with equal load and source conditions. K2 removes one of two parallel 6.19 kΩ feedback resistors around U28. K3 adds a second 36.5 kΩ feedback resistor around U29. The [offline diagnostic](ranges.py) includes the fitted 100 pF and 15 pF capacitors. A failed reading can also indicate incorrect parts, loading, measurement error or another circuit fault.

### Record the two gains separately

Only after the electrical review, use the isolated fixture with speakers and headphones disconnected. Keep the same low, unclipped 1 kHz source and a fixed receiving load on both channels. Disable effects and keep the controls at unity. Capture each settled **wet** state after K1 transfers. Keep K1 dry during range switching. Inspect the timing and bounce separately.

| AC amplitude | Left signal and return | Right signal and return |
| --- | --- | --- |
| Input | J_IN1.1 and .2 | J_IN2.1 and .2 |
| ADC | J_AUD1.1 and .5 | J_AUD1.2 and .5 |
| DAC | J_AUD1.3 and .5 | J_AUD1.4 and .5 |
| Output | J_OUT1.1 and .2 | J_OUT2.1 and .2 |

Copy [ranges.csv](ranges.csv). For the same serial, record MAIN, SEND and the return to MAIN at room temperature and again after hot soak. Use high-impedance differential sensing at the listed points. Enter the RMS amplitude of the 1 kHz component in mV, excluding DC. Use matching time windows and verify a clean waveform, sufficient signal above noise and no clipping. Save the raw data under the evidence ID in each row.

Enter a positive upper bound in percent on **each** reading in a row. For example, `0.25` means ±0.25% per amplitude. For fractional error e, the checker adds 20 log₁₀((1+e)/(1−e)) dB for each of the two rows being compared. At 0.25% this uses about 0.087 dB of the provisional ±0.25 dB diagnostic band. Use calibrated readings. Excessive uncertainty calls for a better measurement.

Run `python3 ranges.py --record /path/to/readings.csv`. For each channel and temperature it checks the SEND changes above and a return to 0 dB change in both stages relative to the initial MAIN. Exit codes follow the pickup checker. The synthetic self-test covers all 64 sequences of the two contacts across three settled states on one channel. Only MAIN → SEND → MAIN passes. This test does not measure absolute gain, dropout during transfer, noise, distortion or the performance of the other audio functions. Preserve the independent stereo checks.
