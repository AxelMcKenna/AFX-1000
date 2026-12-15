# Independent engineering findings and C16 response

**Decision — hold fabrication.** The independent reviewer examined C15 and the first G18 divider proposal. The following corrections and simulations came after that review. The revised layout still needs independent sign-off and bench evidence.

## 1 · Loss of power during processing

The previous recovery tests began with K1 dry. They could miss the output before the circuit detects a falling supply. The reviewer reproduced a large step with zero input. The original midpoint moved with A24, and the amplifier transferred the movement through the output capacitor before the relay opened.

The new [loss table](loss.csv) starts with K1 on the processed path. For MAIN, nominal capacitances, 23.7 mA residual load, zero leakage and a 3 ms transfer, the simulations give the following results.

| Initial A24 | Previous divider at detection | C16 at detection | C16 peak through transfer |
| --- | ---: | ---: | ---: |
| 22.10 V | −143.84 mV | −0.061 mV | 0.137 mV |
| 24.65 V | −1,145.87 mV | −0.404 mV | 0.570 mV |

The divider comparison uses the abandoned G18 proposal. Do not assemble that combination on C15. C16 separates the reference, filtered midpoint and direct rail detection. It changes the analogue bias circuit without changing the DSP.

| Model | Cases | Worst peak | Above 5 mV |
| --- | ---: | ---: | ---: |
| Previous divider | 96 | 4.64 V | 96 |
| C16 shunt | 96 | 3.08 mV | 0 |
| C16 late detection | 48 | 3.80 mV | 0 |

The screen covers MAIN and SEND, two starting voltages, a disconnected feed at two residual loads, ramps to 18 V over 50 ms to 3 s, and zero or 0.30 µA leakage. Transfer follows detection by 3 or 5 ms. The late cases combine a 20.083 V equivalent trip, 12.116 V shunt model, 35 µA C51 leakage, 80 µF reservoirs, 56.4 µF coupling capacitors and 5 ms transfer. The disconnected supply has a numerical floor at 17.5 V after transfer.

This is one muted channel with a 100 Ω DAC source, 10 kΩ load, clamped gain model, ideal contact and logic power present. The reference uses a 2.4 Ω slope in regulation. The model excludes reference loop stability, thermal drift during a sag, finite amplifier supply rejection, real converter waveforms, relay bounce, ground shifts and simultaneous loss of logic. **The remaining 1.20 mV margin needs measurement.** An open reference or incorrect feedback value can raise VMID. U34 detects low bias only. Check high-bias fault response before approving the circuit.

## 2 · Output capacitor leakage

With 10 kΩ to ground on the disconnected wet side, 1 µA produces about 10 mV of offset. Extra time cannot remove a steady leakage current. The [96 recovery profiles](recovery.csv) each run at 0, 0.30 and 1 µA. The maximum for the first two is 2.97 mV. All 96 exceed the target at 1 µA. The [192 cold starts](startup.csv) give up to 2.97 mV at connection. Recovery adds a dominant pole to the behavioural amplifier to allow simulation through clipping while dry. Actual overload recovery remains untested.

Screen both C414 and C434 at operating bias, temperature and elapsed time, include board leakage and recheck after assembly. The paid five-piece lot also supplies two input coupling positions. If two suitable outputs cannot be selected, update the cost or revise the circuit.

## 3 · Supervisors and timing

- The [limits calculation](checks.json) uses ±0.2% total resistor error, ±1.5% threshold error and up to 2.5% hysteresis. The ±2 µA SENSE limit is a **sample requirement**. TI lists 1.7 µA typical at 6.5 V on fixed variants. The smallest input-reference release margin is 48.6 mV. Verify each channel.
- U34 has a 12–28 ms open-CT release delay. C55 must yield 7.25–10 s after U33 sees both inputs valid. The latest modelled cold qualification is 1.77 s. Allowing both maximum delays leaves 702 ms inside 12.5 s. Verify rapid repeat dips, CT discharge and pin limits during abrupt logic loss.
- The [host test](heartbeat.cpp) models D26, U24 and D28 across both starting heartbeat states and 320 callback phases, including timer wrap. It ignores a rising edge coincident with release and requires two further rising edges. With ideal periodic callbacks and 1 ms polling, D28 is seen by 14 ms. Missing edges time out at 20 ms. Measure the real callback timing and relay contacts separately.

## 4 · Manufacturing and cost

The four-layer insert has 121 placements, 202 vias and 259 plated round holes. KiCad electrical, layout and schematic parity checks pass. The plot check compares plated drill centres with front and back copper and checks marked pads against the orientation export. The minimum unrelated trace clearance to a plated hole is 0.45 mm. The 6.8 mm C51 envelope clears the closest unrelated pad by 1.66 mm. Check bodies, hand-soldering access and the installed assembly with physical samples.

The [NZ$642.12 estimate](cost-check.json) depends on the owner fitting U16 and on NZ$357.49 of allowances. The fully placed panel estimate exceeds the cap. The [test record](TEST.md) and [quote form](quote.csv) remain open.
