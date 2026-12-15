# What happens when REG5 falls first?

**Keep C37D S2 on hold.** The model predicts little reverse current when the converter stops driving. An upstream fault can draw a short, much larger pulse from the insert. Neither the forward current limit nor the filtered monitor establishes that the switch can absorb this pulse. Keep the existing circuit for review while the pulse and reset behaviour remain unverified.

## Current path

During discharge, current can flow from A.C500 through A.F1 and the harness, W.J3, W.R39, W.U15 and into the REG5 bank. W.C35 is between the shunt and switch. It contributes to switch current independently. See the [power](power/components.json) and [insert](audio/components.json) connections.

- [TI TPS63000, §7.3.1](https://www.ti.com/lit/ds/symlink/tps63000.pdf) specifies load disconnect on shutdown. The ordinary case removes drive from W.U4 and leaves the output capacitors charged. Behaviour during a brownout while the converter is switching needs separate evidence.
- [TI TPS2553-1, §§6.5 and 8.3.2](https://www.ti.com/lit/ds/symlink/tps2553.pdf) describes reverse conduction through the enabled channel. The reverse comparator senses **LIMITED5 minus REG5**. Its trip range is 95–190 mV. The table gives 3–7 ms to switch off at **5 V input**, with a 5 ms typical value. The text quotes 4 ms typical. Neither value establishes response when REG5 is collapsing. The latch-off variant requires a power or enable cycle after a trip. Pin 3 follows REG5 and pin 4 is open. Firmware cannot clear or directly read this latch.
- [TI INA190, §7.3.4](https://www.ti.com/lit/ds/symlink/ina190.pdf) requires an offset reference for bidirectional measurement. W.U16 has a grounded reference. The output can saturate low during backflow. Measure signed current independently and check recovery before trusting the next rising pulse.

## Can the capacitor keep the reverse comparator asserted?

Assume a single discharge of the 125 µF insert plus 0.12 µF at W.C35 from at most 5.17 V. Assume no additional storage, forward replenishment or injection. This gives **646.87 µC** and **1.67 mJ** in those capacitors. Only a fraction reaches U15 as heat. At 135 mΩ or less an ohmic channel needs about 704 mA or more to sustain 95 mV. The charge can support this condition for at most **0.920 ms**, rounded up. This is shorter than the 3 ms minimum quoted for a 5 V input. Give the reverse cutoff no credit for preventing this discharge.

This calculation depends on the channel remaining fully on and within the assumed resistance range. An external source, stored energy in another circuit, a changing gate drive or repeated recharging invalidates the calculation. It gives no peak-current limit or safe pulse rating.

## Transient results

The [216 ngspice cases](backflow.csv) start at DC equilibrium. The [model](backflow.py) removes a 5.17 V source behind 333 mΩ in 10 ns. Two additional cases introduce a hypothetical resistive load directly on REG5 at the same instant. These are simulation controls only. Do not reproduce the faults on a board.

| Added REG5 load | Peak reverse through U15 | Returned charge through U15 | Maximum OUT − IN | Cases above 95 mV | Longest cumulative time above 95 mV |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 0.158 mA | 0.79 µC | 0.021 mV | 0 / 72 | 0 |
| 10 Ω | 359 mA | 329 µC | 47.95 mV | 0 / 72 | 0 |
| 2.5 Ω | 1.336 A | 317 µC | 175.44 mV | 42 / 72 | 301.23 µs |

Each column reports its own maximum. Integration stops after 5 ms or at the last sample before REG5 falls below 2.5 V, the recommended input minimum. The stronger sink shortens that window. **The remaining discharge is unknown.** With no added sink and either 5 or 124 mA active load, all 48 cases stayed forward during the observed window. With the active load removed, the divider and switch currents can drain W faster than A. At 0.157 mA the nominal shunt signal is only 6.3 µV.

A simple charge-sharing check reproduces the light-load result. At 5.17 V the W bank supplies about 0.597 mA of local drain. The A side draws about 0.942 mA including the W sensing path. Once both banks fall at the same rate, the 50 µF bank supplies 50 / 175.12 of the total drain when paired with 125 µF and C35. The remaining **0.158 mA** needed on W comes back through U15. The script checks all 24 passive cases against this approximation to within 3 µA. This checks the model arithmetic only.

The sweep varies effective W capacitance (50 / 108 µF), A capacitance (80 / 125 µF), DBV on-resistance (85 / 135 mΩ), loop resistance (100 / 320 / 500 mΩ beyond 55 mΩ on W) and active A load (0 / 5 / 124 mA). The 85 mΩ value is typical at 25 °C. The low loop value is a sensitivity case. Neither is a certified minimum. The fixed 0.5 µH loop, 170 µA switch drain and steady 5 V PROTECTED are assumptions. The model includes both W dividers, R24–26, A.R57–58 and the R500/reference RC path. It omits converter dynamics, distributed parasitics, switching controls, audio injection, relay kick and active-device behaviour at low voltage. The channel stays ohmic throughout the window. All simulated forward currents stay below the assumed 362 mA clamp floor.

Run from the model directory with Python and ngspice 44.

```sh
python3 c37/backflow.py --spice
```

This checks the component connections, compares every row to the stored results and integrates signed charge at the bank, bypass and insert nodes. Each integral must agree with the capacitor voltage change within 0.01 µC. The largest switch peak, returned charge and time over threshold in each group are rechecked at a 0.1 µs maximum step after the 0.5 µs sweep.

## What would change the design?

1. Use only separately reviewed fixture data. Establish whether W.U4 sinks current at shutdown or during a real input dip. Capture REG5 and LIMITED5 directly at U15, signed switch and shunt currents, the local A supply and the U16 output. Include the entire drop through the low-voltage region, reset and first recharge. Keep the [startup trace](recharge.md#reviewing-scope-exports) separate from fast transient evidence.
2. Bound peak current, transferred charge, pulse energy, repetition, recovery and component temperatures against supported limits. Confirm latch reset, bypass and the absence of phantom powering with external signals present. A small monitor output cannot settle this question. If the device limits are unavailable or exceeded, require independent reverse blocking or a switch with documented reverse behaviour before release.
3. Recheck voltage drop and startup with any proposed blocking element. The [hot-fuse DC case](README.md#simulations-and-limitations) has about **78 mV** spare at 125 mA. Even an extra 100 mΩ consumes 12.5 mV. A generic series diode could exhaust that margin and affect relay operation. No component, assembly or price change has been made from this simulation.

### Series parts considered for a possible revision

| Part | Evidence | Decision |
| --- | --- | --- |
| [Analog Devices MAX40200](https://www.analog.com/media/en/technical-documentation/data-sheets/max40200.pdf), electrical characteristics pp. 2–3 | The stated stability range for all load currents is 0.3–100 µF. Even the catalogue tolerance estimate of 120.33 µF exceeds that range. | Exclude as a direct series addition for this insert unless stability with the actual harness and bank is established. |
| [TI LM66100](https://www.ti.com/lit/ds/symlink/lm66100.pdf), §§6.5–6.6, 8.3.2 and 10 | At 5 V and 200 mA the stated maximum on-resistance through 125 °C is 120 mΩ. Using that value at 125 mA would cost 15 mV and leave about 63 mV before layout or tolerance changes. With CE at OUT, reverse activation current is 0.5 A typical and 1 A maximum. Turn-off is 2 µs typical at 100 nF and 1 kΩ. | Retain as a candidate only. Recheck actual turn-off, the 80–250 mV restart differential, input bypass, 5.5 V operating ceiling, loss of power to the monitor, and downstream discharge. Do not rely on it to block smaller reverse currents. |

A blocker between R39 and the harness would separate the W undervoltage sense point from the retained A supply. This changes the timing of fault detection and relay release. Repeat the [startup budget](recharge.md), voltage and relay checks with the extra capacitance and both sides of any proposed device instrumented. Neither alternative replaces the latch-off overload switch.

Return to the [release record](TEST.md#c37d-connector-cutoff).
