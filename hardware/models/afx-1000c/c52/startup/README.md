# C52 Home · Coupled cold-start check

**Keep the [matched C52 stack](../KIT.md) on engineering hold.** The existing converter can start early enough to pull its own input below its operating range. Test the actual controller load during startup before adding hardware. These calculations leave the PCB, price, audio path, controls and firmware unchanged.

![Voltage traces illustrating the difference between input collapse, supervisor reset risk and a wider hysteresis window](start.svg)

[Three load traces and three controls](witnesses.csv) · [All groups](groups.csv) · [Step-size sensitivity](sensitivity.csv) · [Results](report.json) · [Source](coupled.cpp)

The [candidate enable circuit](gate/README.md) uses an extra open-drain comparator, four resistors and a bypass capacitor. The circuit adds an estimated NZ$2.95. The model tolerated a 0.50 V dip in all 48 trials. The standard resistor range missed the fast-ramp target with additional sensing error. The early stall risk remains. This option is excluded from the C52 order.

## Why the sequence matters

W.U1 charges STAR5. W.U4 draws power from STAR5 to charge REG5, then W.U15 connects the audio insert. When U1 cannot supply a requested surge, the local reservoir makes up the difference. The earlier [imposed slope study](../../c49/COLD.md) calculated demand without allowing STAR5 to slow down or fall. This model lets both happen.

The plot uses the same load in all three panels. With the 1.90 V start, U4 pulls STAR5 below 1.8 V before U15 turns on. Delaying the insert alone cannot fix that event. With a nominal 4.20 V supervisor the filtered supply falls to **3.836 V**, below its reset threshold for **4.917 ms** in the 1 µs run. A real supervisor could disable U4 and retry. The model continues with U4 enabled to show the underlying dip. The right panel tests an independent 3.40 V reset threshold.

## Results

Each row covers 11,520 cases at 1 µs resolution. They are parameter combinations, not failure rates. The same 384 cases in every row stall before U4 is enabled. A crossing is a warning, not a predicted trip.

| Assumed U4 start | Input below 1.8 V | Post-ramp demand above reference | Stalled before U4 | Reached targets before supervisor checks |
| --- | ---: | ---: | ---: | ---: |
| 1.90 V, early C52 sensitivity | 3,494 | 0 | 384 | 7,642 |
| 2.10 V, later C52 sensitivity | 1,155 | 0 | 384 | 9,981 |
| 4.2504 V plus 40 µs, nominal supervisor | 0 | 0 | 384 | 11,136 |
| 4.05 V, wide window lower endpoint | 0 | 0 | 384 | 11,136 |
| 4.30 V, wide window higher endpoint | 0 | 0 | 384 | 11,136 |
| 4.40 V, late control | 0 | 36 | 384 | 11,100 |

- **The controller load matters.** At 100 mA, every early case reached the targets. At 300 mA reached by 1.90 V, 223 early cases fell below 1.8 V. With the same load reached by 3.30 V, none did. Measure how the load develops with voltage. The 901.36 mA allocation combines the previous 851.36 mA controller budget, 30 mA dark display and 20 mA bias. The model has no measured Seed startup curve.
- **The initial stall is independent of U4.** In the 40% foldback trial U1 provides 900.94 mA below 1.90 V. A 901.36 mA load rising linearly to 1.90 V intersects that limit at about 1.8991 V. Only about 0.42 mA separates these assumptions. The stall identifies a sensitive boundary. The device's actual foldback current remains unknown.
- **The simple supervisor can restart.** In 1,578 of the 11,136 completed nominal supervisor cases the filtered supply subsequently crossed below 4.20 V. The simulated 40 µs release, 1.2% hysteresis and nominal falling threshold approximate the [TLV803E B option](https://www.ti.com/lit/ds/symlink/tlv803e.pdf), §§7.5–7.6. No reset propagation or glitch rejection is assumed. The longest dip is much longer than the data sheet's typical 10 µs glitch figure under its test conditions.
- **A wider window merits a circuit study.** For the two tested endpoints the lowest filtered supply after enabling was 3.589 V, about 189 mV above the proposed 3.40 V reset ceiling. REG5 and INSERT5 reached 4.356 V by 97.708 and 101.901 ms respectively. A future implementation needs positive feedback or separate on and off thresholds, a defined off state while its reference starts, independent U11 shutdown and verification with retained charge. The two endpoints do not prove the entire interval. No such gate is fitted or costed.
- **Delaying further has a cost.** At 4.40 V, 36 requests exceeded the provisional breaker floor after the bus reached its target. Check actual U1 state and response time before concluding it trips.

## Bench discrimination

Use the [existing voltage and current capture procedure](../../c49/COLD.md#where-to-sense-the-rails) on a separately qualified fixture. Measure W.U4 pin 5 relative to its local power ground, VANA at C17 and REG_EN at pin 6. Preserve time alignment with W.U1 output voltage and current, REG5 and INSERT5. Include voltage, timing and current uncertainty. Where possible record the two P.J4 feeds separately to distinguish the controller load from converter input current.

| Observation | Investigate first |
| --- | --- |
| STAR5 stalls below 1.9 V before REG5 moves | U1 foldback, C26 charging, controller load versus voltage and input source droop |
| STAR5 falls when REG5 starts while INSERT5 is still low | U4 startup, effective supply capacitance and track or harness voltage drop |
| STAR5 falls only after INSERT5 starts | U15 timing, charging current, C500 and simultaneous load |
| A delayed prototype oscillates | Compare the filtered supervisor input with both thresholds, REG_EN and U11 shutdown |

Review U1 voltage drop and current together. The column `max_loss_mJ` is the maximum integrated pass loss among completed cases in that group, using the bus target as a constant upstream voltage. Actual upstream voltage can be higher. This estimate omits subsequent operation and does not establish junction temperature or a permissible energy. Retain the C52 [fault and recharge checks](../README.md).

## Assumptions and reproduction

- The [TPS259474L](https://www.ti.com/lit/ds/symlink/tps25947.pdf) engages active limiting during startup even on the breaker variant. Use §7.3.5 with R15 at 1.30 kΩ, +0.2% and the project's provisional −12% sensitivity, giving 2.252 A. Test 40%, 60% or 100% of that below the typical 1.90 V foldback exit. Limit the rise to the imposed slew after a dip. Do not assume the real device catches up at that rate. Stop at a post-ramp overcurrent request.
- The [TPS63000](https://www.ti.com/lit/ds/symlink/tps63000.pdf) lists 1.90 V minimum starting input and 1.80 V minimum operating input. Neither predicts an individual device's rising or falling threshold. Stop on a sub-1.8 V input after enabling. Approximate §7.4.1 by increasing the winding current ceiling from 400 mA at zero output to 1.6 or 2.0 A at 1.2 V. The data sheet specifies switch limits at 3.6 V and 25 °C. This interpolation and 70% or 90% conversion efficiency are sensitivities. Model R16 and C17 as a 10 µs input filter.
- Use STAR5 targets of 4.55 and 5.355 V with 10, 21 or 58.46 ms slew. Test 376 and 624.12 µF on the bus. The first credits only the low C26 value. The second includes the upper bank allocation. Neither accounts for distributed wiring. Allocate 100, 300, 500, 700 or 901.36 mA, rising linearly from zero to full load at either 1.9 or 3.3 V. Exclude boost during this initial charge.
- Use 50 or 108 µF on REG5, target 5.17 V, a forward-only 135 mΩ insert path, 65.12 µF downstream and a 25.53 mA idle allocation. Enable at 2.45 V plus zero or 3 ms, limiting to 230 or 305 mA. The initial state is discharged. The [C51 ON assumptions](../../c51/run.py) with 20 mV reference allowance give 34.011 ms to the main threshold rounded up. Add 8 ms and allow 42.02 ms before slew. Screens require REG5 and INSERT5 by 110 and 116 ms and REG5 no more than 10 ms after STAR5 reaches 4.50 V.
- Run `python3 c52/startup/verify.py` from the model directory. The program checks the C52 population, both charge balances and 69,120 cases at **each** of 1 and 2 µs. In 52 cases the status or reset warning changes. The two wide-window endpoint groups give the same disposition at both steps. The plot samples a separate 0.25 µs run at 2.5 µs intervals. A status of `clear` only concerns modeled input range, time and post-ramp current. Check the supervisor crossing separately. A value of −1 for a time indicates an unavailable event or interval, and 10 V in a minimum field is the sentinel for a regulator that never enabled.
