# AFX-1000C · C14 power and bypass review

**Hold fabrication.** C14 has a routed insert and supply for the C12 controller and case. It adds one 0603 resistor and two vias. There are no extra wires, boards or firmware changes. The audio path, controls, lever and four lid plugs carry over. The remaining [acceptance tests](TEST.md) require samples and a powered prototype.

[Verification results](checks.json) · [Startup cases](startup.csv) · [Order quantities](orders.csv) · [One-unit estimate](cost-check.json) · [Quote sheet](quote.csv)

| Module | Files | Assembly details |
| --- | --- | --- |
| A · C14 insert | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [Parts](audio/bom.csv) | 112 parts. D24 is STPS2L40AF with stripe on pad 1, A24. C54 positive to A24. Keep 47 µF at C413, C414, C433 and C434. R53 is 604 kΩ and the new R59 is 845 kΩ. |
| W · C14 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Parts](power/bom.csv) | R6 is 8.2 Ω on the converter side, R7 is 6.8 Ω on the cable side. Use the specified high pulse parts. Fit 75 kΩ at R10 and a qualified 4.7 µF at C11. |
| P · C12 controls | [PCB](../c12/controller/panel.kicad_pcb) · [Assembly](../c12/ASSEMBLY.md) · [Harness](../c12/harness.csv) | Choose a single panel assembly and stencil variant. The lower estimate assumes hand fitting the loose AS5600 at U16 after factory assembly. |

## Voltage and audio

At 26 mA the old design falls below the project's 22 V minimum. The new values reduce the loss in the two resistors and increase local energy storage. Calculations assume the [Pololu module](https://www.pololu.com/product/5588) provides at least 23.04 V DC, [D24](https://www.st.com/resource/en/datasheet/stps2l40.pdf) drops at most 0.44 V, the harness adds at most 0.50 Ω round trip and another 50 mV covers negative ripple and sag. Resistors include 1% initial tolerance and 0.5% drift. R6 also carries the bleed current at the high converter limit. Verify all of these conditions on samples.

| Load after D24 | C13 | C14 |
| --- | ---: | ---: |
| 20 mA | 22.108 V | 22.214 V |
| 25 mA | 22.004 V | 22.136 V |
| 26 mA | 21.983 V | **22.120 V** |
| 28 mA | Below 22 V | 22.089 V, below the 22.10 V design screen |

A stereo example gives 19.46 mA from the [OPA1656](https://www.ti.com/lit/ds/symlink/opa1656.pdf) maximum no-load current, bias network, feedback, two 10 kΩ external loads, output bleeds and 100 pF per cable at 20 kHz. It assumes simultaneous positive peaks of 12.48 V. Extra dynamic current, long cables and startup require separate measurements. A 0.60 V diode drop at 26 mA would fail.

[The 100 µF, 35 V C54](https://www.rubycon.co.jp/wp-content/uploads/catalog-aluminum/ZLH.pdf) uses the same 2.5 mm pitch. Allow 6.8 mm diameter and 12.5 mm height. The nearest other pad clears this cylinder by 1.85 mm. Verify body, lead offset and lid clearance on the real part. The ideal filter model gives 1.55 dB more attenuation of supply ripple at 1 kHz and lower output impedance. At 20 kHz an illustrative sweep with equal capacitor series resistance up to 0.35 Ω and capacitance scaled from 80% to 120% gives up to **4.06 dB less attenuation**. This is a change in rail ripple transfer. Actual audio noise, high-frequency parasitics and stereo performance remain unmeasured.

## Why add R59

The original supervisor watched the slowly discharging midpoint. When the insert alone lost 24 V, the model ran out of swing for nominal MAIN audio while the midpoint still indicated healthy power. R59 now lets [U33](https://www.ti.com/lit/ds/symlink/tps3808.pdf) sense A24 directly alongside VMID. In the same 100 µF reservoir model, the new circuit crosses the falling threshold after 8.95 ms and reaches the swing limit at 37.64 ms. This example assumes a disconnected feed, logic power present and a 23.7 mA residual load plus divider current.

A separate 64-case calculation covers ±0.2% total divider error, ±25 nA sense current, ±2% threshold and up to 3% hysteresis. The largest steady rising threshold is 21.905 V. Holding VMID at its highest calculated prefault value, 80 µF and a 26 mA discharge leave **7.47 ms** from threshold to loss of nominal MAIN positive swing. The calculation allows 2% output loss and 0.25 V amplifier swing margin. [K1](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) lists 3 ms maximum release under its specified conditions. Measure the whole chain including suppression, logic delay and bounce.

**Trade-off.** A weighted input cannot check two thresholds independently. With A24 at 24.96 V the circuit can tolerate VMID falling to about 6.70 V before tripping, versus 10.125 V nominal previously. Startup qualification and the cold hold remain essential. This model cannot promise clean switching at full output, with a partial midpoint fault, or during a hard collapse. Reject a prototype with chatter, a harmful transient or sustained wet output on rail loss.

## Startup and faults

- The 192 ngspice cases span two gain modes, 12/20/26 mA nominal loads, capacitor scaling, diode offsets, source voltages, delays and ramp rates. The lowest settled rail is 22.162 V before the 50 mV allowance. The largest modelled zero-signal output 10 µs after relay closure at 7.5 s is 2.18 mV. The model uses one idealised muted channel and a power-limited source. It excludes actual relay motion, boost switching, logic faults, converter protection and temperature.
- The longest modelled interval at the source power limit is 117 ms. A separate energy estimate gives 138 ms. The [HC132](https://www.ti.com/lit/ds/symlink/sn74hc132.pdf) timing screen gives 159–751 ms with a steady 4.75 V rail, assumed thresholds of 55% and 20%, leakage and the [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) fault output. **C11 must measure 3.80–5.17 µF effective** over the timing swing, temperature and age. At 65% of nameplate the fast estimate drops to 128 ms. Test startup, sustained faults and rapid restart.
- C8 can deliver 82 mJ into R7 with approximately 93 W initial power. C54 holds up to 37 mJ at the calculation voltage. Verify the [Vishay pulse curves](https://www.vishay.com/docs/20043/crcwhpe3.pdf), repetitive heating and continued converter contribution. The boost module lacks independent short protection.

## One complete DIY unit

**NZ$649.63** estimated including GST, delivery and filament with free printer access and owner labour. Only NZ$0.37 remains. The model retains the five-piece 47 µF lot with one spare and adds US$0.40 for C54. The precision resistors and timing parts are in unquoted lots. NZ$370.34 is based on allowances. A 10% increase in those allowances raises the total to NZ$686.66. Full factory panel population is estimated at NZ$658.29. Obtain a delivered quote before committing. Check a completed copy with `python3 quote.py path/to/copy.csv`.

## Rebuild the review

Use KiCad 9.0.2, its libraries and system Python bindings, plus ngspice 44.2. From the repository root use a clean working tree and an empty output directory. The design script regenerates both board files from C12 and C13, including the new R59 route. Preserve manual edits before regenerating.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c14_design.py
python3 verify_c14.py --review /tmp/c14-review --spice
cmp c14/checks.json /tmp/c14-review/checks.json
```

The verifier repeats earlier checks, compares old pad positions and routes, checks schematic parity, reads back copper, paste, mask and drills and verifies power artwork equality except the front silk and timestamps. Run `python3 c14_spice.py` only to refresh the stored sweep after reviewing model changes.
