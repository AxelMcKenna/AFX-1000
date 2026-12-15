# C46-M1 insert current and relay drive

**Hold fabrication and powered use.** This is a calculation for the [C46-M1 insert, C45B S2 power board and C21 panel](README.md). The five measurement sheets are blank. Only the separate [mechanical trial](mechanical/README.md) is ready to try.

## How much current is left?

The 5 V insert feed has a 95 mA running allocation. The **7.88 mA remaining** with both relays on depends on keeping every other 5 V load together within 25.50 mA. Neither the panel nor the separate 24 V branch passes through this feed. Both affect the common supply and return paths.

| State | K1 bypass coil | K3 gain coil | Insert allocation used | Lowest U39 output | Lowest U27 feed |
| --- | --- | --- | ---: | ---: | ---: |
| dry | off | off | 25.50 mA | 4.854 V | 4.848 V |
| main | on | off | 64.04 mA | 4.832 V | 4.826 V |
| send_dry | off | on | 48.58 mA | 4.840 V | 4.833 V |
| send | on | on | 87.12 mA | 4.818 V | 4.811 V |

These are electrical combinations. Some may only occur during a transition in firmware. See [all voltage minima and return currents](current.csv). The lowest U39 result leaves **48 mV** above the 4.77 V screen for effects omitted by the model, including ripple and load transients.

At 5.25 V, 0 °C windings, −10% winding resistance and −2% ballast, K1 draws at most 38.54 mA and K3 draws 23.08 mA under the assumed limits. R542, R500 and both 8 kΩ divider paths together take up to 6.80 mA including ±0.2% resistance and 2 µA per sense input. That leaves **18.70 mA within the 25.50 mA** for U39, U27, leakage and other 5 V loads. The earlier [93.26 mA stress case](README.md#load-and-overload) adds the full new 6.14 mA on top of that entire 25.50 mA allowance. It tests what happens if the old loads already filled it. Keep the original limit when checking a unit.

## What could still fail?

- **Hot restart.** The [60 winding trials](hot.csv) recalculate both currents at the worst fixed-load supply point for each relay and grid. The other winding is either equally warm or cold. At 0–85 °C, 0.4%/°C relative to 23 °C, +2% ballast and constant pickup current based on 3.75 V and 2.55 V room pickup, the least predicted margins are 141 mV for K1 and 223 mV for K3. This temperature sweep cannot predict the temperature inside a case. Verify both contact pairs at the actual winding temperatures.
- **K3 heating.** K3 has a 3 V winding. High winding resistance can put nearly 4 V across it. At the cold current limit its dissipation can approach 78 mW against 50 mW nominal. Confirm continuous duty and restart limits for the exact part and temperature with [TE](https://www.farnell.com/datasheets/2239850.pdf). Check [K1](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf), R541, Q1, Q2 and clamp temperatures too. See the [thermal check and probe locations](HEAT.md).
- **Display interference.** With bright LEDs the model puts 139–161 mA through the J5 ground conductor. P.A1.20 sits 5.26–7.64 mV above A.J_AUD1.5. Changing the LED load from 110 to 350 mA shifts this difference by up to **1.68 mV** in the [paired trials](display.csv) at 5.1 V, midpoint regulation, 20 mΩ contacts, 20 mΩ extra path, 290 mΩ fuse, normal boost and the residual assigned to U27. This is a DC ground offset. The 5 mV silent-output criterion applies to the actual audio outputs. On a cleared fixture record both stereo outputs alongside differential measurements of P.A1.20 to A.J_AUD1.5 and P.A1.40 to A.J_BP2.6. Keep the external loads and cables fixed, alternate brightness and check [noise and spurs](../c37/TEST.md#listen-and-measure-for-new-supply-noise) in each relay state. Avoid adding a return path through the instruments. See the [firmware patterns and short-burst test](SCAN.md).

## Reproduce the calculation

The [solver](../c46_dc.py) checks [copper data](copper.json) against the board file hashes and [terminal lists](../c46_ports.py). From the model directory use the [review environment](README.md#reproduce) and run `python3 c46_dc.py --mesh` to re-extract the insert and power board. Omit `--mesh` to use saved matrices. The unchanged panel uses the C21 N matrix. Ground meshes use 8 and 10 cells/mm, other extracted nets 20 and 22. Maximum grid disagreement was 0.469 mV on supply and drive values and 0.011 mV on ground offset, rounded up. Manufacturing variation can be larger.

The [shared return model](../c21_dc.py) joins six ground conductors and a 15 mΩ Seed ground tie. It uses a panel demand of 851.36 mA plus 350 mA LEDs. The [converter model](../c22_dc.py) includes a 26 mA analogue load, 70% boost efficiency and 80% insert regulator efficiency. Fixed losses include 135 mΩ at U15, 41.5 mΩ at the shunt, 50 mV at U39 and 100 mΩ per relay driver. The entry ceiling is checked before the U39 drop.

Each state covers 1,152 combinations of jack voltage (4.845, 5.100, 5.355 V), regulator target (4.927 or 5.170 V), each mated contact (10 or 20 mΩ), extra input resistance (0 or 20 mΩ), insert fuse (100 or 290 mΩ), boost demand (running, 420 or 545 mA), two grids and four placements of the remaining 18.70 mA. Each placement concentrates that entire current at U39, U27, D2 or C500 to stress the copper. Some paths cannot conduct that current in normal operation, particularly D2 with Q2 off. These trials omit switching behaviour, external ground loops and contact motion.

## Record one unit

Only use measurements from a separately cleared fixture. Copy [pads.csv](../c44/pads.csv), [pickup.csv](../c44/pickup.csv), [ranges.csv](../c38/ranges.csv), [screen.csv](../c45/screen.csv) and [operating.csv](operating.csv) into one directory. Preserve headers and filenames. Use the same serial throughout. Attach evidence references with conditions, temperatures, instrument calibration and capture identifiers. Do not substitute calculated values for unavailable measurements or defeat interlocks to force a state.

For the eight operating rows use simultaneous steady averages after the contacts settle. Match the room and hot conditions in the pickup record. Enter the positive reading in the indicated direction and a nonzero absolute uncertainty in the same units. Investigate unexpected polarity before continuing.

| Field | Measurement |
| --- | --- |
| total_mA | Current into A.J_PWR1 pin 1 on the positive 5 V lead. The power board shunt also sees board loads. |
| u39_mV | U39 pin 5 relative to pin 2 |
| k1_mV | K1 pin 1 relative to pin 16 |
| k3_mV | K3 pin 1 relative to pin 8 |
| ballast_mV | R541 pad 1 relative to pad 2 |
| k1_ohm, ballast_ohm | K1 winding and R541 at operating temperature. Use isolated four-wire measurements with power removed and include cooling and drift in the uncertainty. |

The upper non-coil estimate subtracts the smallest credible winding currents from the largest credible total. With mV and Ω, the result is in mA.

```text
upper = total_high − K1_low / winding_high − ballast_drop_low / ballast_high
```

The checker flags a negative lower bound, an upper bound below 6 mA or above 25.5 mA, total above 95 mA and U39 outside 4.77–5.25 V. It compares energised windings with measured pickup including uncertainty. Inactive K1 and K3 must be below 250 and 300 mV respectively for this screen. These are diagnostic thresholds at elevated temperature. The 4 V K3 ceiling is also a diagnostic limit. None proves release, safe continuous drive or actual contact position.

```sh
python3 c46/bench.py --test
python3 c46/bench.py --unit /path/to/one-serial
```

Exit 0 means the static checks passed, 1 indicates flags and 2 indicates a record error or failed prerequisite. Retain the [waveform, contact timing, fault, thermal and audio tests](README.md#bench-evidence-still-needed) even after a clean result.
