# C47B · Stereo insert with shared resistor load

**Engineering evaluation only. Hold orders, fabrication, flashing and powered use.** C47B spreads the heat from a shorted gain relay across four resistors. It keeps the C45B S2 power hardware, C21 controller, C44 firmware profile, mounting holes and harness. The [C46-M1 baseline](../c46/README.md) remains available for comparison.

[Unpowered fit trial](mechanical/README.md) · [Rear RCA guide](mechanical/leads.svg) · [Interactive assembly map](assembly.html) · [Stereo schematic](audio/insert.kicad_sch) · [Stereo board](audio/insert.kicad_pcb) · [Inspection card](probes.svg) · [Contact diagram](relays.svg) · [Parts to buy](orders.csv) · [Verification results](checks.json)

![C47B assembly locations and winding measurement points](probes.svg)

## Decision

C47B supersedes [C47](https://github.com/AxelMcKenna/AFX-1000/tree/249e8faacf290939bb594f3dc924748983a245de/hardware/models/afx-1000c/c47). **Use the B placement file and inspection card together.** Both strings have rotated and exchanged locations. The measurement points have moved.

A shorted K3 winding can leave about **343 mW** in the ballast without guaranteed shutdown. C46-M1 concentrated it in one resistor. C47 and C47B limit each of four devices to **85.75 mW** in that model. Total heating in the area is unchanged. Temperature and enclosure safety still need measurements, especially near the input circuitry and Q2.

R541 and R543 form one 164 Ω path. R544 and R545 form another. The two paths connect in parallel from K3 pin 8 to Q2 pin 3. Both intermediate connections are private. Each part is a Vishay **CRCW120682R0FKEAHP**. The effective resistance stays at 82 Ω nominal, with the same 80.36–83.64 Ω operating screen. K3 stays TE IM21GR, pin 1 positive. **R542 belongs to the incoming supply and is 1.50 kΩ.**

The [one-unit estimate](orders.csv) stays **NZ$873.85**, including 15% GST, delivery allowances, minimums and paid filament with free printer access. The existing ten-piece NZ$2.37 pack supplies all four parts. Three more placements add six solder joints. The estimate assumes DIY insert assembly and excludes labour, tools, professional inspection and rework. Recheck quotes, availability and any assembly fee before committing.

## What the checks cover

| Item | C46-M1 | C47B |
| --- | ---: | ---: |
| Insert SMT positions | 122 | 125 |
| Paste openings | 323 | 329 |
| Maximum power per ballast part, intact circuit in sampled cases | 43.30 mW | 11.12 mW |
| Maximum per ballast part with K3 shorted | 342.99 mW | 85.75 mW |
| Lowest modelled supply across K3 plus ballast | 4.8068 V | 4.8060 V |
| Estimated minimum hot pickup margin in coupled trials | 223.0 mV | 222.6 mV |
| Remaining current with both coils on and other insert loads ≤25.5 mA | 7.88 mA | 7.88 mA |

## Relay routing

![C47 and C47B projected front copper relative to the left input and feedback](routing.svg)

The [layout check](../c47_spacing.py) projects the front resistor pads onto the rear input trace. The previous layout placed two pads over IN_L. C47B leaves a minimum **0.35 mm** gap in plan view. The input still passes under the two upper resistor bodies. One 0.30 mm trace crosses the input at right angles, now GAIN_LOW at x = 43.5 mm. The drawing shows selected nets only. Copper on opposite faces is separated by dielectric. The concern here is coupling.

The relay bank previously ran parallel for **7.34 mm** within 2 mm of the long vertical FB_L trace, measured between trace centres. That length is now **zero**. The [native comparison](../c47_inspect.py) also checks the other pads, all 304 vias and routed tracks outside the four affected nets against C46-M1. The audio traces have not moved. Ground fills were regenerated.

The new GAIN_LOW route passes beside C35 and the Q2 gate. Check for unintended Q2 switching during startup, shutdown and range changes. On a qualified fixture capture both outputs, the Q2 gate and relay drive together. Compare silent-input peaks, settling and channel noise in both ranges. Repeat with the display active. These geometry checks cannot predict audible clicks or certify channel performance.

## Supply margin

The [supply calculation](../c46_dc.py) uses [C47B copper](copper.json) at two resolutions. To bound extra resistive loss, it sends the full K3 current down each string in turn and uses the largest path drop. Intermediate current splits are bounded by linearity. The [four-state summary of 4,608 cases](current.csv) and [60 coupled trials](hot.csv) use the [C46 supply assumptions](../c46/CURRENT.md#reproduce-the-calculation). The [display sensitivity](display.csv) still warrants the [audio scan check](../c46/SCAN.md). No captures or physical relay measurements are represented here.

## Single faults

[3,520 calculated cases](faults.csv) cover eleven states, all sixteen independent ±2% resistor combinations, two winding resistance endpoints, five winding temperatures and 4.75 or 5.25 V across the combination. Extrema in a row may occur in different trials. The 85.75 mW ceiling also follows directly from the series pair. With a shorted winding, one resistor dissipates V²R₁/(R₁+R₂)², at most V²/(4R₂) for any positive R₁. The upper supply is 5.25 V and the other part is at least 80.36 Ω.

| Fault | What to look for | Why it matters |
| --- | --- | --- |
| K3 winding short | Up to 129.37 mA including K1 and other 5 V loads | Overlaps the supply trip range. Continuous heat is possible. |
| One open part or joint | Bank near 164 Ω | Estimated hot pickup margin falls as low as −583 mV. A commanded range change can fail. |
| One shorted part | Bank near 55 Ω | Remaining resistance limits drive but K3 can still see 4.31 V. Reject. |
| Bridge across the whole bank | Near zero Ω | The coil can see the full supply. No shutdown can be assumed. |

Do not induce faults on a powered insert. A separate qualification coupon must reproduce the new spacing, copper and airflow to assess the combined thermal load. Check all four terminal temperatures, nearby components and the enclosure. Confirm the exact relay's continuous duty and hot restart with [TE](https://www.farnell.com/datasheets/2239850.pdf). Follow [Vishay's installed thermal limits](https://www.vishay.com/docs/20043/crcwhpe3.pdf). Nominal wattage cannot establish local temperatures.

## Assembly and records

1. Match the C47B silkscreen, [insert SMT list](insert-bom.csv), [placements](insert-positions.csv), [manual operations](non-smt.csv) and [shared lots](shared-lots.csv). There are 17 manual insert parts. Use the [C45B PCB](../c46/power/power.kicad_pcb) with the C47B pairing captions in `c47/power.kicad_sch`. In the review ZIP the matching schematic sits beside the PCB under `c46/power/`. The only power schematic change is the two pairing labels. Use the [power placements](../c46/power-positions.csv), [power parts](../c46/power-bom.csv), [C21 controller](../c21/controller/panel.kicad_pcb) and [wire schedule](../c33/wires.csv).
2. Start with the [unpowered C47B fit trial](mechanical/README.md). In the review ZIP, extract `review/C47B-TRIAL.zip` separately for all 32 meshes, the registration sheets, the [six plug gauges and lid lift](mechanical/plugs.svg) (print `plugs.pdf` at actual size), the assembly map and the [four rear audio leads](mechanical/leads.svg). Use [the four-cord trial](mechanical/bundle.svg) separately to check the J4 bundle. Keep real wires uncut. The new map supersedes the old assembly notes. The four RCA leads are additional to the 21-wire harness. Check the actual resistor bodies, wires and lid before proceeding.
3. Record all four **loose** resistances in [bank.csv](bank.csv) near room temperature. Include absolute uncertainty. After reflow inspect both private midpoints and all eight joints. With every supply removed and discharge verified, check the whole bank from A to B on the card. Use low bias with A positive. If parallel paths or junction conduction affect the reading, verify isolation on a separate fixture. Do not enter in-circuit single-part readings as loose values.
4. The checker limits loose parts to 82 Ω ±1%. It compares the complete reading with the two measured sums in parallel at the same reference temperature. The additional 0.10 Ω is a diagnostic allowance for interconnects. Include instrument and lead uncertainty separately.
5. On a cleared fixture, use the same serial for [pads.csv](../c44/pads.csv), [pickup.csv](../c44/pickup.csv), [ranges.csv](../c38/ranges.csv), [screen.csv](../c45/screen.csv), [operating.csv](../c46/operating.csv), [thermal.csv](thermal.csv) and [bank.csv](bank.csv). For C47B, **ballast_mV is A minus B** and **ballast_ohm covers both complete strings in parallel**. Use effective values at the operating temperature. K3 voltage is C minus D. Record the hottest terminal of any of the four parts in max_bank_terminal_C. Use the [thermal method](../c46/HEAT.md#check-one-serial-after-independent-fixture-clearance) with these C47B substitutions. Never use the C46 single-resistor probe points here.

From the model or review archive root, with copies of the sheets in a separate directory, run the following offline checks.

```sh
python3 c47/bench.py --test
python3 c47/bench.py --bank /path/to/bank.csv
python3 c47/bench.py --unit /path/to/one-serial
```

Exit 0 covers the supplied records only, 1 flags a limit and 2 indicates incomplete or invalid records or a failed prerequisite. Keep the [physical test requirements](../c46/README.md#bench-evidence-still-needed), including both dry contacts settled within 5 ms of the measured fault threshold, the 5 mV silent-output check, converter ripple, restart, hidden joints and [actual mixer limits](../c44/README.md#where-the-margin-ends). Recheck the stereo range transfer on both channels. The circuit has no independent K3 contact readback.

## Rebuild the review

For the complete archive install the [mechanical tools](mechanical/README.md#rebuild) as well. Use the [C46 toolchain](../c46/README.md#reproduce) and a full repository checkout. Run from the `hardware/models/afx-1000c` directory with the repository root on PYTHONPATH. Use fresh output paths. The comparison uses selected coordinates from the previous board in [prior-routing.json](prior-routing.json). To recreate that fixture, pass the C47 insert PCB from commit 249e8faa to `/usr/bin/python3 c47_spacing.py`. The script checks the original board hash first.

```sh
python3 c47_design.py
python3 verify_c47.py --review /tmp/afx-c47 --mesh --archive /tmp/AFX-1000C-C47B-REVIEW.zip
cmp c47/checks.json /tmp/afx-c47/checks.json
```
