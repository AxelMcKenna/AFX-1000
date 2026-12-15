# AFX-1000C · C46-M1 engineering review

**Engineering review only. Hold orders, fabrication, flashing and powered use.** C46 detects a disconnected supply upstream of the isolation diode. It also discharges both sides of that diode. The calculated threshold crossing is within 1.30 ms for the stated isolated-entry model. Relay movement takes additional time. A physical test must confirm when both audio channels return to dry bypass.

[Assembly map](assembly.html) · [Insert schematic](audio/insert.kicad_sch) · [Routed PCB](audio/insert.kicad_pcb) · [One-unit purchases](orders.csv) · [Check results](checks.json) · [Display noise tests](SCAN.md) · [Relay heating and restart](HEAT.md)

**Use the insert marked C46-M1.** The earlier C46 export lost the four M3 mounting holes when the layout generator removed footprints absent from the electrical parts list. Discard that review set. The corrected layout restores four Ø3.2 mm unplated holes on a 92 mm square, 4 mm from the board edges. The circuit and firmware are unchanged. K1 and all seven through-hole capacitors are required.

[Try the enclosure before buying PCBs](mechanical/README.md) · [Orientation drawing](mechanical/trial.svg) · [Wiring card](mechanical/wiring.html) · [Loose harness record](mechanical/harness.html)

![C46 monitor connections and example loss timing](loss.svg)

## Why change the insert

C44 removed the input amplifier. Its 2.5 V reference then drove only U32. The reference capacitor could hold a charge for seconds, and that extra monitor was slow to recognise an unplugged supply. C46 removes C502 and C503 and puts U32 to work sensing the incoming FUSED5 node. U26 still senses the local +5 V rail after U39. Either supervisor can clear relay permission. The heartbeat, manual bypass, 3.3 V checks, line supply monitors, watchdog, U33 timer and C44 firmware remain in place.

Use the **C46-M1 insert, C45B POWER S2, C21 panel and PROFILE=c44** together. The [wiring](../c33/wires.csv), case and swing release stay the same. The power board is now in [c46/power](power/power.kicad_pcb) with its [matched schematic](power/power.kicad_sch), [SMT parts](power-bom.csv), [placement file](power-positions.csv) and [monitor probe map](monitor.svg). The earlier C45 and C45B use the same parts. Use the C45B assembly map, hand-placement list and trialW together.

## Plug access on C45B

The old 6 × 9 mm plug envelope missed a nominal C8 by only 0.50 mm. At maximum can diameter, with each part shifted 0.25 mm toward the other, the same envelope could overlap the can by 0.25 mm. The previous guide required tighter wire dressing. On C45B the connector moves 1 mm right and 4 mm toward the front. The same envelope clears C8 by **2.38 mm nominal and 1.46 mm with the stated allowances**. The plug pulls straight up with the lid off. Check with an actual mated housing and leads.

C7 moves 1.25 mm right and 1 mm toward the front. Its conditional clearance to the boost module increases from 0.50 to **1.75 mm**. Both changed traces stay on the front. The 0.8 mm output trace from R7 to J24 shortens from 6.69 to 6.04 mm. The 0.76 mm feed from the module input to C7 grows from 5.41 to 6.25 mm. Check converter ripple, startup and coupled noise at the actual module and insert. The electrical simulations omit trace parasitics. The stereo PCB copper is unchanged.

Check the [fit limits](mechanical/README.md#c45b-power-board) with the matching trial plate. All 100 factory power placements and all six cable lengths stay unchanged. The seven manual power positions are listed in [non-smt.csv](non-smt.csv). Plot Y is measured up from the lower edge. The assembly drawing measures down from the rear.

## Insert changes

| Insert part | Value | Connection | Same ordered lot |
| --- | ---: | --- | --- |
| R542 | 1.50 kΩ | FUSED5 to ground beside J_PWR1 | R55 |
| R500 | 2.67 kΩ | Local +5 V to ground | R600 |
| R60 | 4.99 kΩ | FUSED5 to ENTRY_SENSE near F1 | R57 |
| R501 | 3.01 kΩ | ENTRY_SENSE to ground | R58 |

Use the new [SMT list](insert-bom.csv), [positions](insert-positions.csv), [shared lots](shared-lots.csv), [manual list](non-smt.csv) and [unchanged C45 SMT service sheet](../c45/service.csv). There are 122 SMT placements and 17 manual parts on the insert. Check the close spacing at J_PWR1, C504 and F1 against real components. Both boards have two copper layers. The 57.28 mm sense route includes six vias. Inspect the two crossings near the stereo inputs and measure coupled interference and false resets.

**NZ$873.85 for one DIY unit** includes minimum quantities, 15% GST and delivery allowances. The NZ$3.40 reduction comes from deleting the 9.1 kΩ, 7.32 kΩ and 100 µF reference capacitor purchases. Printer access is free and filament is included. Labour, tools, professional assembly, hidden-joint inspection and rework are excluded. Obtain current stock and delivered quotes before relying on the estimate.

## What the timings mean

The [128 threshold cases](crossings.csv) use both 4.99 kΩ / 3.01 kΩ dividers, ±0.2% total resistance error, an assumed ±2 µA sense current and [TPS3808G18](https://www.ti.com/lit/ds/symlink/tps3808.pdf) limits of 1.67 V ±1.5% with up to 2.5% hysteresis. The fixed-version sense current needs qualification. The lowest predicted falling rail threshold is 4.351 V. The highest rising threshold is 4.639 V. Check remaining headroom under actual load, ripple and ground offset.

[The analysis](../c46_loss.py) starts with both sides at 5.25 V, U39 open and relay loads omitted. Each rail decays separately. The injected 100 µA is a sensitivity case. This simplified model cannot predict actual U39 turn-off, wiring capacitance, clamp behaviour, reverse current or externally driven rails.

| Quantity | FUSED5 at U39.1 | Local +5 V at U39.5 |
| --- | ---: | ---: |
| Modelled upper capacitance | 5.29 µF including W.C35 | 120.22 µF |
| Longest crossing, no injected current from another circuit | 1.26 ms | 45.28 ms |
| Longest crossing with 100 µA injected | 1.30 ms | 47.26 ms |
| Purely resistive decay to 100 mV | 26.52 ms | 955.14 ms |
| Same with the dedicated bleed open | 167.96 ms | 3.82 s |

The last two rows omit all injection and sense current. The new local rail reaches 100 mV in under a second in that model, compared with 3.89 seconds for the C44 two-reservoir network. **Never use these estimates as service delays.** Unplug all sources and verify every rail and reservoir directly, including the separate 24 V circuitry.

For [example armature timing](release.csv), a 200 mH winding, 136.47 Ω cold resistance, 12 V drain clamp, 20 µs sensing, 250 µs logic and gate delay, and 3 ms travel give **4.11 ms from the supervisor threshold** or **5.40 ms from disconnection**, before contact bounce. The 20 µs propagation figure is typical. At 500 mH even the threshold-to-dry example exceeds 5 ms. Actual inductance, magnetic release, clamp voltage, travel and bounce need measurement.

## Load and overload

The [routed current study](CURRENT.md) gives **87.12 mA** with both cold relays and all other insert 5 V loads held to 25.50 mA, including both bleeds and dividers. That leaves **7.88 mA** below 95 mA. If earlier loads already took the full 25.50 mA, adding the new 6.14 mA on top would instead use **93.26 mA** and leave **1.74 mA**. This extra stress case exceeds the non-coil limit. Check the actual current in both ranges, at maximum output loading, with cold windings, repeated starts, ripple and supply tolerances.

Keep the 82 Ω R541. Increasing it to 91 Ω would save 5.7 mW of maximum winding dissipation and consume 105 mV of the hot pickup margin. A shorted K3 can put **343 mW into R541 without guaranteed shutdown**. Check [resistor heating, relay temperatures and hot pickup coverage](HEAT.md) separately.

The [384 ngspice cases](trip.csv) and [20 shorter-step repeats](fine.csv) use the [C45 monitor](../c45/README.md#where-protection-works) with the new loads. The remote fault tests include both voltage dividers and both bleeds. The low source already leaves the insert below its normal operating target, so these are overload tests only. Counts enumerate corners. KILL marks the electrical shutdown request.

| Remote fault for 150 ms | Latches | Time from fault to KILL when latched |
| --- | ---: | ---: |
| 33 Ω | 32/32 | 53.46–94.38 ms |
| 34 Ω | 32/32 | 57.70–107.02 ms |
| 36 Ω | 24/32 | 68.38–126.86 ms |
| 39 Ω | 16/32 | 96.84–121.98 ms |
| 43 Ω | 0/32 | No trip in the interval |

All 64 normal inrush and load-step tests avoided shutdown. All 64 sustained 15 Ω and 18 Ω connector faults starting near idle tripped within 24.33 ms. A 2 ms connector pulse from a 93.67 mA preload cleared in all 32 trials. From an intentional 108.87 mA overload it latched in 16/32. Check heating below the trip threshold, shorts in R542 and R500, a shorted K3 winding, R541 derating and U39 reverse behaviour separately. The protection circuit cannot detect every local source of heat.

## Bench evidence still needed

1. With no power or harnesses, inspect the four new resistor assignments, verify the divider paths and ground returns, and confirm both [relay contact pairs](../c44/relays.svg). Use [pads.csv](../c44/pads.csv) for the unchanged stereo input.
2. On a separately cleared fixture use the [power screen](../c45/screen.csv), [pickup record](../c44/pickup.csv) and [range record](../c38/ranges.csv) for the same serial. Use the [operating record](CURRENT.md#record-one-unit) to bound the real non-coil current. The isolated checks below accept static records only.
3. Capture U39.1 and U39.5, signed supply current, U32.5, U26.5, both reset outputs, gate and both physical contacts under unplugging, supply ramp, short interruption, hot restart and each missing rail. Check for premature permission after removing the old reference delay. Repeat across both ranges and all startup orders.
4. Keep the [wet-to-dry test](../c37/TEST.md#wet-to-dry-fault-recording) with time zero at the measured fault threshold. Require both poles settled dry and gate ≤0.40 V within 5 ms including uncertainty. Record disconnection-to-dry time separately. Verify the 5 mV silent-output limit.
5. Retain the [C44 mixer limits and noise tradeoff](../c44/README.md#where-the-margin-ends). The fixed divider and software gain are unchanged. Hot mixer outputs can exceed the converter rating. Verify actual noise, level, latency, polarity, separation, control scanning and dry bypass.

```sh
python3 c46/bench.py --unit /path/to/one-serial
python3 c46/bench.py --thermal /path/to/one-serial
python3 c46/bench.py --pads /path/to/pads.csv
python3 c46/bench.py --records /path/to/pads.csv /path/to/pickup.csv /path/to/ranges.csv
python3 c45/screen.py --measurements /path/to/screen.csv
```

## Reproduce

The verifier reads the exported unplated drill files and compares all 26 PCB seats to the case. The [separate chassis check](mechanical/README.md#rebuild) also tests the eight case screws, outlines, trial parts and lid lift.

The review archive includes the complete trial kit under `c46/mechanical`. Use the [chassis tools](mechanical/README.md#rebuild) and the [C40 tools](../c40/README.md#reproduce-the-review), NumPy, SciPy, ngspice, Inkscape and sha256sum. From the model directory with the repository root on PYTHONPATH and fresh output paths, run the following commands.

```sh
python3 c46_design.py
python3 c46_dc.py --mesh
python3 verify_c46.py --spice --review /tmp/afx-c46 --archive /tmp/AFX-1000C-C46-M1-C45B-THERMAL-REVIEW.zip
cmp c46/checks.json /tmp/afx-c46/checks.json
```
