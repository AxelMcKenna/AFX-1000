# AFX-1000C · C29 power and build guide

**Hold fabrication and powered use.** C29 adds a latching current limiter to the stereo insert feed. **Some faults can still dissipate watts indefinitely.** All results below come from calculations or simulation. The [release record](TEST.md) lists the measurements and reviews needed before an order.

**Unplug the adapter before working on the unit.** SW1 only changes the run command. The protection circuit stays live even with the switch off.

[Assembly map](assembly.html) · [Wiring checklist](wiring.html) · [Boost probes](probes.svg) · [Protection probes](protection.svg) · [Orders](orders.csv) · [Assembly quote request](service.md) · [Quote sheet](quote.csv) · [Checks](checks.json)

## Matched set

| Assembly | Files | Assembly notes |
| --- | --- | --- |
| W · C29 supply | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Parts](power/bom.csv) | 94 × 58 mm, two layers, FR-4 1.6 mm, 1 oz copper. Request shop assembly of all [91 front placements](service.csv) and inspection of the hidden U1 and U4 joints. Fit A1, C7, C8, J3, J24, SW1 and direct J4 wires after inspection. |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory parts](../c21/controller/assembly-bom.csv) · [Positions](../c21/controller/positions.csv) | 163 factory placements including both sensors. Keep four removable XH plugs at the lid. |
| A · C19 stereo | [PCB](../c19/audio/insert.kicad_pcb) · [Parts](../c19/audio/bom.csv) | All 134 parts including screened 1206L075/16WR at A.F1. Use Seed3 65 MB and [C15 timing](../c15/firmware/Timing.h). |
| Case and harness | [C20 tray](../c20/README.md) · [C21 leads](../c21/README.md) · [Pin list](wires.csv) | Same switch, swing lever, mounting holes and 21 connections. W.J3 pin 1 is INSERT5. Keep it isolated from REG5 and STAR5. Leave W.J24 cavity 2 empty. |

## Why the connector changed

A 10 Ω path across a 5 V feed can draw 500 mA and heat the fault site at 2.5 W. The existing 750 mA resettable fuse may remain closed while the supply looks healthy. U15 limits the branch independently of the computer, even before the voltage monitor arms.

**Keep U2 and U15 separate.** Both are SOT-23-6. U2 is TPS2553DBVR with continuous limiting for the boost converter. U15 is [TPS2553DBVR-1](https://www.ti.com/lit/ds/symlink/tps2553.pdf) with latch-off. W.J3 moved 4.3 mm towards the lower edge with its pin order unchanged. The shop fits three additional parts, U15, R38 and C35. The case, four removable lid plugs, 21 leads, seven owner installations on W, stereo insert and firmware stay the same.

| Path | What it does |
| --- | --- |
| U4 → REG5 → U15 pins 1 and 3 | C16 bypasses the switch input. R22 monitors the regulator even with the branch open. |
| U15 pin 6 → INSERT5 → J3.1 → A.F1 | C35 is the local 100 nF bypass. A.C500 remains across the harness. R24 senses the connector after the switch. |
| U15 pin 5 → R38 → ground | 64.9 kΩ, 0.1% initial and 0.2% total. Do not fit the 60.4 kΩ value from the first simulation. |
| U15 pin 4 | Intentionally open. U15 acts locally. The upstream latch depends on the output falling below the armed threshold or a separate event such as loss of READY. |

### Limits of the cutoff

[TI equations 1 and 3](https://www.ti.com/lit/ds/symlink/tps2553.pdf) give 362.9–455.7 mA at the resistor limits. The [branch check](checks.json) uses 362–456 mA and 135 mΩ maximum on-resistance. The 3–11 ms overcurrent filter can ignore shorter events. At 456 mA and 5.5 V, 11 ms corresponds to 27.6 mJ, plus up to 1.89 mJ in 125 µF at 5.5 V. Neither figure includes the initial spike, cable energy, reverse flow, backfeed or repeated attempts. Do not apply these results to faults on REG5 before U15.

With 4.927–5.170 V on REG5, up to 10 mV additional input loss and a purely resistive load at J3, the calculated transition lies around 10.65–14.28 Ω. Cable and fuse resistance count towards that load for a remote fault. A resistance above that range can remain powered. A 15 Ω load at 5 V dissipates 1.67 W. Even a legitimate 300 mA load can look identical to a fault. Check temperatures, containment and wiring protection independently. At the upper current threshold a sustained branch load can approach 2.36 W before the switch trips.

**Startup is conditional.** Keep the coils off and verify ≤125 mA of other insert load during charging, with ≤125 µF effective downstream capacitance including A.C500. This new target needs a measurement. It preserves the 300 mA operating allocation. At 362 mA with 30 µA for the sense network, charging to 5.17 V takes 2.73 ms under a constant current assumption. Only 273 µs remains against the shortest filter. TI's turn-on test uses 1 µF. Actual ramps, partial starts, inrush and reverse current must be measured. Allowing another 3 ms to turn on plus this charge time leaves 14.65 ms of the calculated startup reserve. No credit for this timing in a safety decision.

### Startup and reset retained from C28

Investigate shutdowns before attempting a restart. Allow at least 2.5 s off with the adapter stable before a deliberate start. This is a test condition pending validation. A valid fall of READY after startup requests a full shutdown, so a brownout may interrupt playback and require a manual restart. Complete adapter collapse can erase the fault memory.

### Independent startup timing

[U14 TLV803EA29DCKR](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) monitors a filtered copy of RUN. R34 is 6.81 kΩ, C34 is 10 µF nominal and R35 is a 68.1 kΩ pull-up to the same filtered node. U14 keeps DEADLINE low through its startup delay. When it releases, U13 drives ARM_N low and sets the second half of U8. The low-voltage comparator can then stop a persistent short even if READY never arrives.

The [64 timing cases](checks.json) assume 5–12 µF effective, 1.5% resistor variation, 4.50–5.50 V on PROTECTED, 2 µA monitor supply current, 6.5 µA output-node leakage and 0.1 V initial filter uncertainty. The 130–270 ms delay specification has defined test conditions including overdrive, pull-up and load. Check it with this slower ramp and the actual pull-up. The late screen includes charging to 10% overdrive, threshold accuracy, hysteresis and time to reach the Schmitt input threshold. The early screen takes no credit for filter delay.

| Timing budget | Milliseconds from RUN unless noted |
| --- | ---: |
| U8 channel 1 reset release | 1.09–5.06 |
| Main enable threshold | 8.91–33.16 |
| Slow main supply ramp allowance, duration | 58.46 |
| Additional U1 start delay and regulator settling, duration | 8 + 10 |
| Stress estimate for regulator clearance | 109.62 |
| Calculated UV arming interval | 130–438.79 |
| Reserve before U15 turn-on and charging | **20.38** |

The slow-ramp estimate uses 8.61 nF on DVDT, a 5.5 V swing and a 0.81 µA charging-current proxy. TI equation 4 gives a nominal ramp of about 21 ms at 5.1 V with 8.2 nF. The conversion from charging current to slew and the 8 and 10 ms allowances all need confirmation. A short confined to startup can clear before arming. Check component energy and temperature through the entire interval.

### Switch taps and an independent pin check

R37 senses STAR5 at U8 pin 13. Once armed, the second latch now holds while STAR5 is valid even when the switch resets U14. Its calculated high margin is 0.583 V with 2 µA total sense leakage. The first latch still uses RESET_N. Verify precharged rails, partial collapses, simultaneous asynchronous inputs and restart after an actual loss of STAR5.

The [U13 datasheet](https://www.ti.com/lit/ds/symlink/sn74lvc2g14.pdf) SCES200P Table 4-1 interchanges the descriptions of pins 2 and 3. Figure 4-1, the pin names and [TI’s package-specific IBIS file](https://www.ti.com/lit/zip/scem252) agree. The **DCK** package uses pin 2 for ground and pin 3 for input 2A. All six pins were compared with the model and the PCB. The file hash is recorded in [checks.json](checks.json). To repeat the check, extract sn74lvc2g14.ibs from SCEM252 and pass its path to `python3 c28_timing.py` from the model directory.

### Main enable

R4 is now 150 kΩ and R36 is 365 kΩ in series between ON and MAIN_EN. U12 discharges C1 on the ON side. The 256-case calculation gives 2.91–4.22 V at steady enable and at most 0.271 V at rest. Verify the assumed ±4.5 µA total ON leakage including ±0.2 µA on MAIN_EN. The off-state current of an unpowered U12 cannot establish leakage when it is powered and released. The pin settling allowance is 52 µs at 20 pF. Check contamination and probe loading, as well as shutdown current and noise immunity.

## What happens if the insert regulator fails

An open R17 can send [U4](https://www.ti.com/lit/ds/symlink/tps63000.pdf) above its set point. A short can also draw too little current to trip A.F1. U4 limits current under a short, with about 400 mA at zero output and no shutdown timer. Firmware cannot protect an unpowered processor in either event.

1. [U9](https://www.ti.com/lit/ds/symlink/tlv9022.pdf) checks REG5 for overvoltage separately from the regulator feedback. Its open-drain outputs share BAD_N. R22/R23 and the [2.5 V reference](https://www.ti.com/lit/ds/symlink/ref34.pdf) check overvoltage. The second comparator checks for a low INSERT5 output after UV_ARM rises. R26 holds its input positive during startup.
2. BAD_N sets the shutdown latch asynchronously. READY_N can independently clock it high. U8 uses both Q outputs and leaves both complementary outputs open. When asynchronous set and clear overlap, Q is high. Near-simultaneous release is indeterminate and requires a hardware test.
3. KILL makes U11 pull REG_EN low and U12 discharge the main enable capacitor through R31. Both [outputs](https://www.ti.com/lit/ds/symlink/sn74lvc1g06.pdf) are open drain. The local path must stop switching much faster than the main path. The latch runs from PROTECTED upstream of U1 so it can hold through loss of STAR5 if the input remains valid. A manual off command clears the memory after the set conditions clear. Loss of the adapter or input foldback can also clear it.

### Voltage and time budgets

| Engineering screen | Calculated value |
| --- | ---: |
| Normal REG5 regulation, before transient errors | 4.927–5.170 V |
| Overvoltage threshold, 32 combinations | 5.250–5.331 V |
| Armed undervoltage threshold, 1,024 combinations | 3.160–4.356 V |
| Reset release with step at RUN and discharged capacitors | 1.09–5.06 ms |
| Main enable with settled off-state leakage | 8.91–33.16 ms |
| Discharge ON to 0.74 V after U12 starts sinking | ≤904 µs |

The [corner calculations](checks.json) assume 4.50–5.50 V upstream, 0.25% total reference error, 0.2% total for R22/R23, 1.5% for other window resistors, 100 nA per sense input and 7 mV combined comparator, ground and noise error. Verify these allowances with the selected grades, layout, real switching noise and temperature. The low threshold detects deep collapse. An overload holding the voltage above it can still heat a connector.

**The decisive test is actual shutdown speed.** At the worst high threshold, allow another 20 mV at the comparator input before starting the time budget. This corresponds to 5.373 V on REG5. Assume up to 2.5 A for another 1 µs, then transfer the energy of a 2.64 µH inductor into the local bank once and allow 15 mV more for ringing. C14–16 and C25–30 total 90 µF nominal. Require at least 50 µF effective after DC bias, temperature and ageing. The distant insert reservoir earns no credit.

| Effective local bank | Delay to stop charging | Estimated peak | 5.50 V screen |
| --- | ---: | ---: | --- |
| 50 µF | 1 µs | 5.468 V | 32 mV remaining |
| 50 µF | 2 µs | 5.518 V | Fails |
| 30 µF | 1 µs | 5.521 V | Fails |

These are engineering assumptions. The comparator's typical 100 ns figure at 100 mV overdrive cannot guarantee the path at 20 mV. Include sensing, propagation, gate discharge and converter response. Check every downstream rating separately. The 5.25 V normal limit at the insert still applies during operation.

### Behavioural fault simulations

The [ngspice records](transient.csv) contain 288 behavioural trials. Of these, 184 required shutdown and 56 required a healthy start or restart. All 240 met the modelled expectation, including four repeated tap cases. The other 48 compare resistor settings and explore limits.

| Case | Model result |
| --- | --- |
| Healthy start, 2.5 s off/on, delayed U4 start | 48 of 48 recovered |
| 125 mA startup load and 125 µF | 8 of 8 started. Longest modelled continuous limit was 2.626 ms rounded up. |
| Feedback loss at startup or during operation | 32 of 32 latched |
| Cold short with normal or missing READY | 32 of 32 latched |
| Running short with or without a 10 ms switch tap | 32 of 32 latched |
| Downstream interruption or repeated READY loss | 32 of 32 latched |
| Additional 10, 15, 20, 25, 30 and 40 ms switch taps | 24 of 24 latched |
| 8 Ω and 10 Ω, at startup and in operation | 32 of 32 latched with 64.9 kΩ. The 60.4 kΩ control missed 8 of 16 at 10 Ω. |
| 15 Ω as the entire load | 4 of 8 cold starts tripped during charging. **0 of 8 running faults tripped.** |
| Increase startup load to 158 mA or capacitance to 220 µF | **4 of 8 false trips in each sweep.** |

The base matrix combines 4.55/5.45 V upstream, 50/108 µF locally, 180/420 ms READY delays and early/late U14 timing. The early and late cases also pair low and high U15 current and delay respectively. The additional branch tests hold READY delay at 420 ms. Cold fault shutdown at the main latch occurred at 158–372 ms from simulation start with RUN at 1 ms. The highest simulated REG5 was 5.399 V before residual inductor energy and ringing. Use the independent peak calculation above.

The model approximates U4 with a 2.5 A limited source and switch-off tail. U15 is a forward current clamp with ideal timed latch, 135 mΩ path and assumed supply thresholds. The 125 µF load is lumped at J3. The 8, 10 and 15 Ω cases replace the load. Running resistance appears for 40 ms. The model omits the harness dynamics, actual switch turn-on and discharge, heat, reverse paths, contact bounce, real foldback and flip-flop races. Verify partial supply and backfeed conditions independently.

## Boost protection retained from C25

1. [U7 TPS3808G01](https://www.ti.com/lit/ds/symlink/tps3808.pdf) holds READY low until STAR5 recovers and the reset delay expires. R14 and R21 set a nominal 4.176 V falling threshold. Allow 4.073–4.407 V across both edges with ±2% threshold error, up to 3% hysteresis, ±0.2% resistors and ±50 nA total sense leakage. R13 selects the 180–420 ms delay. Check the rail reaches 4.50 V within 50 ms of crossing before relying on this sequence.
2. When U3 asserts BOOST_EN, [U5 LTC6994-1](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf) starts a single delay. R19/R20 give DIV code 6, with a calculated ratio of 0.3974–0.4129. R10 sets 681.57 ms nominal. The design screen allows ±3% timer error, ±1.5% resistor variation and an additional ±1% combined allowance for jitter, leakage and other board effects. Verify the last allowance on hardware.
3. [U6 SN74LVC1G97](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf) holds CLEAR_N high until ARMED rises. It then passes FAULT_N to the U3 latch. A low disables U2. As BOOST_EN falls the timer resets, while U3 holds the branch off until READY drops. FAULT_N cannot extend the startup time.

### Timing evidence

| Screen | Result |
| --- | ---: |
| Last simulated limiting sample from ramp start, [192 normal cases](startup.csv) at 1.308 W | 156.25 ms |
| Same, [192 stress cases](reduced.csv) at 0.999 W | 526.25 ms |
| With 50 ms command lag, 11 ms flag release and 1 ms numerical reserve | 588.25 ms |
| Calculated arming window from BOOST_EN | 644.70–719.68 ms |
| Remaining startup reserve | **56.45 ms** |
| Held from enable, to EN low including 1 ms logic allowance | ≤720.68 ms |
| Sustained overload after arming, including 11 ms reporting | ≤12 ms |

The model uses a power-limited source. Its longest total time at the reduced limit was 257.30 ms. Counting the time to the **last** limiting sample also captures late pulses on a slow ramp. The [module](https://www.pololu.com/product/5588) can stall under current limiting. The results require the real converter to start within the allowances, the complete pre-ramp delay to stay inside 125–630 ms and the [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) to report faults. The actual protection response includes current decay after disable.

The [36 logic simulations](logic.csv) schedule READY and timer edges, including both arming extremes. All 30 cases with an overlapping fault latched off through release. The other six were clean or had a single pulse contained in the startup window. The gate delays are illustrative. A forced READY reset enabled a fresh start in **all 36**. That test isolates the boost logic. C29 adds the separate upstream latch to inhibit the retry. Verify both circuits together including partial supplies.

**Remaining risks.** Current limiting continues throughout the startup window. The latch misses faults confined to this window and any pulses that U2 never reports. At an assumed 545 mA and 5.5 V, energy to the EN falling edge is about 2.16 J for one held startup fault and 0.036 J for one sustained overload after arming. Neither figure bounds repeated retries, switching peaks, thermal events, stored charge or post-disable current. Keep the hold until those cases are resolved.

## Power and sound

The 5.1 V sealed adapter supplies W.J1. W.U4 regulates only the insert's 300 mA allocation. The Seed, lights and boost run off the protected STAR5 supply. The switch-node and feedback traces, audio circuit, DSP and controls are unchanged. The local REG5 bank is retained. Check the changed return routing and the additional series impedance of U15. Check audible mixing products and rail noise during boot, display activity, operation and shutdown with the [bench procedure](TEST.md).

The [copper extraction](copper.json) and [288 load cases](checks.json) include the additional protection loads. Worst input demand is 2.185 A against a provisional 2.252 A breaker floor. The smallest voltage margin is **15.3 mV**. The C29 sweep assumes 100 and 200 mΩ for A.F1. U15 can cost 40.5 mV at 300 mA. With 200 mΩ at the hot fuse the worst insert margin is 21.47 mV. At the previous 290 mΩ stress point it **fails by 5.53 mV**. Check every assembled fuse against the 200 mΩ limit. A failed part or an unmeasurable margin blocks release. Verify 4.845–5.355 V at the receptacle including ripple, temperature and transients. At 4.750 V the latch supply fails its operating screen. An extra 10 mΩ beyond the 20 mΩ input contingency fails the boost requirement. A 100 mA Seed overload exceeds the breaker floor in recovery.

## One DIY unit delivered to New Zealand

| Purchase | NZD including GST |
| --- | ---: |
| C28 purchases, minimum quantities and delivery allowances | 753.25 |
| [U15 latch-off switch](https://www.ti.com/product/TPS2553-1/part-details/TPS2553DBVR-1), provisional | 3.20 |
| R38 precision resistor lot, provisional | 2.14 |
| C35 from the shared bypass lot | 0.00 |
| **Estimated total** | **758.59** |

NZ$650 is a flexible target. This adds NZ$5.34 assuming the new parts travel in the existing parcels. [Provisional items](cost-check.json) total NZ$370.45 including NZ$172.48 delivery. A 10% increase in allowances gives NZ$795.64. The estimate includes paid filament, free printer access, existing tools and owner labour. The [timer](https://nz.element14.com/analog-devices/ltc6994is6-1-trmpbf/delay-block-1-timer-tsot-23/dp/4023698) showed a backorder and TI listed U15 out of stock when checked. Confirm availability, minimum quantities, exchange rate and freight. For easier assembly, request [shop assembly and hidden joint inspection](service.md). If the shop supplies the power stencil, start at NZ$752.18 plus service and any extra freight. No shop quote has been obtained.

## Reproduce the review

Use the C21 toolchain. The routed KiCad 9 PCB is the layout master. Run the following from the repository root with a fresh output directory. The optional mesh and SPICE switches repeat numerical runs, including earlier revisions. Otherwise the checks use stored numerical records. The quote checker requires a completed copy and supporting records.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c29.py --review /tmp/c29-review --mesh --spice
cmp c29/checks.json /tmp/c29-review/checks.json
python3 c29/capture.py --test
python3 c29/quote.py /path/to/completed-quote.csv
```
