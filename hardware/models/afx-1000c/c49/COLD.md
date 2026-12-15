# C49 · Cold start with a rising converter input

**Engineering hold.** The converter can start while its input is well below 4.45 V. The earlier [fixed-voltage ramp examples](startup.csv) are useful at their stated operating point, but cannot establish a reliable cold start. Keep the existing current limit and controller brightness. No board waveforms have been measured.

The [startup alternatives](sequence/README.md) compare delaying the converter, the insert or both. The supervisor option needs an independent check for fast REG5 ramps and retained charge before a board change.

## Which supply starts first

W.U1 slews STAR5. W.R16 and C17 filter it for W.U4 VANA. The nominal RC time constant is 10 µs. R30 pulls REG_EN up to VANA unless W.U11 sinks it on KILL. W.U7 READY delays W.U2 on the 24 V branch. **READY does not delay W.U4.** W.U15 derives its own enable from REG5.

The [TPS63000 data sheet](https://www.ti.com/lit/ds/symlink/tps63000.pdf) lists 1.9 V minimum startup input. This is a modelling point, not a guaranteed rising threshold. Section 7.4.1 describes a changing current limit as REG5 rises. [TPS259474L §7.3.5](https://www.ti.com/lit/ds/symlink/tps25947.pdf) describes immediate active current limiting during startup and foldback at low output. The post-start breaker model cannot predict either. A calculated demand beyond the 2.252 A reference means the assumed slopes may be unsustainable. It does not predict delivered current or a trip.

## What to test first

For STAR5 rising to 5.355 V in 21 ms and REG5 rising to 5.17 V in 1 ms, the early-start example has just **2.155 V at W.U4** at the end of that first millisecond. With 108 µF, 80% efficiency and W.U15 already limiting at 305 mA, those slopes would require **3.650 A** including the other loads. Delaying W.U15 by 1 ms still requires 2.735 A for the other loads and REG5 bank at that instant. The converter itself may limit first. Capture its actual input voltage and charge timing together.

| Assumed REG5 rise | Above reference with 1.90 V initial input | Above reference with 4.45 V initial input |
| --- | ---: | ---: |
| 1 ms | 144 / 216 | 10 / 216 |
| 2 ms | 84 / 216 | 0 / 216 |
| 5 ms | 0 / 216 | 0 / 216 |
| 10 ms | 0 / 216 | 0 / 216 |

These are sensitivity cases. The later start is an alternative assumption without a delay circuit fitted. The fractions are not probabilities. Slower rises reduce peak demand and can increase pass-device heating. Check both extremes before changing the slew capacitor or enable wiring.

[Worst case in each group](cold-demand.csv) · [Calculated checks](checks.json) · [Offline trace check](cold.py)

Each group varies STAR5 target (4.55 or 5.355 V), STAR5 duration (10, 21 or 58.46 ms), W.U15 delay (0, 1 or 3 ms after REG5 passes 2.45 V) and switch limit (230 or 305 mA). Bank values are 50 and 108 µF and assumed efficiencies are 70%, 80% and 90%. The [TPS2553-1 timing test](https://www.ti.com/lit/ds/symlink/tps2553.pdf) uses much less capacitance. Its turn-on time cannot be assumed here.

- Hold 851.36 mA for the controller, 30 mA for the dark display and 20 mA for bias throughout the ramp. Charge 624.12 µF at the STAR5 slope. The real controller load may be much lower early in startup.
- Count REG5 bank current only while REG5 rises. After W.U15 starts, assume 25.53 mA load plus charging of 65.12 µF including C35. Follow the switch limit until stored voltage catches up, then follow the remaining REG5 slope. Check total charge against both banks and the load.
- Convert REG5 output power to input current at the instantaneous local input voltage and assumed efficiency. Each interval has constant output current and a monotonic voltage ratio. Evaluate both sides of every change in slope or current, including the end of STAR5 charging.
- The imposed trajectories omit regulator feedback, current-limit dynamics, contact losses, adapter response, thermal shutdown and partial charge. The current comparison conservatively includes upstream bias. The check applies to a cold start with the relays released. Retain the independent [insert recharge](README.md#check-repeated-recharge), [adapter](../c48/SUPPLY.md) and [loss tests](../c48/LOSS.md).

## Where to sense the rails

[Top view and pad coordinates](cold-probes.svg) · [DC pad pairs](probe-offsets.csv) · [Terminal matrices](probe-copper.json)

Use the component-side view of W. The fitted switch and connector can cover their pads. Match pin numbers on the reverse side and check continuity with power removed. Identify each local return separately. The coordinates give pad centres. Check fixture clearance separately. Check available solder fillets, insulation, lead strain and probe clearance on the actual assembly. Attach leads unpowered. Avoid the two 0.30 mm wide central lands beneath U1.

C2 and C4 approximate the input and output of U1. C12 and C14 approximate the input and output of U4. **C4 and C12 share a net but must be captured separately.** Refer measurements back to the indicated chip pins. Include the return-path difference even when subtracting two channels. A shared earth clip can bypass part of the return.

The table gives the modelled DC resistance between each accessible land and the reference pin, with one ampere forced between them. For example, the C2.1 to U1.5 pair gives 9.11–9.55 mΩ on two grids. Forcing 2.25 A between those points would give 20.5–21.5 mV before accounting for the return. The current through C2 is different in operation. **Do not subtract this example from a trace.** For an actual injection pattern use the terminal matrices or measure the transfer. Include all simultaneous return currents.

The 50 °C model uses 30 µm copper, 20 µm barrel plating and idealised lands. Each mesh omits its first port from the matrix as the zero reference. The two resolutions test sensitivity to discretisation. They cannot bound fabrication variation, contact resistance, loop inductance or switching pickup.

### Why current needs a separate check

W.J1 includes input charging and upstream loads. W.R15 sets the U1 current limit as well as developing its monitor voltage. Keep it clear during the rail test. [TI TPS25947 §§6.5, 7.3.6 and layout guidance](https://www.ti.com/lit/ds/symlink/tps25947.pdf) recommends less than 50 pF total parasitic capacitance at ILM. A 10 MΩ input alone reduces the effective 1.30 kΩ resistance by 0.013%. Check capacitance, bias and noise separately.

Equation 9 gives 236.6 mV/A nominally. Combining 165–200 µA/A with the ±0.2% resistor allowance gives 214.071–260.520 mV/A. Even that illustrative range turns 500 mV into 1.919–2.336 A, spanning the provisional 2.252 A comparison. TI specifies those gains for 0.5–5.5 A below the limit, with default 12 V and 549 Ω test conditions. They do not establish accuracy here during startup or limiting.

Only use the full format with a separately calibrated, signed U1 output measurement. Demonstrate bandwidth, loading, alignment, low-current response and behaviour through limiting against an independent reference. Record how any added current path affects startup. A nominal conversion of ILM or substitution of adapter current cannot qualify this trace.

## Read a trace from a separately cleared fixture

Start with the adapter settled, RUN off for at least 2.5 s and all four downstream voltages below 200 mV. Confirm actual discharge independently. Capture from at least 1 ms before RUN through 135 ms after it, including timing error. Use a common timebase. Keep full-bandwidth originals. For this offline screen export unaveraged samples at intervals no greater than 5 µs including clock error.

For **timing only**, omit the current column entirely. Use this exact header and run `python3 c49/cold.py --trace rails.csv --voltage-error 5 50 2`. Replace the sample limits with voltage error in mV, clock error in ppm and trigger error in µs. Current and dissipation fields remain null. Even a clean timing trace exits 1 pending current review.

```csv
time_us,protected_mV,star5_mV,vin4_mV,reg5_mV,insert_mV
```

For **timing and current**, use the following header.

```csv
time_us,protected_mV,star5_mV,vin4_mV,reg5_mV,insert_mV,u1_out_mA
```

Zero time on the physical RUN rise. Reference W.U1 pins 5 and 6 relative to pin 8, W.U4 input at pin 5 and output at pin 1 relative to local power ground, and INSERT5 at W.J3.1 relative to W.J3.2. For the full format measure signed total current leaving W.U1.6, positive into STAR5. A W.J1 reading includes other loads. Use isolated differential sensing and account for fixture loading. Retain serial, temperature, trigger definition and calibration with each trace.

Run `python3 c49/cold.py --trace run.csv --error 5 2 50 2` from the model or archive root. Replace the four illustrative errors with conservative absolute limits for each voltage channel in mV, current in mA, clock in ppm and RUN alignment in µs. Include offset, sample skew and intersample excursions. Use the largest voltage uncertainty across channels.

- The first possible REG5 excursion over 200 mV gives an input-voltage observation. It cannot identify the internal switch-on threshold. Confirm VANA, REG_EN, actual slew and U1 start delay separately.
- Require STAR5 to clear 4.50 V, the converter input to clear 4.45 V and REG5 and INSERT5 to clear 4.356 V. The latter two deadlines are 110 ms and 116 ms from RUN. Check for later dips, including a diagnostic 200 mV sag screen. By 130 ms verify REG5 within 4.927–5.170 V and INSERT5 at least 4.77 V. Check actual arm timing and the downstream fuse and local voltages separately.
- The upper limit for REG5 lag uses the sample before STAR5 could first reach 4.50 V, including voltage uncertainty. The end is the stable REG5 crossing at 4.356 V. A plateau near the STAR5 threshold can hide a long delay if both timestamps use the first certain crossing. Review `reg5_lag_upper_us` against 10,000 µs. Negative values indicate REG5 cleared early.
- The checker brackets the 0.50–4.50 V interval on REG5 using the first possible and first certain crossings with clock tolerance. A possible interval under 774 µs (4.00 V of a linear 5.17 V rise in 1 ms) triggers review. This flags a potentially steep ramp without estimating a peak from noisy derivatives. Check the complete waveform for faster segments, including the final charge and U15 turn-on. The interval alone cannot qualify sequencing.
- The energy estimate sums the upper endpoint envelope of positive U1 voltage drop times forward current through 130 ms, widening for measurement errors. It excludes switching losses, reverse flow and internal consumption. Compare raw power, duration, repetition and temperature to the part’s safe operating area. No energy value alone qualifies the device.
- Exit 0 indicates no sampled flags, 1 requires investigation and 2 means the record is unusable or the rise never completed. Preserve a failed start as evidence. Check actual foldback, induced resets, the entire boost startup and charged restarts separately.
