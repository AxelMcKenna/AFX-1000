# C53 Home · Choosing the input current limit

**Keep W.R15 at 1.30 kΩ for review.** A lower resistance raises the current available to start the controller. It also raises the maximum current allowed by the input protection. In the difficult cold-start case, the strongest setting covered by the existing adapter test still missed the deadline. The 1.29 kΩ alternative worked in one model but failed with a small change in the assumed current. No hardware has been qualified.

[Six comparisons](limits.csv) · [144 ngspice runs](limits-trials.csv) · [Calculation](limits.py) · [Cold-start measurements](README.md#capture-evidence-on-a-qualified-prototype)

## Which current is real?

The [earlier budget](../../c08/README.md) reserved 500 mA for the Seed and 350 mA for peripherals. The [shared load model](../../c21/README.md) carried these allowances together. The resulting 851.36 mA in the harness study represents a demand assigned to the Seed feed. It is **not a measurement of a Seed3 at 1.7 V**. The other allocations here are 30 mA for a dark display and 20.15 mA for local circuits.

- The [Seed3 data sheet](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf) specifies VIN from 4 to 17 V. The 500 mA USB setting on page 10 gives no current limit for startup on VIN. The controller also supplies the panel and parts of the insert through its 3.3 V outputs.
- The [LP5866 data sheet](https://www.ti.com/lit/ds/symlink/lp5866.pdf) §6.5 specifies its supply from 2.7 V. Its 10 µA standby and 6 mA active limits have defined supply, enable and register conditions. Neither bounds the current on the display lead at 1.7 V. This lead also charges the reservoir capacitor.
- The [TPS25947 data sheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) §§6.5 and 7.3.5 describes reduced current during startup and a typical 1.90 V exit. The 40% and 39.7% values below are sensitivity tests. No minimum available current at those voltages has been established.

## What can one resistor fix?

The [adapter trace checker](../../c48/adapter.py) accepts 2.880–2.960 A including uncertainty on the highest plateau. A passing 2.920 A nominal test therefore establishes as little as 2.880 A over that interval. This is a comparison with the existing short test. It does not describe a continuous rating, the adapter's actual peak capability or the duration of a stalled start. Even this comparison gives the entire 2.880 A to the eFuse and makes no deduction for upstream current.

With R in ohms, the existing provisional ±12% threshold and ±0.2% installed resistance assumptions give the following limits.

| Condition | Calculation | Consequence |
| --- | --- | --- |
| Highest trip at most 2.880 A | 3334 × 1.12 / (R × 0.998) ≤ 2.880 | R ≥ 1299.15386 Ω |
| Low-corner current at 40% exceeds 901.51 mA | 3334 × 0.88 × 0.40 / (R × 1.002) > 0.90151 | R < 1299.18198 Ω |

These are nominal values after allowing for variation in the calculation. Even at the favourable end of that narrow interval, the current left after the loads reach their ceilings is only **19.5 µA**. That cannot finish charging the modeled network on time. Hand-selecting parts to that interval is unwarranted.

## What the transient model predicts

Each load reaches its assigned current at 1.7 V measured locally and holds it thereafter. The test allows 67.98 ms after the switch and enable allowance. It ends at the first 1.90 V crossing or the deadline. The remaining supply startup still has to fit into that same time.

| W.R15 and assumption | High trip | Spare current at full demand | Latest 1.90 V crossing |
| --- | ---: | ---: | ---: |
| 1.30 kΩ fitted, 40% | 2.878 A | −0.57 mA | Missed |
| 1299.154 Ω theoretical edge, 40% | 2.880 A | +0.020 mA | Missed |
| 1.29 kΩ, 40% | 2.9004 A | +6.42 mA | 32.89 ms |
| 1.29 kΩ, 39.7% | 2.9004 A | −0.39 mA | Missed |
| 1.30 kΩ, 40%, Seed feed reduced to 500 mA | 2.878 A | +350.79 mA | 24.49 ms |
| 1.30 kΩ, 40%, display load reduced to 6 mA | 2.878 A | +23.43 mA | 25.31 ms |

The last two cases change only one load at a time and retain the capacitor banks. They show why it is worth measuring each branch before considering a redesign. They do not authorize reducing the load budget. The temporary 1.29 kΩ model exceeds the adapter test's lower edge by 20.4 mA. A change would require reviewing the source, current monitor scale, fault energy and thermal limits together.

## How to interpret a stalled capture

Use the [trace reader](trace.py) on a synchronized capture from an independently reviewed fixture. Its `plateau_mean` field is populated only when STAR5 never confirms 1.90 V and the last interval of at least 10 ms stays below that voltage inside a 20 mV band including uncertainty. The averages use the sample intervals and linear interpolation. A common clock scale cancels in the mean. Absolute probe errors remain, including three current errors for the residual.

Compare W.U1 output with J4.1 and J4.3 over the same window. J4.1 includes the Seed and attached loads. J4.3 includes display storage. The residual includes local storage and bias. These are branch currents, not separate IC measurements. At ±2 mA per probe the residual uncertainty alone reaches ±6 mA. A 0.57 mA difference cannot resolve the cause of a stall with that setup. Check the actual ramp, source droop and charging before attributing a plateau to protection. Preserve the raw capture for thermal and restart review.

## Reproduce

From the model directory with the repository root on PYTHONPATH, run `python3 -m c53.startup.limits --spice`. The complete `python3 verify_c53_startup.py --spice` also repeats the original 192 runs. Both accept recorded data when `--spice` is omitted. Each new condition covers two copper grids, three contact resistances, two slew and capacitor combinations and maximum steps of 2 and 1 µs. The largest time shift among paired crossings was 0.004 µs. The maximum charge residual was 0.002537 µC. In the CSV, −1 means no crossing within the window. The reported voltage is the first sample at or above the threshold, or the final sample on a miss. Loss is integrated at an assumed 5.1 V input only through that sample.
