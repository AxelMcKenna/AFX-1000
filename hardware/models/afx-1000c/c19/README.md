# AFX-1000C · C19 engineering review

**Hold fabrication.** The estimate for one complete DIY unit is **NZ$643.05** including GST and delivery. That leaves NZ$6.95 before the cap. Supplier pricing, part qualification and physical measurements remain open in the [acceptance record](TEST.md).

[Assembly map](assembly.html) · [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [Verification](checks.json) · [Orders](orders.csv) · [Quote form](quote.csv)

## What the builder gains

The controller factory fits both the MPR121 touch chip and AS5600 lever sensor. This removes the local 0.4 mm pitch touch-chip installation and custom stencil tab in C18. The 100 × 100 mm insert uses two copper layers. The C17 circuit, all 134 part locations, harness, case, spring lever, eight touch electrodes, processing and controls stay in place.

**This is still a skilled build.** The owner assembles the insert and power board. The 2 mm power IC requires controlled reflow and inspection. The cost assumes access to that equipment. Obtain a separate assembly price if needed.

Download [assembly.html](assembly.html) and open it locally in a browser. Search by reference or value and use **Show detail** for pad numbers. The map switches faces automatically. Flip the board left to right when the back appears. Its coordinates run from the top left of the displayed face. Use the factory positions file for placement machines.

| Job | Files to use | Before assembly |
| --- | --- | --- |
| C12 controller | [163 placements](../c12/controller/positions.csv) · [Factory BOM](../c12/controller/assembly-bom.csv) | Assemble two of five panels. Check U15 and U16 in the preview, all eight E pads under mask and the panel rotations. Exclude all 162-placement variants. |
| C19 insert | [KiCad project](audio/insert.kicad_pro) · [Parts](audio/bom.csv) · [Orientation](../c17/orientation.csv) | Look for C19 on the board and two copper files. Pad locations match C17. The archived orientation CSV uses negative Y down from the upper left. Check U34 pin 1 at lower right, U36 pin 1 at upper left and D24 stripe at A24. |
| C14 power | [PCB](../c14/power/power.kicad_pcb) · [Parts](../c14/power/bom.csv) | Separate power-only stencil using power-F_Paste.gbr. Check W.U1 and both HP resistor values. Inspect the paste print before heating. |
| Case and connections | [C12 fit guide](../c12/ASSEMBLY.md) · [Harness](../c12/harness.csv) | Start with fit coupons. Use the 163-placement steps. Leave tall parts off until sensor inspection. Check cable keying and lever movement before fitting the Seed. |
| Firmware | [C15 timing](../c15/firmware/Timing.h) · [Build record](../c15/firmware/build-check.json) | Verify the Seed3 65 MB bootloader on a fixture. Use the 12.5 s cold hold and 550 ms rearm. |

## What changed electrically

The C17 inner ground and 5 V planes are gone. Three separate branches at F1 feed the input amplifier, K1 and the range relays with their logic. The new feeds include a 1.2 mm K1 trunk and a 0.9 mm range trunk. Both faces carry ground fill with 118 additional stitching vias. The back fill forms one connected polygon covering about 89.5% of the footprint. Signal traces also occupy the back. It provides less shielding than a dedicated inner plane.

The checks compare every pad's position, size, drill, face and net to C17, the component values against the schematic and the exported paste and mask flash positions. There are 321 vias and 57 plated component holes. The board has 0.20 mm minimum trace and clearance rules, 0.30 mm via drills and 0.60 mm via lands. Retain 1.6 mm FR-4 and 1 oz copper on both faces. The embedded C17A schematic library intentionally preserves the circuit symbols.

A geometric check sums parallel overlaps per selected analogue and control net pair, separately for the same and opposite faces, at up to 1 mm projected centreline separation. The longest sum is 1.20 mm. SEND and HEARTBEAT have no such overlap with the selected audio or bias nets. This check excludes pads, crossings and angular coupling. The full net selection is in the inspection script.

### Relay load comparison

Incremental DC voltage drops in mV with all three coils energised. The [pin results](copper-mV.json) also give K1 alone and K2/K3 together. The [check report](checks.json) includes both resolutions for both layouts.

| Measurement | C17 four layers, 12 cells/mm | C19 two layers, 10 cells/mm | C19 two layers, 12 cells/mm |
| --- | ---: | ---: | ---: |
| Largest coil feed drop from F1.2 | 0.8663 | 5.3073 | 5.1038 |
| R500.1 reference divider feed from F1.2 | 0.6803 | 0.0358 | 0.0394 |
| U28 local supply loss including return | 0.8457 | 0.1796 | 0.1821 |
| U35 local supply loss including return | 0.9409 | 2.7355 | 2.7067 |
| J_AUD1.5 above J_PWR1.2 | 0.1933 | 0.1615 | 0.1605 |
| Largest ground difference between matching input and output | 0.0590 | 0.0745 | 0.0749 |

The separate amplifier branch reduces relay loading at the reference feed. Coil feed loss and input-to-output ground difference increase. The latter rises about 16 µV. These are board voltage drops. Audible noise, clicks and distortion require measurements.

Grid size matters on narrow diagonal traces. An initial 8 cells/mm trial on the development board missed real connections and was discarded. The solver requires every modelled pin to connect to its reference. Additional C19 +5 V runs at 16, 20 and 24 cells/mm give 0.043, 0.046 and 0.049 mV at R500.1 with both loads. Interpret this as roughly 0.04–0.05 mV. The largest coil feed drop stays below 5.4 mV in these trials.

The mesh uses the filled KiCad copper and four-times supersampled square cells. Each adjacent pair spans one sheet resistance. Assume 30 µm copper at 0.0193 mΩ·mm, 20 µm barrel plating, a 1.6 mm board and C17 inner planes 0.20 mm from the outer layers. Approximate SMD lands by bounding boxes, drilled lands as filled discs and barrels as vertical resistors at their centres. Apply 100 mA at K1 and 21 mA each at K2/K3 with Q1 and Q2 returns. Other loads stay constant. Source and return are ideal at F1.2 and J_PWR1.2. Finite grid, pad approximations and point contacts limit accuracy. The model excludes fuse, supply impedance, harness, transient currents, inductance, interference and thermal drift. The [C17 simulations](../c17/README.md) cover the common circuit with idealised components. They do not include the new board parasitics.

## One complete unit

| Assembly choice | Estimated delivered NZD |
| --- | ---: |
| Four-layer insert, factory fits both sensors with the current sourcing assumptions | 666.54 |
| C18 four-layer insert, owner fits U15 | 646.78 |
| C19 two-layer insert, factory fits both sensors | **643.05** |

The full-panel comparison changes one input in the [cost model](cost-check.json). The five-board insert lot moves from US$16 to **US$5 budgeted**. The [fabricator's starting prices](https://jlcpcb.com/pcb-fabrication/fr4-pcb) cannot confirm a job price. The 100 × 100 mm outline is nominal. Check the actual upload, drill count, copper, colour, finish and any processing charges. At unchanged prices elsewhere the insert lot can cost about US$8.25 before the NZ$650 limit.

The total includes all three five-board minimums, two assembled panels, bought part lots, filament, consumables and NZ$117.45 freight. The printer, tools and owner labour are free. USD costs use NZ$1.856944 per US dollar and 15% GST. **NZ$304.19 uses allowances.** A 10% increase in allowances brings the total to NZ$673.47. Confirm stock, minimums, rejects and checkout totals before relying on this estimate. Use a copy of [quote.csv](quote.csv), attach evidence to every group and run `python3 quote.py filled.csv` from this folder. Exit 0 requires a reported total strictly below NZ$650. Exit 1 means over or at the limit and exit 2 flags incomplete or invalid input. Review evidence separately.

## Reproduce the review

Use the [C15 build instructions](https://github.com/AxelMcKenna/AFX-1000/tree/model/afx-1000c/hardware/models/afx-1000c/c15#reproduction) for the application. The review archive includes timing and build records. A full repository checkout and pinned libDaisy build are required for the firmware. Resolve the SRAM execute permissions, library stub warnings and target bootloader checks before field use.

Use KiCad 9.0.2, system Python with pcbnew, Python 3.12, C++20 and the earlier revision dependencies. The optional mesh rerun uses NumPy, SciPy, Pillow and CVXOPT with CHOLMOD in the KiCad interpreter. The optional circuit rerun uses ngspice 44.2. Start at the repository root and use a new output directory.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 verify_c19.py --review /tmp/c19-review --spice --mesh
cmp c19/checks.json /tmp/c19-review/checks.json
for density in 16 20 24
do
  OPENBLAS_NUM_THREADS=1 /usr/bin/python3 c19_mesh.py c19/audio/insert.kicad_pcb "$density" /+5V
done
```

Without the two optional flags the verifier uses archived circuit tables and board-hash-matched mesh data. The editable insert PCB is the routing master. Use the factory-163 folder as a matched set. All outputs are for engineering review.
