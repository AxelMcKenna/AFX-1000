# AFX-1000C · C25 power and build guide

**Hold fabrication and powered use.** C25 closes a gap in how the 24 V supply responds to intermittent faults. A deep voltage dip can still clear the latch, and the independent insert supply needs a single-fault review. The [release record](TEST.md) lists the outstanding evidence. No assembled hardware has passed these tests.

[Assembly map](assembly.html) · [Wiring checklist](wiring.html) · [Probe map](probes.svg) · [Orders](orders.csv) · [Assembly quote request](service.md) · [Quote sheet](quote.csv) · [Checks](checks.json)

## Matched set

| Assembly | Files | Assembly notes |
| --- | --- | --- |
| W · C25 supply | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Parts](power/bom.csv) | 94 × 58 mm, two layers, FR-4 1.6 mm, 1 oz copper. Request shop assembly of all [50 front placements](service.csv) and inspection of the hidden U1 and U4 joints. Fit A1, C7, C8, J3, J24, SW1 and direct J4 wires after inspection. |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory parts](../c21/controller/assembly-bom.csv) · [Positions](../c21/controller/positions.csv) | 163 factory placements including both sensors. Keep four removable XH plugs at the lid. |
| A · C19 stereo | [PCB](../c19/audio/insert.kicad_pcb) · [Parts](../c19/audio/bom.csv) | All 134 parts including screened 1206L075/16WR at A.F1. Use Seed3 65 MB and [C15 timing](../c15/firmware/Timing.h). |
| Case and harness | [C20 tray](../c20/README.md) · [C21 leads](../c21/README.md) · [Pin list](wires.csv) | Same switch, swing lever, mounting holes and 21 connections. W.J3 pin 1 is REG5. Keep it isolated from STAR5. Leave W.J24 cavity 2 empty. |

The extra three placements are on the shop side. The builder makes the same connections and no longer needs to screen a timing capacitor. U5, R10, R14, C10 and C11 have different functions or values from C24. Keep the power PCB, stencil, placements and BOM together.

## Why the protection changed

The boost module draws high current both while charging the audio reservoirs and during an overload. C24 integrated the time its current limiter reported a fault. Pauses between pulses let the capacitor recover. At 4.50 V, **9 of 18 repeating patterns and component combinations** could continue indefinitely without reaching the trip threshold. This result concerns the reported FAULT_N waveform. Whether the physical limiter generates those waveforms is unknown.

| FAULT_N low / high | Fast C24 | Nominal C24 | Slow C24 |
| --- | ---: | ---: | ---: |
| 10 / 10 ms | +745 mV | +917 mV | +1,182 mV |
| 100 / 100 ms | +513 mV | +713 mV | +1,006 mV |
| 200 / 100 ms | −286 mV | −83 mV | +243 mV |
| 400 / 200 ms | −564 mV | −335 mV | +20 mV |
| 500 / 500 ms | −381 mV | −95 mV | +293 mV |
| 900 / 100 ms | −1,251 mV | −1,071 mV | −718 mV |

A positive minimum means the comparator never trips from an initially healthy state. The [calculation and ngspice check](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c24_cycles.py) agree within 0.1 mV on the steady minimum. The simulation keeps the stimulus running past the theoretical trip to measure that limit. A separate 4.50 V step calculation with 0.8–1.2 µF, ±1.5% resistors, two [U3](https://www.ti.com/lit/ds/symlink/sn74hc132.pdf) inputs and ±1 µA per input gave a C24 READY range of 124–1,262 ms. Leakage through the transition is an assumption. The earlier 630 ms upper simulation point missed the long-delay case.

### C25 sequence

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

The [36 logic simulations](logic.csv) schedule READY and timer edges, including both arming extremes. All 30 cases with an overlapping fault latched off through release. The other six were clean or had a single pulse contained in the startup window. The gate delays are illustrative. A forced READY reset enabled a fresh start in **all 36**. This demonstrates a potential retry after a brownout. It does not establish the dip depth or duration that produces one.

**Remaining risks.** Current limiting continues throughout the startup window. The latch misses faults confined to this window and any pulses that U2 never reports. At an assumed 545 mA and 5.5 V, energy to the EN falling edge is about 2.16 J for one held startup fault and 0.036 J for one sustained overload after arming. Neither figure bounds repeated retries, switching peaks, thermal events, stored charge or post-disable current. Keep the hold until those cases are resolved.

## Power and sound

The 5.1 V sealed adapter supplies W.J1. W.U4 regulates only the insert's 300 mA allocation. The Seed, lights and boost run off the protected STAR5 supply. Both switching traces, feedback routing, filters, reservoir values, audio circuitry, DSP and controls are unchanged. Check audible mixing products and rail noise during boot, display activity, operation and shutdown with the [bench procedure](TEST.md).

The [new copper extraction](copper.json) and [288 load cases](checks.json) include 1.2 mA for supervision in addition to the existing 2 mA logic budget. Worst demand is 2.180 A against a provisional 2.252 A breaker floor. Minimum voltage margin is **15.98 mV**. At a loaded 4.845 V input, the low regulation case gives 4.833 V after A.F1, or 4.806 V with a 290 mΩ fuse. The settled line rail reaches at least 22.162 V. Modelled cold-hold slack is 664 ms.

Verify 4.845–5.355 V at the actual receptacle including ripple, temperature and transients. At 4.750 V the latch supply fails its operating screen. An extra 10 mΩ in the input path beyond the 20 mΩ contingency fails the boost requirement. A 100 mA Seed overload exceeds the breaker floor in recovery. Check actual [breaker](https://www.ti.com/lit/ds/symlink/tps25947.pdf) limits and the effect of an open R17 on [U4](https://www.ti.com/lit/ds/symlink/tps63000.pdf). A.F1 may sustain a current-limited fault.

## One DIY unit delivered to New Zealand

| Purchase | NZD including GST |
| --- | ---: |
| Retained purchases and minimum lots including original delivery allowances | 648.06 |
| [U5 cut tape](https://nz.element14.com/analog-devices/ltc6994is6-1-trmpbf/delay-block-1-timer-tsot-23/dp/4023698) | 14.20 |
| [U6](https://www.ti.com/product/SN74LVC1G97/part-details/SN74LVC1G97DBVR) and [U7](https://www.ti.com/product/TPS3808/part-details/TPS3808G01DBVR) | 4.55 |
| Additional resistor lots | 4.27 |
| Two additional parcel allowances | 55.03 |
| **Estimated total** | **726.11** |

NZ$650 is a target. U5 showed a backorder at element14 NZ when checked. Confirm stock, authorised alternates, pricing and minimum buys. [Provisional costs](cost-check.json) total NZ$354.43 including NZ$172.48 delivery. A 10% rise in allowances would put the build at NZ$761.55. The estimate includes paid filament, free printer access, existing tools and owner labour. For easier assembly, request [shop work and hidden joint inspection](service.md). If the quote includes the power stencil, start at NZ$719.70 plus the service and any extra freight. Reconcile shared items once.

## Reproduce the review

Use the C21 toolchain. The routed KiCad 9 PCB is the layout master. Run the following from the repository root with a fresh output directory. The optional mesh and SPICE switches repeat numerical runs, including earlier revisions. Otherwise the checks use stored numerical records. The quote checker requires a completed copy and supporting records.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c25.py --review /tmp/c25-review --mesh --spice
cmp c25/checks.json /tmp/c25-review/checks.json
python3 c25/capture.py --test
python3 c25/quote.py /path/to/completed-quote.csv
```
