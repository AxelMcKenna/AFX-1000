# AFX-1000C · C22 power board

**Hold fabrication.** C22 addresses the C21 undervoltage problem with a regulator dedicated to the stereo insert. The DIY estimate for one unit is **NZ$648.06 including GST and delivery**. This is a routed engineering candidate. Startup, noise, thermal behaviour, physical fit, delivered cost and independent acceptance remain open.

[Release record](TEST.md) · [Offline assembly map](assembly.html) · [Wiring checklist](wiring.html) · [Order list](orders.csv) · [Assembly quote request](service.md) · [Quote sheet](quote.csv) · [Verification](checks.json)

## What to build together

| Assembly | Current files | Builder notes |
| --- | --- | --- |
| W · C22 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Parts](power/bom.csv) | 94 × 58 mm, two layers, 1.6 mm FR-4, 1 oz copper. Use the C22 power stencil and qualified reflow. Check U1 and U4 hidden joints. W.J4 takes four direct wires. |
| P · C21 controller | [PCB](../c21/controller/panel.kicad_pcb) · [Factory BOM](../c21/controller/assembly-bom.csv) · [Positions](../c21/controller/positions.csv) | 163 factory placements including both sensors. Fit all four removable XH plugs at the lid. |
| A · C19 stereo insert | [PCB](../c19/audio/insert.kicad_pcb) · [Parts](../c19/audio/bom.csv) | Retain all 134 parts, including the screened 1206L075/16WR at A.F1. Use [C15 timing](../c15/firmware/Timing.h) and the Seed3 65 MB. |
| Mechanical and wiring | [C20 tray and jack trial](../c20/README.md) · [C21 lead specification](../c21/README.md) · [C22 pin list](wires.csv) | All 21 connections retain their pin numbers. W.J3 pin 1 is now REG5. Never bridge it to STAR5. Leave W.J24 cavity 2 empty. Use C22 power and test instructions throughout. |

The 5.1 V supply still plugs into W.J1. The Seed, lamps and 24 V boost branch stay on the protected supply. W.U4 regulates only the 300 mA insert allocation. This keeps the extra switching current away from the controller cable and avoids routing the entire unit load through another converter. Audio gain, DSP, range switching, the lever, controls and firmware are unchanged. The new supply can introduce interference, including audible mixing products. Check the built unit before assuming equivalent audio performance.

## Why change the power board

At a 4.845 V loaded input, [C21](../c21/checks.json) predicted 4.557 V at A.F1 output. The stereo board requires 4.77 V there to reserve distribution loss and keep the bias and supervisor margins. The same input now gives **4.833 V** at the low regulator corner including 20 mΩ extra resistance upstream. The [supply specification](https://datasheets.raspberrypi.com/power-supply/usb-c-power-supply-product-brief.pdf) does not guarantee the voltage at the receptacle under combined line, load and ripple conditions.

| Modelled case | At W.J1 | Input current | After A.F1 | At 24 V converter input |
| --- | ---: | ---: | ---: | ---: |
| Nominal regulation, full allocation | 5.100 V | 1.780 A | 4.960 V | 4.863 V |
| Low regulation, full allocation | 4.845 V | 1.838 A | 4.833 V | 4.565 V |
| Same with 290 mΩ A.F1 | 4.845 V | 1.838 A | 4.806 V | 4.565 V |
| Line rail charging, coils off, 30 mA display allowance | 4.845 V | 1.703 A | 5.119 V | 4.523 V |
| Same with full 350 mA display allocation | 4.845 V | 2.025 A | 5.116 V | 4.480 V |

**Two cases still fail.** At 4.750 V the latch falls below its 4.5 V design floor. Forcing maximum boost current with full LED and insert loads draws 2.229 A, above the estimated 2.048 A low breaker threshold. During normal cold boot the matrix is initialised black and audio permission waits 12.5 seconds. A recovery or fault can occur with lights active. Verify that the breaker either supplies valid loads or disconnects safely. Keep the existing current protection.

### Regulator and startup

- The [TPS63000DRCR](https://www.ti.com/lit/ds/symlink/tps63000.pdf) uses forced PWM with PS/SYNC and EN tied to filtered VINA. R16 and C17 filter that supply. R17 and R18 set 5.047 V nominal. C18 gives a 2.21 µs feedforward time constant. Check R17 before applying power. A disconnected feedback path can cause excessive voltage.
- The [FXL0420-2R2-M drawing, pages 5 and 8](https://datasheet.lcsc.com/datasheet/pdf/cdeaf11c37761d852f97ebb5746bffdf.pdf) specifies a 5.2 mm outside span, 2.2 mm gap and 2.5 mm pad width. The KiCad land pattern bears another manufacturer's name. Fit the specified Cjiang part. Both switch traces are 4.22 mm on the front with no vias. Confirm U4 pin 1 at the upper left and paste on the split centre pad.
- The [DC calculation](checks.json) uses the [C21 return network](../c21/README.md) with [C22 carrier copper](copper.json). It iterates regulator input current with 80% assumed efficiency, 3 mA overhead, a 210 µA divider and 2 mA for the latch. Nominal efficiency is modelled at 90%. Budget 495–505 mV feedback, ±0.2% per resistor, ±100 nA input error and ±1% combined line and load allowance. The resulting 4.927–5.170 V range excludes dynamic ripple. Estimated U4 conversion loss reaches 0.402 W.
- Allow 465–595 mA for the [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) using 49.9 kΩ and ±1.5% including drift. At 4.45 V and 70% efficiency, the model caps boost power at 1.448 W. The [192 line startup cases](startup.csv) give at most 130.3 ms power limited, at least 22.162 V settled and 0.664 s cold-hold slack. The separate energy estimate gives 162.6 ms against an estimated 173.5 ms earliest latch. Screen **C11 at 4.15–5.17 µF effective**. These runs model line startup. They exclude U4 control dynamics, initial inrush, thermal limiting and radiated or conducted noise.

## Cost and reproduction

The [order list](orders.csv) adds [one U4](https://www.lcsc.com/product-detail/C24966.html), [five L1](https://www.lcsc.com/product-detail/C167206.html) and [five R18](https://www.lcsc.com/product-detail/C2075338.html) at a combined NZ$5.01. Five C15850 capacitors and R16/R17 come from existing loose lots. Include C17/C18 with the matching 0805 audio capacitor purchases. The [estimate](cost-check.json) retains free printer access, paid filament, existing tools, owner assembly and NZ$117.45 freight. NZ$295.13 remains allowances. A 10% increase in these allowances gives NZ$677.57. **NZ$650 is a flexible target.** The [quote checker](quote.py) requires all ten groups, including evidence for zero-cost work. It reports the difference from the target. It cannot validate supplier claims or authorise a purchase.

For an easier first build, have a qualified shop assemble the [43 front positions](service.csv) and inspect the hidden joints at U1 and U4. Use the [quote request](service.md) to compare options. With the separate NZ$6.41 stencil replaced by one in the service fee, start at NZ$641.65 plus the delivered service cost. The DIY price assumes the builder already has reflow and inspection capability. Professional service is unpriced.

Use the [C21 toolchain](../c21/README.md) from the repository root with a fresh output folder. The power PCB is the editable routing master. The optional flags repeat the numerical extractions and circuit simulations. Without them the verifier checks the archived tables and PCB hashes.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c22.py --review /tmp/c22-review --mesh --spice
cmp c22/checks.json /tmp/c22-review/checks.json
python3 c22/quote.py /path/to/completed-quote.csv
```
