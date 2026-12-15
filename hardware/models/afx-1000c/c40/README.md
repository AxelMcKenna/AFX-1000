# AFX-1000C · C39 insert with C40 S2 power

**Engineering review only. Hold orders, fabrication, flashing and powered use.** This set pairs the C39 stereo insert with a revised **C40 POWER S2** board, C21 controller, C33 firmware, C20 enclosure and the existing 21 wires. The change improves simulated shutdown of sustained insert overloads. A latched fault can still leave charged rails. Unplug before service and verify discharge.

[Combined assembly map](assembly.html) · [Power PCB](power/power.kicad_pcb) · [Power schematic](power/power.kicad_sch) · [Order for one unit](orders.csv) · [Parts shared by both boards](shared-lots.csv) · [Checks](checks.json)

## What to put together

| Board | Assembly files | Review points |
| --- | --- | --- |
| W · C40 S2 | [100 top placements](power-positions.csv) · [SMT parts](power-bom.csv) · [Service instructions](service.csv) | Check the three monitor resistors below. Inspect U1 and U4 hidden joints. Solder all four USB shell stakes separately. |
| A · C39 | [122 top placements](../c39/insert-positions.csv) · [SMT parts](../c39/insert-bom.csv) · [Relay card](../c39/relays.svg) | H1 bypass, two IM21GR gain relays, two 82 Ω high-power resistors. Keep the U39 diode and C504. |
| P · C21 | [163 front placements](../c21/controller/positions.csv) · [SMT parts](../c21/controller/assembly-bom.csv) | Use the factory-163 stencil. Leave the touch centres clear of paste. Confirm the manual controls and overlay against the actual panel. |

Use the [29 manual operations on W and A](non-smt.csv). Check [loose harnesses](../c37/harness.html) before assembly and use the [unchanged wiring](../c37/wiring.html) for connections only. The C39 standalone drawing identifies its earlier C37D supply. The C40 export updates that pairing caption and checks the schematic against the same insert PCB. Use this page and its combined map for the power board and the limits below. Do not use an older power BOM, stencil or quote package.

**NZ$892.11** is the one-unit DIY estimate including 15% GST, order minimums and delivery allowances. NZ$650 is a flexible target. Printer access is free and filament is included. This assumes owner labour, tools and shared parcels. Professional assembly, inspection and measurement services remain unpriced. Confirm stock, minimums, freight and final checkout before purchasing.

## Three value changes, no new lots

| W reference | C37D S2 | C40 S2 | Source already in the order |
| --- | --- | --- | --- |
| R40 | 309 kΩ | 365 kΩ, 1% | Same CR0603FA3653G as W.R36 |
| R41 | 6.19 kΩ | 10 kΩ, 0.1% | Same ARG03BTC1002 as W.R21 |
| R42 | 8.45 kΩ | 10 kΩ, 0.1% | Same ARG03BTC1002 as W.R21 |

R41 and R42 now set the comparator reference to half of REF25. With a 40 mΩ shunt and gain 200 the nominal threshold is **156.25 mA**. The two identical resistors remove a placement mix-up and reduce the divider load. R40 slows the filter to keep a single startup pulse below the lower threshold. The front legend changes. The eight copper, mask, paste, profile and drill files match C37D S2 after ignoring timestamps.

The [C39 relay change](../c39/README.md) reduces the calculated running maximum to 110.201 mA. The new **115 mA** insert allocation leaves 4.799 mA before the limit. Keep non-coil draw, including U39, within 25.5 mA. Verify temperature, actual audio load, contact resistance and both relay states. The C39 voltage calculation still stresses the copper at 125 mA. That is not the running allowance for this combination.

![Current monitor probe points on the power board](monitor.svg)

## What actually improved

The [688 ngspice cases](trip.csv) include matched comparisons with the same C39 load network, both monitor settings and 48 disabled-monitor controls. The table counts latches in a **150 ms** remote fault starting at 510 ms. Times are from stimulus onset to KILL. They exclude the remaining current decay and contact transfer.

| Remote resistance | C37D S2 latched | C40 S2 latched | C40 time to KILL when latched |
| ---: | ---: | ---: | ---: |
| 22 Ω | 32/32 | 32/32 | 41.43–63.99 ms |
| 25 Ω | 16/32 | 32/32 | 54.67–91.65 ms |
| 27 Ω | 0/32 | 32/32 | 67.95–133.95 ms |
| 28 Ω | 0/32 | 16/32 | 77.43–97.51 ms |
| 30 Ω | 0/32 | 16/32 | 114.23–143.89 ms |
| 33 Ω | 0/32 | 0/32 | No shutdown |

All disabled controls stayed on. The combinations are deterministic corners, not failure probabilities. Each revision uses two PROTECTED voltages, two REG5 capacitor values, two U15 switch settings and independent low and high trip and filter values. The C37D comparisons here include the same C39 entry diode. Earlier C37 results used a different load network.

- Remote cases use a deliberately low 4.800 V source behind 333 mΩ, a 135 mΩ switch, 55 mΩ for R39 and copper, 500 mΩ for fuse, cable and contacts, then an assumed 50 mV plus 20 mΩ forward drop. The healthy insert rail is already slightly below 4.75 V in this stress case. Use it to investigate protection only. The load changes from 10 kΩ to the resistance shown, with no other parallel load credited during the fault.
- At 27 Ω this gives about 169.38 mA. Starting from a discharged filter, the 163 mA threshold at 40.76 ms takes about 133.65 ms under a constant current. The equivalent 150 ms boundary is about 27.36 Ω. At 28 Ω the upper threshold can be reached later than the test interval. At 33 Ω the model can sustain about **0.64 W** in a fault indefinitely. Check local heating even below the trip range.
- With a 5.17 V source all 32 running 15 Ω and all 32 running 18 Ω faults at J3 latched within 12.41 and 17.09 ms respectively. All 32 cold 15 Ω cases latched. None of the 32 brief 2 ms pulses did. All 64 inrush and full-load cases avoided shutdown. Excess capacitance (220 µF total) tripped 16/32 and excess startup load (158 mA) tripped 24/32. These are stress controls.
- [Twelve smaller-step repeats](fine.csv) at 5 µs instead of 20 µs preserved every latch decision. Maximum shifts were 8 µs in KILL time and 7.3 µs in the U15 timer. The shunt peak includes the 120 nF pre-shunt capacitor. It is not a measurement of switch current. The model represents U15 limiting and deglitch behaviour, the unipolar monitor, preset and enable paths. Supply dynamics, reverse current, heating, magnetic pickup and component failures require independent evidence.

### Shutdown leaves stored energy

In eight of the late 30 Ω trips the fault clears about 6 ms after KILL. The insert retains **up to 1.55 V** at 740 ms, 80 ms after removal. A separate connector-fault stress model leaves only the 8.016 kΩ sensing path on the isolated side. In running 15 and 18 Ω cases J3 falls below 1 mV while the insert still has **about 4.03 V** at 740 ms. The actual electronics draw more current in normal operation. Do not assume they discharge everything during a partial-power failure.

The [forward-only model](../c40_fault.py) cannot show whether the diode opens fast enough, whether a clamp backfeeds a rail or when a relay returns to dry. Retain the [reverse-current checks](../c38/README.md#evidence-needed-before-adoption). Capture signed current, both diode pins, J3, RESET, KILL, the gate voltages and both contact poles during shutdown, repeated starts and supply loss. Require safe dry operation with either rail absent. Verify actual de-energisation and reset before another attempt.

## Limits for a separately cleared fixture

Use this table in place of the earlier monitor values in the [system qualification procedure](../c37/TEST.md). The [calculation](../c40_limits.py) checks all 128 combinations of shunt transfer, divider errors, reference, comparator and amplifier gain and offset signs. It assumes ±0.25% REF25, ±0.35% U16 gain, ±50 µV input offset and ±12 mV total at the comparator. Check leakage with the larger filter resistor. Just 10 nA through 365 kΩ produces 3.65 mV.

| Measurement | C40 screen including uncertainty |
| --- | --- |
| Mounted W.R39 transfer at U16.4 to U16.5 | 39.40–40.90 mΩ. Measure using a 100–115 mA current difference. |
| R41 and R42 total error | ≤0.2% each including drift. Check both against 10 kΩ. |
| R40 and W.C38 | 359.525–370.475 kΩ and **90–110 nF effective**, including actual bias, temperature and ageing. The nominal capacitor tolerance alone is insufficient. |
| Filter and static trip | 32.35–40.76 ms and 148.5–163 mA. Calculated trip interval 148.91–162.70 mA. Verify against a slow ramp and measure delay separately. |
| Insert charging | ≤130 µF combined including C504, C500, bypasses and parasitics. Catalogue maxima total 125.50 µF. Maintain C504 at 2.5–5.17 µF. Retain the C38 reverse-current evaluation. |
| U15 timing | Less than 3 ms continuously at current limit. At 362 mA, 115.03 mA load and 130 µF plus W.C35, the ideal upper estimate is 2.724 ms. Verify actual current and energy independently. |
| Forward loss | A.F1 ≤290 mΩ and U39 ≤50 mV. Verify 4.77–5.25 V at U39 output and 4.75–5.25 V at U27 and U28. |

A 456 mA pulse for 3 ms after 115.03 mA gives **145.23 mA** filtered, only 3.27 mA below the lowest accepted trip. Repeating that artificial pulse with 50 ms gaps reaches 152.51 mA. With 100 ms gaps it reaches 146.53 mA. The critical gap is 72.22 ms. A single full 130 µF recharge at 5.17 V requires 672.1 µC, or 1.97 ms at that net current. Repeated full recharges with 30 ms gaps give 147.14 mA. These calculations ignore discharge time and assume no recovery overshoot. Record partial restarts, unmeasured discharge paths and any false trips.

Copy [screen.csv](screen.csv) for one serial. Use the nine rows as initial test points, then cover the actual environment separately. PROTECTED is a fixture node, never a USB input setting. Keep raw captures and calibration evidence. Every reading has an adjacent positive absolute uncertainty in the same units. Use the worst continuous limit interval, the effective charging capacitance and the largest forward drop. The [offline checker](screen.py) also compares measured time constant with R and C and checks consistency of trip current with shunt transfer. It cannot authenticate measurements or approve an assembly.

```sh
python3 c40/screen.py --test
python3 c40/screen.py --measurements /path/to/screen.csv
```

Retain the [C39 relay, contact and separate gain measurements](../c39/README.md#verify-one-serial). A single shorted winding can still heat a series resistor without tripping. Check continuous relay drive, thermal limits, audio noise, clipping, bypass timing, transient clicks, mechanical fit, supplier evidence and the remaining system tests before release.

## Reproduce the review

From the model directory with the repository on PYTHONPATH, KiCad 9 and its system Python modules, NumPy, SciPy, Pillow, CVXOPT, Shapely and ngspice 44, run against a fresh directory.

```sh
python3 verify_c40.py --review /tmp/afx-c40 --spice
cmp c40/checks.json /tmp/afx-c40/checks.json
```

Omit `--spice` to check stored results and regenerate the PCB review files. The [verifier](../verify_c40.py) checks all three boards, including stencil flashes, assembly locations and the shared order. The [power generator](../c40_design.py) derives the board from C37D S2, with no rerouting.

Add `--archive /tmp/AFX-1000C-C39-C40-REVIEW.zip` to the verification command to [package the review](../c40_package.py) from a Git checkout with Inkscape and GNU sha256sum. Choose a new archive path. This includes the three native projects, assembly files, drawings, plots, order, diagnostic templates and test programs. The packager extracts the ZIP in a temporary directory, checks its manifest, runs both offline diagnostic self-tests and verifies that a blank measurement sheet fails. After extracting another copy, run `sha256sum -c SHA256SUMS` from its root to check file integrity. Read START-HERE.txt before using any drawing. The archive excludes firmware binaries and enclosure parts.
