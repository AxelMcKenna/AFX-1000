# AFX-1000C · C30 stereo insert and build guide

**Hold PCB orders and powered use.** C30 changes the relay logic IC so the 3.3 V permission signal can be present when the insert loses its 5 V supply. The input has a documented voltage range independent of the supply. **Operation of the relay logic below 4.50 V remains unqualified.** Electrical, audio, thermal and fit measurements, supply checks and independent reviews are outstanding.

[Assembly map](assembly.html) · [Relay probes](relay.svg) · [Wiring](../c29/wiring.html) · [Orders](orders.csv) · [Quote sheet](quote.csv) · [Checks](checks.json) · [Release record](TEST.md)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C30 stereo | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [BOM](audio/bom.csv) | 100 × 100 mm. Fit **TI SN74AHCT14DR** at A.U35. Verify the AHCT14 marking and reel. Pin 1 is upper left at X 64.525, Y 58.190 mm from the top left. |
| W · C29 power | [PCB](../c29/power/power.kicad_pcb) · [BOM](../c29/power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 91 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](../c29/wires.csv), four removable lid plugs, Seed3 65 MB and [C15 timing](../c15/firmware/Timing.h). Use the [C29 supply calculations and limitations](../c29/README.md) for W. C30 supersedes its insert, assembly map, parts order, quote and acceptance instructions.

The insert retains all 134 placements. The comparison with C19 covers every track, via and pad. Both copper faces, solder masks, paste layers, edge cuts and both drill files match after removing export timestamps. The revision legend and U35 value changed. Make no changes to wiring or DSP. Verify switching noise and audio behaviour with the actual part.

## What D28 does

A.U24 pin 9 drives RELAY_PERMISSION after the two qualifying heartbeat edges. It feeds A.U35 pin 1 and the Seed input through A.J_BP2.3 and P.J6.3. The [firmware](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/firmware/BoardIO.h) configures that GPIO as an input with a pull-down in the AFX_C09 profile. D28 reports the latch. Measure both K1 poles to establish actual transfer.

A.U35 uses two Schmitt inverters to drive Q1 through R30. A.U27 can pull the gate down independently when 3.3 V fails. A.R29 is a shunt pull-down. There is no series resistor between U24 and U35.

| Review item | Result and limits |
| --- | --- |
| Part selection | [TI SCLS246T](https://www.ti.com/lit/ds/symlink/sn74ahct14.pdf) sections 5 and 6 specify the SOIC-14 pins, 4.5–5.5 V operating supply, 0–5.5 V input and ±1 µA input current with VI at 0 or 5.5 V across VCC from 0 to 5.5 V. Measure actual 3.3 V input current, intermediate rails and leakage into the disabled supply. The endpoint specification alone cannot prove isolation. |
| Powered input | For low ≤0.20 V and high ≥2.70 V at U24.9, reserve 0.10 V for ground difference, noise and uncertainty. The remaining margins to 0.50 V falling and 2.10 V rising thresholds are 0.20 and 0.50 V. Verify the assumed levels with D28 connected. |
| Floating permission | With ≤5 µA total source leakage, 47 kΩ +1.5%, 150 pF and no credit for the Seed pull-down, the final value is 0.239 V or less. Discharge from 3.6 V to 0.4 V takes up to 21.73 µs in this model. Check cable capacitance, pulls and active backfeed separately. |
| Q1 control | Assuming 1.5% total resistor variation, 2 µA gate-node leakage, 3.8 V high and 0.1 V settled low, the calculated gate levels are ≥3.426 V and ≤0.110 V. The worst static U27 clamp load is 0.561 mA rounded up. Measure the actual gate, coil current, flyback and contact timing. |

## Brownout gap

The [TPS3808G18](https://www.ti.com/lit/ds/symlink/tps3808.pdf) at U26 watches the 5 V rail through R57 and R58. With ±0.2% resistors, ±2 µA assumed sense current, ±1.5% threshold accuracy and 2.5% maximum hysteresis, the latest falling trip is **4.351 V** and the highest rising trip is **4.639 V**. U35 can therefore leave its guaranteed range about **149 mV** before U26 asserts, even before propagation and relay release delays. The original HCT stage also relied on a 4.5 V minimum.

Changing only the divider cannot guarantee a falling trip by 4.50 V and a rising trip by 4.75 V over that full tolerance range. Ideal resistors and zero bias would still require 4.50 × 1.015 × 1.025 ÷ 0.985 = 4.753 V. The [TPS3808E](https://www.ti.com/lit/ds/symlink/tps3808e.pdf) has the same limiting spread.

**Study only.** A [TPS389001](https://www.ti.com/lit/ds/symlink/tps3890.pdf) with 9.09 kΩ and 3.01 kΩ gives calculated limits of 4.562–4.723 V at ±0.2%, ±100 nA, ±1% threshold and 0.825% maximum hysteresis. That leaves only 62 mV on shutdown and 27 mV on restart before ground, noise or delay allowances. Its WSON footprint, pins and timing circuit differ. Do not fit it to C30. The supervisor and the existing U27 reset clamp need a joint review including loss of power to either monitor.

The [C29 stress results](../c29/transient.csv) still apply to the supply model. A 15 Ω running load stayed powered in eight of eight cases. At 158 mA during initial charging four of eight starts tripped. Retain the 125 mA charging-load screen and 300 mA operating budget. Measure additional U35 supply current at intermediate input voltages. The C29 simulation does not include the new device's transient current.

## Cost for one DIY build in New Zealand

| Change | NZD including GST |
| --- | ---: |
| Prior purchases including minimum lots and delivery allowances | 758.59 |
| Remove the five-piece HCT lot | −2.93 |
| One [SN74AHCT14DR](https://www.ti.com/product/SN74AHCT14/part-details/SN74AHCT14DR) at US$0.471 for 1–99 | 1.01 |
| **Estimate** | **756.67** |

This assumes U35 ships in the existing TI parcel. Check cut-tape availability, exchange rate and delivery at checkout. The estimate includes free printer access, purchased filament, existing tools and owner labour. NZ$370.45 is provisional, including NZ$172.48 freight. A 10% increase in allowances gives NZ$793.72. Professional assembly and hidden-joint inspection remain unpriced. With a service-supplied power stencil, start at NZ$750.26 plus service and any additional shipping. Confirm W.U5 and W.U15 availability. NZ$650 is a flexible target.

## Reproduction

Use the C21 toolchain and a fresh output directory. The default run checks the stored mesh and transient data. Add `--mesh --spice` to recompute those numerical runs. The sequence checker self-test uses synthetic inputs only.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c30.py --review /tmp/c30-review
cmp c30/checks.json /tmp/c30-review/checks.json
python3 c30/sequence.py --test
python3 c30/quote.py /path/to/completed-quote.csv
```
