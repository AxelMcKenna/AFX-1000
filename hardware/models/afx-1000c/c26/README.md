# AFX-1000C · C26 power and build guide

**Hold fabrication and powered use.** C26 adds a separate circuit that shuts down the insert regulator if its output runs away or collapses. The time to stop current, effective capacitance and thermal exposure are still unverified. See the [release record](TEST.md). No physical results or supplier approval are recorded.

**Unplug the adapter before working on the unit.** SW1 only changes the run command. The protection circuit stays live even with the switch off.

[Assembly map](assembly.html) · [Wiring checklist](wiring.html) · [Probe map](probes.svg) · [Orders](orders.csv) · [Assembly quote request](service.md) · [Quote sheet](quote.csv) · [Checks](checks.json)

## Matched set

| Assembly | Files | Assembly notes |
| --- | --- | --- |
| W · C26 supply | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Parts](power/bom.csv) | 94 × 58 mm, two layers, FR-4 1.6 mm, 1 oz copper. Request shop assembly of all [82 front placements](service.csv) and inspection of the hidden U1 and U4 joints. Fit A1, C7, C8, J3, J24, SW1 and direct J4 wires after inspection. |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory parts](../c21/controller/assembly-bom.csv) · [Positions](../c21/controller/positions.csv) | 163 factory placements including both sensors. Keep four removable XH plugs at the lid. |
| A · C19 stereo | [PCB](../c19/audio/insert.kicad_pcb) · [Parts](../c19/audio/bom.csv) | All 134 parts including screened 1206L075/16WR at A.F1. Use Seed3 65 MB and [C15 timing](../c15/firmware/Timing.h). |
| Case and harness | [C20 tray](../c20/README.md) · [C21 leads](../c21/README.md) · [Pin list](wires.csv) | Same switch, swing lever, mounting holes and 21 connections. W.J3 pin 1 is REG5. Keep it isolated from STAR5. Leave W.J24 cavity 2 empty. |

C26 adds 32 front placements, changes R3 to 60.4 kΩ and R8 to 12 kΩ, moves R16 and separates U4 EN from PS/SYNC. Keep the new board, parts list, stencil and pick file together. The seven owner assembly tasks on W and all harness connections stay the same if the shop fits the front parts. Hand fitting the extra surface-mount parts increases difficulty.

## What happens if the insert regulator fails

An open R17 can send [U4](https://www.ti.com/lit/ds/symlink/tps63000.pdf) above its set point. A short can also draw too little current to trip A.F1. U4 limits current under a short, with about 400 mA at zero output and no shutdown timer. Firmware cannot protect an unpowered processor in either event.

1. [U9](https://www.ti.com/lit/ds/symlink/tlv9022.pdf) measures REG5 separately from the regulator feedback. Its open-drain outputs share BAD_N. R22/R23 and the [2.5 V reference](https://www.ti.com/lit/ds/symlink/ref34.pdf) check overvoltage. The second comparator checks for a low output after READY. R26 holds its input positive during startup.
2. [U8](https://www.ti.com/lit/ds/symlink/sn74hcs74.pdf) stores the first READY and the trip independently. U13 sets the first memory for as long as READY is high, including during a brief switch tap. U8 uses the asynchronous inputs with clock and data grounded and both complementary outputs open. When set and clear overlap, Q is high. Near-simultaneous release is indeterminate and requires a hardware test.
3. KILL makes U11 pull REG_EN low and U12 discharge the main enable capacitor through R31. Both [outputs](https://www.ti.com/lit/ds/symlink/sn74lvc1g06.pdf) are open drain. The local path must stop switching much faster than the main path. The latch runs from PROTECTED upstream of U1 so it can hold through loss of STAR5 if the input remains valid. A manual off command clears the memory after the set conditions clear. Loss of the adapter or input foldback can also clear it.

### Voltage and time budgets

| Engineering screen | Calculated value |
| --- | ---: |
| Normal REG5 regulation, before transient errors | 4.927–5.170 V |
| Overvoltage threshold, 32 combinations | 5.250–5.331 V |
| Armed undervoltage threshold, 1,024 combinations | 3.160–4.356 V |
| Reset release with step at RUN and discharged capacitors | 1.09–5.06 ms |
| Main enable threshold under the same conditions | 10.31–29.20 ms |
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

The [64 ngspice runs](transient.csv) combine 4.55/5.45 V upstream, 50/108 µF local and 180/420 ms supervisor delays. All 16 healthy starts and full power cycles recovered. All 48 simulated faults latched through fault removal. They cover feedback loss and a 0.2 Ω short at startup or during operation, a 40 ms downstream interruption and a short following a 10 ms switch tap. The simulated maximum 5.402 V excludes residual inductor energy and ringing.

The source is a simplified 2.5 A limited model with a prescribed turn-off tail. The reference is already settled. READY is scheduled after 60 ms plus the supervisor delay. A startup short can therefore persist until 480 ms into the run. A missing READY can leave low-voltage detection disarmed indefinitely. Check that case independently. These runs do not bound thermal response, switching dynamics, plug-in, loss of upstream power, partial shorts or repeated restart.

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

The [36 logic simulations](logic.csv) schedule READY and timer edges, including both arming extremes. All 30 cases with an overlapping fault latched off through release. The other six were clean or had a single pulse contained in the startup window. The gate delays are illustrative. A forced READY reset enabled a fresh start in **all 36**. This demonstrates a potential retry after a brownout. It does not establish the dip depth or duration that produces one.

**Remaining risks.** Current limiting continues throughout the startup window. The latch misses faults confined to this window and any pulses that U2 never reports. At an assumed 545 mA and 5.5 V, energy to the EN falling edge is about 2.16 J for one held startup fault and 0.036 J for one sustained overload after arming. Neither figure bounds repeated retries, switching peaks, thermal events, stored charge or post-disable current. Keep the hold until those cases are resolved.

## Power and sound

The 5.1 V sealed adapter supplies W.J1. W.U4 regulates only the insert's 300 mA allocation. The Seed, lights and boost run off the protected STAR5 supply. The switch-node and feedback traces, audio circuit, DSP and controls are unchanged. The local REG5 bank and return routing changed. Check audible mixing products and rail noise during boot, display activity, operation and shutdown with the [bench procedure](TEST.md).

The [copper extraction](copper.json) and [288 load cases](checks.json) include the additional protection loads. Worst input demand is 2.182 A against a provisional 2.252 A breaker floor. The smallest voltage margin is **15.6 mV**. Verify 4.845–5.355 V at the receptacle including ripple, temperature and transients. At 4.750 V the latch supply fails its operating screen. An extra 10 mΩ beyond the 20 mΩ input contingency fails the boost requirement. A 100 mA Seed overload exceeds the breaker floor in recovery.

## One DIY unit delivered to New Zealand

| Purchase | NZD including GST |
| --- | ---: |
| C25 purchases including minimum quantities and delivery allowances | 726.11 |
| U8, U9, U10 and U13, single quantities | 13.21 |
| U11 and U12, lot of five | 1.81 |
| Additional passive lots | 8.54 |
| C25–30 from the existing capacitor lot | 0.00 |
| **Estimated total** | **749.67** |

NZ$650 is a flexible target. This adds NZ$23.56 assuming the new parts travel in the existing parcels. [Provisional items](cost-check.json) total NZ$362.97 including NZ$172.48 delivery. A 10% increase in allowances gives NZ$785.97. The estimate includes paid filament, free printer access, existing tools and owner labour. The [timer](https://nz.element14.com/analog-devices/ltc6994is6-1-trmpbf/delay-block-1-timer-tsot-23/dp/4023698) showed a backorder when checked. Confirm availability, minimum quantities, exchange rate and freight. For easier assembly, request [shop assembly and hidden joint inspection](service.md). If the shop supplies the power stencil, start at NZ$743.26 plus service and any extra freight. No shop quote has been obtained.

## Reproduce the review

Use the C21 toolchain. The routed KiCad 9 PCB is the layout master. Run the following from the repository root with a fresh output directory. The optional mesh and SPICE switches repeat numerical runs, including earlier revisions. Otherwise the checks use stored numerical records. The quote checker requires a completed copy and supporting records.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c26.py --review /tmp/c26-review --mesh --spice
cmp c26/checks.json /tmp/c26-review/checks.json
python3 c26/capture.py --test
python3 c26/quote.py /path/to/completed-quote.csv
```
