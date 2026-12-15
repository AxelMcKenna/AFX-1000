# AFX-1000C · C24 power board

**Hold fabrication.** C24 addresses the eight low-power starts that exceeded the old timing limit. The one-unit DIY estimate is **NZ$681.95 including GST and delivery**. Quotes, independent review and physical validation are outstanding.

[Release record](TEST.md) · [Offline assembly map](assembly.html) · [Wiring checklist](wiring.html) · [Bench probe map](probes.svg) · [Order list](orders.csv) · [Assembly quote request](service.md) · [Quote sheet](quote.csv) · [Verification](checks.json)

## What to build together

| Assembly | Current files | Builder notes |
| --- | --- | --- |
| W · C24 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Parts](power/bom.csv) | 94 × 58 mm, two layers, 1.6 mm FR-4, 1 oz copper. Use the C24 power stencil and qualified reflow. Check U1 and U4 hidden joints. W.J4 takes four direct wires. |
| P · C21 controller | [PCB](../c21/controller/panel.kicad_pcb) · [Factory BOM](../c21/controller/assembly-bom.csv) · [Positions](../c21/controller/positions.csv) | 163 factory placements including both sensors. Fit all four removable XH plugs at the lid. |
| A · C19 stereo insert | [PCB](../c19/audio/insert.kicad_pcb) · [Parts](../c19/audio/bom.csv) | Retain all 134 parts, including the screened 1206L075/16WR at A.F1. Use [C15 timing](../c15/firmware/Timing.h) and the Seed3 65 MB. |
| Mechanical and wiring | [C20 tray and jack trial](../c20/README.md) · [C21 lead specification](../c21/README.md) · [C24 pin list](wires.csv) | All 21 connections retain their pin numbers. W.J3 pin 1 is now REG5. Never bridge it to STAR5. Leave W.J24 cavity 2 empty. Use C24 power and test instructions throughout. |

The 5.1 V supply still plugs into W.J1. The Seed, lamps and 24 V boost branch stay on the protected supply. W.U4 regulates only the 300 mA insert allocation. This keeps the extra switching current away from the controller cable and avoids routing the entire unit load through another converter. Audio gain, DSP, range switching, the lever, controls and firmware are unchanged. The new supply can introduce interference, including audible mixing products. Check the built unit before assuming equivalent audio performance.

## Why add a comparator

The 24 V converter draws high current while charging two reservoirs. A short circuit also draws high current. The circuit has to let a slow start finish and shut down a persistent fault. The [C23 latch](../c23/checks.json) used a logic gate to decide when to trip. Its switching threshold varied enough to cut off a valid start. C24 sets that threshold with two resistors and a comparator. The logic gate still remembers the fault.

![Startup and shutdown time comparison](timing.svg)

The [54-position PCB](power/power.kicad_pcb) keeps all 50 existing locations, the 220 µF W.C8 and 100 µF A.C54 reservoirs, both filter resistors and the C23 current settings. A smaller reservoir would have reduced the charging time and weakened ripple filtering. No new cable, mechanical change or firmware update is required. The assembly shop can fit all four new parts.

| Addition | Fit and function |
| --- | --- |
| W.U5 | [TLV7011DBVR](https://www.ti.com/lit/ds/symlink/tlv7011.pdf), push-pull, SOT-23-5. Pin 1 drives CLEAR_N at U3 pin 5. The open-drain TLV7021 is unsuitable here. |
| W.R19 and W.R20 | 100 kΩ from STAR5 to TIME_REF and 36.5 kΩ to ground, both 0603. The threshold tracks about 26.7% of STAR5. Check both values before soldering. |
| W.C19 | 100 nF X7R 25 V 0805 beside U5. Use the C24 paste file for all 47 top placements. |

**On start**, U3 waits for READY. R9 and R10 pull HOLD high. With TIME_IN above TIME_REF, U5 outputs high and the boost can run. **On overload**, W.U2 pulls FAULT_N low. HOLD falls through R10, with C11 referenced to STAR5. R14 limits input clamp current when the supply collapses. U5 switches low when TIME_IN falls below TIME_REF. U3 then latches BOOST_EN low even after FAULT_N releases. Verify that the actual circuit stays off until reset.

## Timing results

| Check | C23 | C24 |
| --- | ---: | ---: |
| Calculated trip window with ≤100 mV supply movement | 219–1,108 ms | 467–905 ms |
| [Normal starts at 1.308 W](startup.csv) exceeding the early limit | 0 / 192 | 0 / 192 |
| [Reduced starts at 0.999 W](reduced.csv) exceeding the early limit | 8 / 192 | 0 / 192 |
| Longest simulated period at the reduced limit | 257.30 ms | 257.31 ms |
| Estimated input energy over the longest continuous fault at 545 mA and 5.5 V | 3.32 J | 2.71 J |

The [time-domain model](comparator.cir) applies the ideal source power-limit signal to the RC network without waiting for fault deglitch. The smallest modelled comparator margin is **0.983 V** after allowing a 100 mV step and 40 mV input error. The separate energy calculation assumes full load throughout charging and includes W.C7. It gives 201.49 ms at 1.308 W and 417.80 ms at 0.999 W, leaving **49.47 ms** at reduced power.

The [64 continuous fault cases](fault.csv) give a comparator decision between 468.19 and 881.43 ms after assertion. These are behavioural simulations. The estimates exclude regulator dynamics, intermittent faults and repeated thermal retries. Prove actual startup and shutdown using the [bench sequence](TEST.md) and [paired trace checker](capture.py).

### Limits used

- The [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) uses W.R5 at 54.9 kΩ. The model rounds outwards to 420–545 mA, with 70% efficiency at 4.45 V and a 3.4 V stress case. The [module](https://www.pololu.com/product/5588) may stall or restart on a limited supply. The source-power calculation cannot rule that out.
- W.R10 stays 100 kΩ. Screen C11 at **4.15–5.17 µF effective**. Allow ±1.5% on R9, R10, R14 and R19, ±0.2% on R20, 1 µA each for FAULT leakage and the timing input path, 180 mV maximum FAULT low, 11 ms deglitch and 1 ms propagation allowance. Check the ±40 mV combined budget for comparator offset, hysteresis, reference bias and local ground error at actual voltage and temperature. The comparator table covers specific test conditions. Treat other conditions as unqualified.
- A 1 V supply step widens the modelled window to 344–1,858 ms. After a rapid restart, residual voltage across C11 can change it further. Hold for any failed or unmodelled condition. Do not use 2.71 J as a limit for repeated faults.
- The [TPS259474L](https://www.ti.com/lit/ds/symlink/tps25947.pdf) keeps W.R15 at 1.30 kΩ, ±0.2% total. The [288 DC cases](checks.json) give up to 2.179 A against a provisional 2.252–2.878 A trip range and 16.23 mV minimum operating margin. The ±12% threshold spread is an engineering assumption. Confirm both limits, temperature derating of the 2.5 A fuse and shutdown with the paired 3 A adapter.

## Supply and recovery

At a 4.845 V loaded input, [C21](../c21/checks.json) predicted 4.557 V at A.F1 output. The stereo board requires 4.77 V there to reserve distribution loss and keep the bias and supervisor margins. The same input with the regulated supply gives **4.833 V** at the low regulator corner including 20 mΩ extra resistance upstream. The [supply specification](https://datasheets.raspberrypi.com/power-supply/usb-c-power-supply-product-brief.pdf) does not guarantee the voltage at the receptacle under combined line, load and ripple conditions.

| Modelled case | At W.J1 | Input current | After A.F1 | At 24 V converter input |
| --- | ---: | ---: | ---: | ---: |
| Nominal regulation, full allocation | 5.100 V | 1.780 A | 4.960 V | 4.863 V |
| Low regulation, full allocation | 4.845 V | 1.838 A | 4.833 V | 4.564 V |
| Same with 290 mΩ A.F1 | 4.845 V | 1.838 A | 4.806 V | 4.564 V |
| Line rail charging, coils off, 30 mA display allowance | 4.845 V | 1.653 A | 5.118 V | 4.538 V |
| Same with full 350 mA display allocation | 4.845 V | 1.975 A | 5.116 V | 4.495 V |
| Recovery with both relay drivers active, full lighting and boost at limit | 4.845 V | 2.179 A | 5.076 V | 4.468 V |

**Limits of this result.** At 4.750 V the latch falls below its 4.5 V design floor. Increasing extra upstream resistance from 20 to 30 mΩ pulls the boost input below 4.45 V. Adding 100 mA on the Seed branch exceeds the breaker floor in recovery. Switching peaks, reservoir inrush and brownouts require measurements. The calculated boost voltage assumes W.U2 is conducting with 135 mΩ resistance. Once it actively limits current its output can fall further. Confirm that W.A1 actually starts under current limit. During normal cold boot the matrix is initialised black and audio permission waits 12.5 seconds.

### Regulator

- The [TPS63000DRCR](https://www.ti.com/lit/ds/symlink/tps63000.pdf) uses forced PWM with PS/SYNC and EN tied to filtered VINA. R16 and C17 filter that supply. R17 and R18 set 5.047 V nominal. C18 gives a 2.21 µs feedforward time constant. Check R17 before applying power. A disconnected feedback path can cause excessive voltage.
- The [FXL0420-2R2-M drawing, pages 5 and 8](https://datasheet.lcsc.com/datasheet/pdf/cdeaf11c37761d852f97ebb5746bffdf.pdf) specifies a 5.2 mm outside span, 2.2 mm gap and 2.5 mm pad width. The KiCad land pattern bears another manufacturer's name. Fit the specified Cjiang part. Both switch traces are 4.22 mm on the front with no vias. Confirm U4 pin 1 at the upper left and paste on the split centre pad.
- The [DC calculation](checks.json) uses the [C21 return network](../c21/README.md) with [new C24 carrier copper](copper.json). It iterates regulator input current with 80% assumed efficiency, 3 mA overhead, a 210 µA divider and 2 mA for the latch and 100 µA for the comparator and divider. Nominal efficiency is modelled at 90%. Budget 495–505 mV feedback, ±0.2% per resistor, ±100 nA input error and ±1% combined line and load allowance. The resulting 4.927–5.170 V range excludes dynamic ripple. Estimated U4 conversion loss reaches 0.403 W.

The settled rail remains at least 22.162 V in the model with 0.664 s cold-hold slack. The reservoirs and signal path are unchanged. The simulations establish no measured noise, thermal or distortion result.

## One complete DIY build

| Item | NZD including GST |
| --- | ---: |
| Existing parts, controller assembly, materials and delivery | 648.06 |
| [One comparator](https://www.ti.com/product/TLV7011/part-details/TLV7011DBVR), TI 1–99 listing at US$0.869 | 1.86 |
| Additional parcel allowance of US$15 | 32.03 |
| **Estimated total** | **681.95** |

The [order list](orders.csv) draws R19 and R20 from the loose audio lots and C19 from the ceramic allowance. Confirm minimums, price, availability and freight. NZ$327.16 of the [estimate](cost-check.json) is provisional, including NZ$149.48 for all delivery. A 10% allowance increase gives NZ$714.67. If U5 ships with an existing order at the same price, the estimate falls to NZ$649.92. **NZ$650 is a target.**

Free printer access, paid filament, existing tools and skilled owner assembly of the power and audio boards are assumed. For an easier build, request [assembly and hidden-joint inspection](service.md). If the service includes its own stencil, start at NZ$675.54 plus service and any extra freight. Count any bundled material once. The [quote checker](quote.py) requires evidence for all ten groups, including zero-cost work. It cannot verify claims or authorise a purchase.

## Reproduce the checks

Use the [C21 toolchain](../c21/README.md) and a fresh output folder. The C24 PCB is the editable routing master. `python3 c24_design.py` rebuilds the schematic and parts list. `python3 c24_build.py` generates the orders and wiring, and `/usr/bin/python3 c24_inspect.py --save` updates the locator and placement table. The optional flags repeat the numerical runs. Without them the verifier checks the stored records and PCB fingerprints.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c24.py --review /tmp/c24-review --mesh --spice
cmp c24/checks.json /tmp/c24-review/checks.json
python3 c24/capture.py --test
python3 c24/quote.py /path/to/completed-quote.csv
```
