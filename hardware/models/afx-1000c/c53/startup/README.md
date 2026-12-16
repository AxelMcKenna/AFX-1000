# C53 Home · Can the controller stall startup?

**Keep the existing protection settings and hold fabrication.** The controller can exhaust the current available at low voltage in the model. Whether this happens on the real unit depends on two unknowns, the current available from W.U1 during startup and the current the Seed3 actually draws below its operating voltage. Changing W.R43 or delaying U4 cannot resolve a stall before 1.9 V. Both [C53](../README.md) and [C53 Home 129k](../precision/README.md) share this part of the circuit.

![Simulated time to the first 1.90 V crossing for two ramp speeds and four assumed load curves](timing.svg)

[Current-limit decision](LIMITS.md) · [Compare three ways to delay the processor supply](stage/README.md) · [Results by load](summary.csv) · [192 transient runs](trials.csv) · [72 steady cases](static.csv) · [Checks](checks.json) · [Trace reader](trace.py)

## What changed in the calculation

The [first cold-start study](../../c52/startup/README.md) placed every load on one ideal node. At a 900.943 mA current ceiling and a linear load reaching 901.36 mA at 1.9 V, that node stalls at 1.8991 V. The arithmetic is reproducible. The voltages at the actual loads differ.

The [new network](network.py) models the Seed at P.A1.39, LED driver at P.U1.16, W logic at U3.14 and reservoir at P.C26.1. All have local returns. U1 sees its output at W.U1.6 relative to W.U1.8. P.J4.1 supplies the Seed and P.J4.3 supplies the LED driver and C26. Both grounds and the four paths back through the insert share current. The model uses two copper grids, 170 mm 22 AWG J4 wires and 0, 10 or 20 mΩ per mated contact. Even the zero-contact case includes wires, terminations and copper.

With the same 1.9 V load curve and 0.15 mA added to local bias, the modeled load at the first 1.9 V boundary falls to **867–877 mA**. There is 24–34 mA left to charge the capacitors. This depends on a rising load curve. Never rely on contact resistance to make the unit start. A regulated input can draw more current as voltage falls.

| Local voltages at which full load is reached | At 40% current availability | At 60% |
| --- | --- | --- |
| All at 1.7 V | Demand exceeds supply by 0.57 mA. STAR5 settles near 1.75–1.78 V. | Crosses |
| Seed at 1.7 V, others at 1.9 V | Only about 0.05–0.17 mA left at the boundary. Crosses after 72–109 ms. | Crosses |
| All at 1.9 V | Crosses within 24.58 ms. | Crosses |
| All at 3.3 V | Crosses within 24.49 ms. | Crosses |

All times start when W.U1 begins to raise STAR5. With the earlier 42.02 ms switch and enable allowance, 67.98 ms remain to reach 4.356 V on REG5 by 110 ms from RUN. Even an instantaneous regulator cannot meet this screen when the **first 1.9 V** takes longer. In the late case, the nominal 5.1 V pass-element energy integral reaches 319 mJ before the crossing. That warrants thermal review. It does not predict junction temperature. A crossing within the window still requires the rest of startup to succeed.

## Why leave W.R15 at 1.30 kΩ?

The [TPS25947 data sheet](https://www.ti.com/lit/ds/symlink/tps25947.pdf) lists 1.9 V as the typical foldback exit in §6.5. The current during foldback is lower than the set limit. The 40% and 60% factors are sensitivity cases. Neither is a guaranteed lower bound. Using 2.0 V instead of 1.9 V in the steady calculation also stalls the original 1.9 V load curve at 40%.

The [resistor comparison](LIMITS.md) adds 144 runs. At the highest trip setting covered by the adapter test’s lower acceptance edge, the early full-load case still misses the 67.98 ms screen. The 851.36 mA controller figure includes historical peripheral allowances. It has not been measured at low voltage. The trace reader reports time-weighted branch currents over a possible plateau in `plateau_mean`.

Under the same provisional ±12% current and ±0.2% resistance assumptions, reducing R15 to 1.27 kΩ would raise the 40% ceiling from 901 to 922 mA. It would also raise the high trip estimate from 2.878 to 2.946 A, above the [adapter test's](../../c48/SUPPLY.md) 2.92 A step. It would leave little margin on a 3 A supply and require revisiting fault energy. Leave R15 unchanged pending measurements. If controller demand proves excessive before the eFuse exits foldback, investigate sequencing the Seed feed while checking backfeed through the controller and audio pins. Firmware cannot manage that load before boot.

## Capture evidence on a qualified prototype

Use the [existing differential probe guidance](../../c49/COLD.md#where-to-sense-the-rails). Preserve raw traces even if a start is interrupted. Avoid adding significant series resistance. Derive each channel at its stated reference and account for fixture drops. The early trace format is separate from the full cold-start test.

```csv
time_us,star5_mV,seed_mV,reg5_mV,u1_out_mA,j4_1_mA,j4_3_mA
```

- Reference time to the physical RUN edge and include at least 1 ms of pretrigger samples. Keep synchronized gaps within 5 µs including clock error. Use discharged rails. Measure STAR5 from W.U1.6 to W.U1.8, Seed VIN from P.A1.39 to P.A1.40 and REG5 at W.U4 output relative to its local ground.
- Use output current from W.U1 and outgoing currents on both J4 positive leads. Adapter input current includes upstream loads. The residual includes local loads and capacitor charging. Do not infer the Seed's internal load directly from the feed current during slew.
- Run `python3 c53/startup/trace.py --trace run.csv --error 5 2 50 2` from the model directory. Replace the four example uncertainties in mV, mA, clock ppm and trigger µs. The reader brackets the first sampled crossing. A missing upper time means the capture never established it. A final interval of at least 10 ms within a 20 mV band including uncertainty flags a possible plateau. Confirm against the supply and measured current. A short record cannot prove a stall.
- Exit code 0 means the early reader raised no flags. Code 1 requires review and 2 indicates invalid input. Run the full [C49 cold check](../../c49/COLD.md) separately. Verify actual switch timing, reference settling, U18 shutdown, source droop, protection, temperature and repeated restarts before release.

## Reproduce

From the model directory with the repository root on PYTHONPATH, run `python3 verify_c53_startup.py --mesh --spice` with KiCad 9, NumPy 2 and ngspice 44.2. Omit both options to verify recorded results. Use `python3 c53/startup/trace.py` to run synthetic reader tests.

- The [fixture](ramp.py) limits current to a fraction of the provisional 2.252 A floor. An ideal ramp feeds a 10 mΩ tracking element with no reverse conduction. The ceiling remains fixed until observation ends. Only the first crossing is studied. The model excludes switching, thermal shutdown, controller resets, boost, U4 operation and actual foldback transitions.
- Each load rises linearly with its local voltage up to its assigned allocation, then holds. Use 851.36 mA Seed, 30 mA display and 20.15 mA local. Seed3 VIN is specified for 4–17 V. The [Seed3 sheet, figure 1.0](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf) shows 10.1 µF behind the input diode. This fixture moves that capacitance to VIN for sensitivity. The diode and subthreshold current remain uncharacterized.
- Fast uses 5.355 V per 10 ms and 12.12, 28.8, 31.32 and 564 µF respectively at the four loads, with 20 mΩ bulk ESR. Slow uses 4.55 V per 58.46 ms and 10.1, 12, 20 and 376 µF with 56 mΩ ESR. Both stop the command at 2.50 V. Timing differences include both capacitance and slope changes.
- Each condition uses two maximum step sizes, 2 and 0.5 µs or 5 and 2 µs for the extended 160 ms runs. The largest crossing shift was 0.029 µs. Maximum per-port charge residual was under 0.006 µC. A time of −1 means no crossing observed. The energy column integrates positive pass current times the assumed 5.1 V input less STAR5 up to the crossing or observation end. Stalled cases have truncated energy. No hardware measurements are represented.
