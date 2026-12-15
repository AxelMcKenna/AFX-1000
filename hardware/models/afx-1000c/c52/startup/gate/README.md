# C52 Home · Regulator enable option

**Engineering study only.** This is a proposed change to W, excluded from the [matched C52 kit](../../KIT.md). Do not populate it on existing artwork. The comparator and five passives require a revised layout, placement files and stencil. The estimate for the existing kit stays **NZ$797.79**.

The [cold-start simulation](../README.md) found two problems with a simple delay. A small drop can reset the supervisor after it releases. Waiting too long can put the regulator surge into the main switch's breaker mode. This circuit aims to start U4 at 4.05–4.30 V and keep it running through the initial dip. It still lets U11 force U4 off. It cannot help if STAR5 stalls before U4 draws current.

![Proposed positive feedback around U18 and independent shutdown through U11](enable.svg)

[Pin and purchase changes](parts.csv) · [Simulation circuit](gate.cir) · [Static and transient results](results.json) · [Individual tests](transients.csv)

## What changes

- U18 repeats W.U17's [TLV9021DCKR](https://www.ti.com/lit/ds/symlink/tlv9021.pdf). Pin 1 shares REG_EN with W.U11 pin 4 and U4 pin 6. Pin 2 goes to ground and pin 5 to PROTECTED with C39 close by. The negative input uses the existing 2.5 V reference. Confirm DCK pin order in table 4-1. A push-pull comparator would contend with U11.
- When U18 holds REG_EN low, R45 pulls START_SENSE down. As VANA rises, START_SENSE reaches REF25 and U18 releases. R30 pulls REG_EN up and R45 raises START_SENSE. The filtered supply must fall further before the comparator resets. R46 loads REG_EN to control the released voltage even with positive leakage. Keep R16, C17, R30, U11 and the U4 PS/SYNC strap.
- **NZ$800.74 conditional total for one DIY unit** including GST and the same delivery allowances. Adding a second comparator changes the TI line from NZ$2.96 to NZ$5.91 at the recorded US$1.384 each. The four resistor positions and C39 fit existing purchases. No price has been confirmed for a changed PCB, stencil or supply arrangement. No audio, controller, enclosure, cable or firmware change is proposed.

## Electrical checks

| Quantity | Modeled result | Interpretation |
| --- | ---: | --- |
| VANA rising, 512 static corners | 4.065–4.270 V | Includes comparator low level and bias |
| VANA falling, same corners | 2.909–3.356 V | Maximum is 44 mV below the 3.40 V target |
| STAR5 when EN crosses 1.2 V on a 0.5 V/ms ramp | 4.076–4.295 V | **Only 5 mV to the study ceiling** |
| EN under U11 override in the fixture | 97.55–97.67 mV | 0.40 V maximum logic low at U4 |
| EN from 50 µs after a forced 0.50 V dip | At least 2.343 V | 1.20 V minimum logic high at U4 |

The [static check](evaluate.py) uses 130 kΩ at ±1.5% for R43, 499 kΩ and 309 kΩ at ±0.2% for R44–R46, and 68.1 kΩ at ±1.5% for R30. Include drift. Use 2.5 V ±0.25% plus ±12 mV for local offset and error, ±50 nA at START_SENSE, ±12 µA at released REG_EN, and 0–175 mV at the comparator low output. These are proposed installed limits. Validate leakage in both directions with heat, contamination, partial power and actual PCB routing.

At the transition, let V denote the effective reference, E the enable voltage and I the current into the sense pin. The required VANA is V + R43 × (V/R44 + (V − E)/R45 + I). On release use the low output for E. For reset solve simultaneously with (E − VANA)/R30 + E/R46 + (E − V)/R45 + enable leakage = 0. The code checks both current balances. Selecting R43 for ±0.75% total error narrows the static start range to 4.077–4.257 V. A room-temperature reading alone does not guarantee that range.

**Shutdown current.** The steady resistive load on U11 calculates to at most 93.68 µA. Assuming the sense node can initially be at 5.51 V raises that to 100.86 µA. A tighter bound uses VANA at most 5.5 V and the same leakage limits. At START_SENSE = 4.57 V with REG_EN ≤ 5.10 V, the net current flows out of START_SENSE. At REG_EN = 5.10 V with START_SENSE ≤ 4.57 V, net current flows out of REG_EN. From a discharged state these two capacitive nodes stay inside those limits for the passive model. With up to 1 µA additional source current while U11 sinks, the resistive demand is bounded by **97.813 µA**. Coupled noise, overshoot or charged initial conditions can invalidate that result.

The 100 µA condition is a low-voltage drive check. Discharging the enable capacitance requires more transient current. The [ngspice fixture](transient.py) uses a hypothetical 4 mA cap on each sink, 40 Ω on resistance, a 94 mV U11 clamp floor and a first-order comparator delay. Override to 0.40 V takes 9–121 ns after the modeled sink command. This omits propagation to U11, real output characteristics, converter turn-off and discharge of stored energy. Verify the complete shutdown path separately.

## Faults to inspect before power

With 2.5 V reference, nominal resistors, zero bias and a low output near ground, opening R44 moves release to about 3.55 V. Opening R45 removes positive feedback and moves the transition to about 3.15 V. A short across R43 can release near 2.5 V. A missing U18 or a collapsed reference can restore the early startup path. A shorted R46 holds U4 disabled. A bridge across the existing R30 can expose the sinks to much more current than the design allows.

Check the three distinct divider values, both 309 kΩ destinations, U18 orientation and continuity to both shutdown sinks. Verify that R30 still separates VANA and REG_EN and that the new REF25 branch has no short to a rail. The comparator has no internal hysteresis. A missing feedback resistor can therefore cause repeated switching. The estimates above are diagnostic calculations only. Keep fault injection off the assembled boards.

## Resistor selection and noise sensitivity

The [24 faster ramp checks](fast.csv) use 0.5355 V/ms, 100 pF at EN, 25 pF on START_SENSE and 25 ns maximum steps. The two adverse directions add 10 mV to the high reference corner or subtract 10 mV from the low one. This is a sensitivity check for extra local error. It does not model transient interference on a routed board.

| R43 range in service | Smallest margin to either start threshold with extra error |
| --- | ---: |
| 128.05–131.95 kΩ, standard allowance | −12.44 mV |
| 129.025–130.975 kΩ, centred selection | +0.56 mV |
| **128.05–130.00 kΩ, lower selection** | **+10.97 mV** |

Use the lower selection for a fixture comparison. The faster cases then enable between **4.061 and 4.286 V** with the additional error. For a total uncertainty and drift allowance of ±0.65 kΩ, the initial reading must fall between 128.70 and 129.35 kΩ. Subtract actual meter error and any additional drift from the acceptance window if they are not included. The 100-piece R10 purchase provides candidates but a common lot can be skewed. The cost assumes a suitable piece exists. Selection adds labour. A dedicated precision value would need a new quote. The remaining voltage budget is too small to approve a board from this simulation alone.

## What the 64 ramp and dip simulations establish

Eight load and component combinations were each run at 100 ns and 25 ns maximum steps. Each combination has one ramp, override and release test plus three separate dip tests. The 0.50 V dip starts at the first sample over 0.40 or 1.20 V on EN and lasts to the end of the 500 µs observation. The falling edge takes 1 µs in both cases, plus a 100 µs control at the 1.20 V crossing. After reaching 1.20 V, EN stayed above it in all 48 dip runs. The largest step-size change in the STAR5 turn-on reading was 23 µV.

The comparator sees imposed STAR5 ramps and a settled reference. The model includes C17 at 65–120 nF, 10–100 pF at EN, 5–25 pF at START_SENSE and zero or 100 µA VANA load. It does not close the loop with the actual regulator, eFuse, source cable or controller. The tests do not cover every transient combination. The 0.5 V/ms tests include shutdown and dip responses. The separate faster tests cover only the rising edge. A warm restart with REG5 discharged but VANA still above reset can bypass this delay entirely.

Before routing, establish the real controller current versus voltage, check reference startup with RUN already closed, verify rearm during dips with boost active, and test failure of the shared reference. Keep START_SENSE short, avoid the U4 switching nodes, and check whether the added comparator disturbs the overload monitor via REF25 or ground. A new layout also needs fresh copper, clearance, interference, thermal and audio checks.

Run `python3 c52/startup/gate/evaluate.py` from the model directory to verify the board assumptions, purchasing arithmetic and recorded results. Add `--spice` to rerun the transient fixtures with NumPy and ngspice 44.2.
