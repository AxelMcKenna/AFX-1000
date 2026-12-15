# AFX-1000C · C23 power board

**Hold fabrication.** C23 changes three resistors to keep the input breaker from tripping during recovery. It retains the dedicated supply for the stereo insert. The DIY estimate for one unit is **NZ$648.06 including GST and delivery**. This is a routed engineering candidate. Startup, noise, thermal behaviour, physical fit, delivered cost and independent acceptance remain open.

[Release record](TEST.md) · [Offline assembly map](assembly.html) · [Wiring checklist](wiring.html) · [Order list](orders.csv) · [Assembly quote request](service.md) · [Quote sheet](quote.csv) · [Verification](checks.json)

## What to build together

| Assembly | Current files | Builder notes |
| --- | --- | --- |
| W · C23 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [Parts](power/bom.csv) | 94 × 58 mm, two layers, 1.6 mm FR-4, 1 oz copper. Use the C23 power stencil and qualified reflow. Check U1 and U4 hidden joints. W.J4 takes four direct wires. |
| P · C21 controller | [PCB](../c21/controller/panel.kicad_pcb) · [Factory BOM](../c21/controller/assembly-bom.csv) · [Positions](../c21/controller/positions.csv) | 163 factory placements including both sensors. Fit all four removable XH plugs at the lid. |
| A · C19 stereo insert | [PCB](../c19/audio/insert.kicad_pcb) · [Parts](../c19/audio/bom.csv) | Retain all 134 parts, including the screened 1206L075/16WR at A.F1. Use [C15 timing](../c15/firmware/Timing.h) and the Seed3 65 MB. |
| Mechanical and wiring | [C20 tray and jack trial](../c20/README.md) · [C21 lead specification](../c21/README.md) · [C23 pin list](wires.csv) | All 21 connections retain their pin numbers. W.J3 pin 1 is now REG5. Never bridge it to STAR5. Leave W.J24 cavity 2 empty. Use C23 power and test instructions throughout. |

The 5.1 V supply still plugs into W.J1. The Seed, lamps and 24 V boost branch stay on the protected supply. W.U4 regulates only the 300 mA insert allocation. This keeps the extra switching current away from the controller cable and avoids routing the entire unit load through another converter. Audio gain, DSP, range switching, the lever, controls and firmware are unchanged. The new supply can introduce interference, including audible mixing products. Check the built unit before assuming equivalent audio performance.

## Three changes on W

Keep all 50 positions. Use the C23 [parts list](power/bom.csv), [shop placement list](service.csv), [schematic](power/power.kicad_sch), PCB and map together. R5, R10 and R15 are 0805. Check their values before soldering. The other 47 entries, copper, paste, holes and harness are unchanged from C22.

| Part | Previous | C23 | Why |
| --- | ---: | ---: | --- |
| W.R5 | 49.9 kΩ | **54.9 kΩ, 1%** | Reduce peak boost charging current. Allow ±1.5% total including drift. |
| W.R10 | 75 kΩ | **100 kΩ, 1%** | Allow extra charging time. Same part as R11. Allow ±1.5% total. |
| W.R15 | 1.43 kΩ | **1.30 kΩ, 0.1%** | Raise the main electronic breaker setting from 2.33 to 2.565 A nominal. Allow ±0.2% total. |

[The previous calculation](../c22/checks.json) put the simultaneous full load and boost current limit at 2.229 A against an estimated minimum trip of 2.048 A. **Changing R15 alone leaves only 1.5 mV of boost margin on the coarser grid.** Changing R5 alone leaves too little startup time. The three changes together predict at most **2.179 A** against a **2.252 A** estimated minimum, with 16.35 mV remaining at the weakest rail. The [288 full-load calculations](checks.json) vary input voltage, regulator setting, fuse resistance, grid resolution, contacts, upstream losses and boost demand. They retain 350 mA for the lamps and 851 mA for the Seed branch. No brightness, effect or processor limit was added.

The higher breaker setting and longer fault delay let more fault energy through. Check these before authorising a build. The [TPS259474L](https://www.ti.com/lit/ds/symlink/tps25947.pdf) calculation uses equation 5 and an assumed ±12% threshold range. The 1.30 kΩ point lacks tabulated limits. Confirm the actual 2.252–2.878 A screen, fast trip, input droop, latch-off and restart with the paired 3 A adapter. ITIMER is still open. Retain the 2.5 A fuse and check its temperature derating at the modelled 1.858 A maximum steady load. A 3 A source cannot guarantee that this fuse opens on a fault.

## Supply and recovery

At a 4.845 V loaded input, [C21](../c21/checks.json) predicted 4.557 V at A.F1 output. The stereo board requires 4.77 V there to reserve distribution loss and keep the bias and supervisor margins. The same input with the regulated supply gives **4.833 V** at the low regulator corner including 20 mΩ extra resistance upstream. The [supply specification](https://datasheets.raspberrypi.com/power-supply/usb-c-power-supply-product-brief.pdf) does not guarantee the voltage at the receptacle under combined line, load and ripple conditions.

| Modelled case | At W.J1 | Input current | After A.F1 | At 24 V converter input |
| --- | ---: | ---: | ---: | ---: |
| Nominal regulation, full allocation | 5.100 V | 1.780 A | 4.960 V | 4.863 V |
| Low regulation, full allocation | 4.845 V | 1.838 A | 4.833 V | 4.565 V |
| Same with 290 mΩ A.F1 | 4.845 V | 1.838 A | 4.806 V | 4.565 V |
| Line rail charging, coils off, 30 mA display allowance | 4.845 V | 1.653 A | 5.119 V | 4.538 V |
| Same with full 350 mA display allocation | 4.845 V | 1.975 A | 5.116 V | 4.495 V |
| Recovery with both relay drivers active, full lighting and boost at limit | 4.845 V | 2.179 A | 5.076 V | 4.468 V |

**Limits of this result.** At 4.750 V the latch falls below its 4.5 V design floor. Increasing extra upstream resistance from 20 to 30 mΩ pulls the boost input below 4.45 V. Adding 100 mA on the Seed branch exceeds the breaker floor in recovery. Switching peaks, reservoir inrush and brownouts require measurements. The calculated boost voltage assumes W.U2 is conducting with 135 mΩ resistance. Once it actively limits current its output can fall further. Confirm that W.A1 actually starts under current limit. During normal cold boot the matrix is initialised black and audio permission waits 12.5 seconds.

### Regulator

- The [TPS63000DRCR](https://www.ti.com/lit/ds/symlink/tps63000.pdf) uses forced PWM with PS/SYNC and EN tied to filtered VINA. R16 and C17 filter that supply. R17 and R18 set 5.047 V nominal. C18 gives a 2.21 µs feedforward time constant. Check R17 before applying power. A disconnected feedback path can cause excessive voltage.
- The [FXL0420-2R2-M drawing, pages 5 and 8](https://datasheet.lcsc.com/datasheet/pdf/cdeaf11c37761d852f97ebb5746bffdf.pdf) specifies a 5.2 mm outside span, 2.2 mm gap and 2.5 mm pad width. The KiCad land pattern bears another manufacturer's name. Fit the specified Cjiang part. Both switch traces are 4.22 mm on the front with no vias. Confirm U4 pin 1 at the upper left and paste on the split centre pad.
- The [DC calculation](checks.json) uses the [C21 return network](../c21/README.md) with [unchanged C22 carrier copper](../c22/copper.json). It iterates regulator input current with 80% assumed efficiency, 3 mA overhead, a 210 µA divider and 2 mA for the latch. Nominal efficiency is modelled at 90%. Budget 495–505 mV feedback, ±0.2% per resistor, ±100 nA input error and ±1% combined line and load allowance. The resulting 4.927–5.170 V range excludes dynamic ripple. Estimated U4 conversion loss reaches 0.403 W.

### Startup and fault timing

The [TPS2553](https://www.ti.com/lit/ds/symlink/tps2553.pdf) equations give 425–540 mA. Use an outward allowance of 420–545 mA. At 4.45 V and 70% efficiency, the source model limits line power to 1.308 W. The [192 startup cases](startup.csv) give at most 153.55 ms power limited, at least 22.162 V settled and 0.664 s cold-hold slack. A separate reservoir calculation including C7 gives 201.49 ms. The simulations exclude converter control dynamics, initial inrush, thermal limiting and noise.

Screen **C11 at 4.15–5.17 µF effective**. It sits between STAR5 and HOLD. Its voltage persists across a supply step. The [timing check](checks.json) uses 20–55% falling thresholds for the [HC132](https://www.ti.com/lit/ds/symlink/sn74hc132.pdf), ±1 µA input leakage, 1 µA FAULT leakage, 180 mV maximum low level, and up to 11 ms deglitch. For an initially settled capacitor and a local supply excursion of at most 100 mV, the estimated trip window is **219–1,108 ms**. That leaves 17.9 ms against the reservoir estimate. Continuous current at 545 mA from 5.5 V for the long limit could admit **3.32 J** at the branch input, in addition to stored energy. Check heating and protection in the actual assembly.

**Reduced-power stress test failed the timing screen in 8 of 192 cases.** A current-limited W.U2 can leave the [boost module](https://www.pololu.com/product/5588) with reduced input voltage. The [second run](reduced.csv) uses 0.999 W, rounding down 3.4 V × 420 mA × 70%. The longest interval at the power limit was 257.3 ms, 37.9 ms past the earliest calculated trip. All eight cases had 120% capacitance, 24.96 V target, 20 ms ramp and 26 mA load. The source model has no latch, so settled values after a possible trip cannot count as passes. These stress cases establish sensitivity to available power. The failure rate in hardware is unknown. Check actual startup current and the [paired scope captures](TEST.md) before clearing this hold.

A 1 V adverse step can bring the earliest estimate down to 174 ms. With that excursion the late bound no longer holds. Test repeated and intermittent faults separately. Rapid restart can retain charge on C11. Record HOLD and STAR5 together before declaring recovery reliable.

## Cost and reproduction

The estimate carries the three changed values within the existing NZ$6.41 power passives allowance, pending a real quote. The [order list](orders.csv) retains [one U4](https://www.lcsc.com/product-detail/C24966.html), [five L1](https://www.lcsc.com/product-detail/C167206.html) and [five R18](https://www.lcsc.com/product-detail/C2075338.html) at a combined NZ$5.01. Five C15850 capacitors and R16/R17 come from existing loose lots. Include C17/C18 with the matching 0805 audio capacitor purchases. The [estimate](cost-check.json) retains free printer access, paid filament, existing tools, owner assembly and NZ$117.45 freight. NZ$295.13 of this estimate is provisional. A 10% increase in these allowances gives NZ$677.57. **NZ$650 is a flexible target.** The [quote checker](quote.py) requires all ten groups, including evidence for zero-cost work. It reports the difference from the target. It cannot validate supplier claims or authorise a purchase.

For an easier first build, have a qualified shop assemble the [43 front positions](service.csv) and inspect the hidden joints at U1 and U4. Use the [quote request](service.md) to compare options. With the separate NZ$6.41 stencil replaced by one in the service fee, start at NZ$641.65 plus the delivered service cost. The DIY price assumes the builder already has reflow and inspection capability. Professional service is unpriced.

Use the [C21 toolchain](../c21/README.md) from the repository root with a fresh output folder. The C22 power PCB is the routing master. Run `python3 c23_design.py` then `/usr/bin/python3 c23_inspect.py --save` to regenerate C23 from that board. Verification compares the entire board against the permitted text and value changes. The optional flags repeat the numerical extractions and circuit simulations. Without them the verifier checks the archived tables and PCB hashes.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c23.py --review /tmp/c23-review --mesh --spice
cmp c23/checks.json /tmp/c23-review/checks.json
python3 c23/capture.py --test
python3 c23/quote.py /path/to/completed-quote.csv
```
