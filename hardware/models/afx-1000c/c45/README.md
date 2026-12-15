# AFX-1000C · C45 power with C44 stereo input

**Mechanical warning.** The insert paired with this revision lacks the four chassis mounting holes. Keep these files for comparison only. The [C46-M1 review](../c46/README.md) restores the holes and checks the drill exports.

**Engineering review only. Hold orders, fabrication, flashing and powered use.** The C45 monitor shuts down all 32 simulated 33 Ω faults within 117 ms. The C40 monitor missed all 32 in the same 150 ms test. Smaller currents can still heat a damaged component indefinitely. The isolated insert also retains charge after shutdown.

[Assembly map](assembly.html) · [Power schematic](power/power.kicad_sch) · [Routed board](power/power.kicad_pcb) · [One-unit estimate](orders.csv) · [Verification report](checks.json)

## What to pair

Keep the **C44 audio board, PROFILE=c44, C21 controller, printed shell, lever and [21 wires](../c33/wires.csv)**. Only the 94 × 58 mm power board changes. Use the **C45 POWER S2** legend and this revision's [power parts](power-bom.csv), [placements](power-positions.csv), [inspection list](service.csv), [manual operations](non-smt.csv) and [shared lots](shared-lots.csv). The review export updates the C44 schematic caption and K1 notes for this pairing. The C44 standalone files still identify C40. Do not pair this lower threshold with the higher-current three-relay inserts.

| W part | C40 S2 | C45 S2 | Check before assembly |
| --- | --- | --- | --- |
| R41, upper | 10 kΩ | 12.6 kΩ | Same lot as W.R22, RT0603BRD0712K6L |
| R42, lower | 10 kΩ | 8.45 kΩ | Same lot as A.R51 and A.R72, RT0603BRD078K45L |
| R40 and C38 | 365 kΩ and 100 nF | Unchanged | Confirm effective values under bias and temperature |

R41 is at Y5.05 mm and R42 at Y3.40 mm. A swap raises the nominal trip point to about 187 mA. Check each isolated value and reel label. The two copper layers, masks, stencil, outline and drill plots match the earlier S2 layout. The [C44 input](../c44/input.svg) and [relay orientation](../c44/relays.svg) stay unchanged.

**NZ$877.25 for one DIY unit** includes minimum orders, 15% GST and delivery allowances. Both values fit existing paid quantities. This assumes free printer access, purchased filament and owner labour and tools. Professional assembly, inspection, testing and rework remain unpriced. Refresh quotes before committing funds.

## Current and startup

With K2 removed, the [cold winding estimate](../c45_limits.py) gives at most 38.54 mA for K1 and 23.09 mA for K3 at 5.25 V under the inherited resistance assumptions. Allowing 25.5 mA for everything else gives **87.12 mA**. The 95 mA allocation leaves 7.88 mA. Confirm both ranges and actual loads. This estimate does not establish hot pickup or local rail voltage.

The 40 mΩ shunt and gain of 200 give **125.45 mA nominal trip**. The [128 transfer corners](../c37_transfer.py) span 118.975–131.227 mA with independent divider errors of ±0.2%, reference ±0.25%, gain ±0.35%, offset ±50 µV, comparator budget ±12 mV and installed shunt transfer 39.40–40.90 mΩ. The simulations widen this to 118.5–131.5 mA and vary filter time separately over 32.35–40.76 ms. Check that bias, leakage and drift fit these budgets.

- Direct input capacitance totals up to 125.39 µF under the specified tolerances. At 130 µF and 5.17 V, the extra charge is 672.1 µC. Include indirect charging currents such as R500 in the electronics allowance. With a 95.03 mA baseline, this gives an isolated filtered peak bound of 115.81 mA and at most 2.52 ms at the 362 mA switch limit including W.C35.
- Repeated starts need separate review. Under the same baseline and a linear filter, limiting extra positive charge to 672.1 µC in **every sliding 90 ms interval** bounds accumulated charge below the lower threshold. A 456 mA pulse lasting 3 ms from a loaded baseline can reach 127 mA filtered and trip. Check actual bounce, warm restart and partial discharge waveforms. The model cannot guarantee successful restarts.

## Where protection works

The [ngspice results](trip.csv) use the [same fixture as C40](../c40/README.md#what-actually-improved). The remote load changes from 10 kΩ to the stated resistance for 150 ms with no parallel electronics current credited. The low source is 4.800 V behind 1.043 Ω total series resistance and a 50 mV diode drop. Healthy voltage is already below the operating target in this stress fixture. Each group sweeps two values each of supply, reservoir, switch, monitor threshold and filter time. Counts are deterministic cases. Time ends at KILL and excludes current decay and contact movement.

| Remote fault | C40 latches | C45 latches | C45 time to KILL |
| ---: | ---: | ---: | ---: |
| 27 Ω | 32/32 | 32/32 | 39.09–61.25 ms |
| 28 Ω | 16/32 | 32/32 | 41.89–66.65 ms |
| 30 Ω | 16/32 | 32/32 | 48.37–80.19 ms |
| 33 Ω | 0/32 | 32/32 | 61.43–116.63 ms |
| 34 Ω | — | 32/32 | 67.29–143.35 ms |
| 36 Ω | — | 16/32 | 83.65–105.35 ms when latched |
| 39 Ω | — | 0/32 | None within 150 ms |

All 56 disabled-monitor controls stayed on. The independent first-order calculation puts the 150 ms boundary at 34.17 Ω. A 39 Ω fault draws about 118.62 mA here, below the calculated component range and just above the wider lower test limit. At **40 Ω**, about **0.536 W** can persist even below that lower test limit. A shorted K3 winding can leave up to 343 mW in R541. Check actual surface and enclosure temperatures, flame resistance and local derating even when the monitor sees normal current.

The connector tests use a 5.17 V source. A 50 Ω preload stresses immunity to a 2 ms pulse and draws about 103 mA, above the intended running allocation. All 32 brief pulses cleared without latching. All 64 sustained 15 and 18 Ω connector events latched within 7.27 ms. With [almost no preload](idle.csv), the same 64 events took up to 25.91 ms. All 32 cold 15 Ω cases latched. Normal inrush and load steps passed 64/64. Excess load tripped 32/32 and 220 µF tripped 16/32. [Twenty repeats](fine.csv) at 5 µs instead of 20 µs agreed on every latch decision with a largest KILL shift of 13 µs.

## Stored charge and physical release

The fault fixture can leave the insert above 4 V after J3 collapses. A [separate 128-case passive model](decay.csv) starts with 5.25 V on the insert and the reference settled. It opens U39, assumes high-impedance sense inputs and retains both dividers and the connection through R500. Corner signs follow R57, R58, R500, R60 and R501 at ±0.2%, then the rail and reference capacitor banks at ±20% bulk and ±10% ceramic. K1, K3, semiconductor loads and external backfeed are excluded. An [independent ngspice circuit](../c45_decay.py) checks both voltages and the 100 mV crossing times at every corner within 10 µV and 10 µs.

| Time after isolation | Highest A.C500 voltage | Highest A.C502 voltage |
| --- | ---: | ---: |
| 80 ms | 4.677 V | 2.732 V |
| 1 s | 1.558 V | 1.548 V |
| Latest crossing below 100 mV | 3.888 s | 4.008 s |

**Never use those times as a service delay.** Disconnect all sources and verify discharge directly. A hypothetical short to ground at the sense inputs could initially draw about 1.05 mA at U26 and 1.03 mA at U32. Actual clamps, permitted injection and other supply paths need independent confirmation. Test reverse current, rail sequencing and both dry contacts on a separately cleared fixture. Verify dry transfer within 5 ms of permission loss independently of KILL timing.

![C45 differential monitor probe points](monitor.svg)

For offline review copy [screen.csv](screen.csv). Use a dummy-load current difference of 80–90 mA for the mounted shunt. Record each measurement and positive absolute uncertainty, including the two divider resistors. Use all nine combinations on one serial. The [static screen](screen.py) cannot evaluate waveforms or grant release.

```sh
python3 c45/screen.py --measurements /path/to/screen.csv
python3 c44/bench.py --pads /path/to/pads.csv
python3 c44/bench.py --records /path/to/pickup.csv /path/to/ranges.csv
```

Keep the [C44 input limits and audio checks](../c44/README.md), [assembly checks](../c37/TEST.md) and [mechanical trial](../c42/mechanical/README.md) where applicable. Use this page for board selection and power limits. Excessive mixer peaks, SEND noise, hot pickup, physical fit and inspection of hidden joints remain open.

## Reproduce

Use the [C40 tools](../c40/README.md#reproduce-the-review), NumPy, ngspice, Git, Inkscape and sha256sum. Run from the model directory with the repository root on PYTHONPATH. Use fresh output paths.

```sh
python3 c45_design.py
python3 verify_c45.py --spice --review /tmp/afx-c45 --archive /tmp/AFX-1000C-C45-REVIEW.zip
cmp c45/checks.json /tmp/afx-c45/checks.json
```
