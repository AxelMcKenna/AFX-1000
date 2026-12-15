# AFX-1000C · C48B home assembly option

**NZ$820.14 estimated for one DIY build delivered in New Zealand.** Hold orders, fabrication, flashing and power. This option saves NZ$53.71 by changing the specified temperature grade of one startup timer. It still needs thermal and timing measurements in the actual enclosure.

[Whole-unit orders](orders.csv) · [Power BOM](power-bom.csv) · [Power placements](power-positions.csv) · [Timing model](timing.json) · [Blank qualification record](qualification.csv)

**[Combined NZ order](nz/README.md)** reduces the estimate to NZ$792.11 if element14 confirms free delivery. Use the matching order sheet and both supplier BOMs for that option. The prices below cover separate purchases.

## What to fit

Use **LTC6994CS6-1#TRMPBF** at W.U5, [element14 NZ 4023688](https://nz.element14.com/analog-devices/ltc6994cs6-1-trmpbf/delay-block-1-timer-tsot-23-6/dp/4023688). Check the full part number on the distributor label and retain its lot identity. Several grades carry the same LTFCV top marking. Confirm **S6**, six leads, TSOT-23 and suffix **-1**. Keep the controller marked C48B, insert C47B and power PCB C45B S2. Mark the assembly record and underside label **HOME / U5 C grade** because the bare PCBs are identical.

The [Analog Devices data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf) specifies C-grade timing from **0 to 70 °C** versus −40 to 85 °C for I grade. Pages 2–4 distinguish guaranteed timing from the wider functional range. The rating applies to U5. Room temperature alone cannot establish it. If the measured range including uncertainty, heat soak and anticipated use is outside these bounds, retain the industrial build and qualify it separately.

The audio circuitry, firmware, controls, fault latch and all PCB copper are unchanged. The C grade is a candidate for a controlled indoor environment. This review makes no claim about measured sound quality or hardware reliability.

## How the saving works

| NZD including GST | Industrial | Home |
| --- | ---: | ---: |
| W.U5, one piece | 66.27 | 12.56 |
| Other power purchases | 114.36 | 114.36 |
| All other parts and services in the estimate | 483.84 | 483.84 |
| Delivery allowances | 209.38 | 209.38 |
| **One complete unit** | **873.85** | **820.14** |

The distributor page showed 365 units, minimum one, NZ$10.920 before GST. NZ$12.558 rounds to NZ$12.56. This assumes the timer ships with the existing element14 order. The [NZ delivery schedule](https://nz.element14.com/help/delivery-information) lists NZ$26 before GST below its free-delivery threshold. The estimate retains NZ$29.90 for that parcel. Check stock, any UK warehouse charges and the final invoice. The TI and Mouser parcels remain because a full set of in-stock matching parts at another supplier was not established. No speculative shipping saving is included.

This is a planning estimate with paid minimum lots, filament and free printer access. Owner labour, tools, professional inspection, extra loose samples, rework and any second delivery are outside it. The C10 estimate was NZ$637.62. Power now costs NZ$73.28 more, delivery NZ$91.93 more and audio NZ$30.12 more. PCB lots and stencils save NZ$12.81. The net increase is NZ$182.52. This version is still NZ$170.14 above the flexible NZ$650 target.

## Why the other cheap timer is excluded

The LTC6994-2 delays **both** edges. With the present resistor divider, the -1 delays a rising BOOST_EN and clears ARMED promptly on a falling edge. At a nominal 681.57 ms delay, a hypothetical 200 ms low pulse after arming clears the -1. The -2 can leave ARMED high throughout that pulse, removing the next startup grace period. This example illustrates the timing risk. A bench restart test is still required. Never substitute the -2, a DFN, or an unspecified grade.

The [calculation](timing.json) checks the actual W.U5 nets and R10, R19 and R20. The divider selects code 6. The nominal delay is 262,144 × (130 kΩ / 50 kΩ) × 1 µs. Applying the same ±3% timer, ±1.5% resistance and provisional ±1% board allowances gives 644.70–719.68 ms. The inherited 588.25 ms startup limit leaves 56.45 ms of calculated reserve. Actual board leakage, jitter, current limiting, fault reporting and turn-off still require measurement. Keep SET and DIV clean.

## Qualification after independent bench clearance

1. Work on a copy of [qualification.csv](qualification.csv). Identify a single unit and lot. Record separate cold start, hot start and hot restart captures at the intended operating limits. Use a qualified isolated fixture. Retain the underlying traces and temperature method.
2. Enter the observed temperature bounds at U5, including the local air and justified device heating allowance. Include sensor accuracy, gradients, thermal lag and any unmeasured excursion in the uncertainty budget. Enter the operating STAR5 bounds after startup. Error columns are positive absolute uncertainties in the indicated units.
3. Measure from BOOST_EN rising to the last FAULT_N release and to ARMED rising. Enter zero for the last release only if no startup fault occurred. Measure reset from BOOST_EN falling to ARMED low while STAR5 remains valid. Use a conservative total time uncertainty for the intervals. The 1 ms reset screen is an engineering check for a prompt falling edge.
4. Run `python3 qualify.py --record my-unit.csv` from this directory. The [checker](qualify.py) includes uncertainty in its limits. A pass covers these recorded bounds only. The [existing startup, held-fault and armed-fault checks](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c37/TEST.md#three-timing-captures) and all system-level tests remain necessary. Do not use older PCB files or part lists for this option.

## Matched files

In the home ZIP, start at `START-HERE.txt`. The links above point to the matching order and power tables. Count each purchase once. Use the ZIP's matched KiCad, assembly map and power schematic PDF together. Keep the industrial kit separate.

From the repository model directory, run `python3 verify_c48.py --review /path/to/output --mesh` with a new output directory and the C48B toolchain. Run `python3 home_c48.py --review /path/to/output --archive /tmp/AFX-1000C-C48B-HOME.zip`. Use a new ZIP name. The generator checks the power schematic, netlist, PCB and part assignments before packaging.
