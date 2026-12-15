# AFX-1000C · C52 insert protection

**Engineering hold.** C52 changes one resistor on the C51 power board. It shuts down a simulated 43 Ω insert fault in all 64 cases tested. The remaining margin against a normal recharge is only **1.80 mA** under the assumptions below. No physical results are available. Hold fabrication, orders, flashing and powered use.

[KiCad project](power/power.kicad_pro) · [Schematic](power/power.kicad_sch) · [Routed board](power/power.kicad_pcb) · [Power SMT list](power-smt.csv) · [Placement file](positions.csv) · [One DIY unit](estimate.csv) · [Test results](checks.json)

[Three-board home review and assembly map](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/KIT.md)

## Startup

The [coupled cold-start comparison](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c52/startup/README.md) tests how much STAR5 can fall while U4 charges REG5. A simple voltage supervisor can reset itself during this event. The delayed circuits are hypothetical. No new parts are included in C52.

## Assembly and cost

**Timer correction.** The original C52 power export carried over the industrial W.U5 label from C51. The KiCad project now matches the part already in the estimate and placement list, **LTC6994CS6-1#TRMPBF**. Verify the full reel label. The LTFCV top mark alone cannot identify the grade. The commercial part specifies timing at 0–70 °C. Confirm the actual U5 temperature including heat soak and measurement uncertainty. Keep the rising-edge-only -1 version. This correction changes neither the layout nor the price.
![Component side placement of R42 relative to R41 and U17](divider.svg)

| Position on W | C51 | C52 |
| --- | --- | --- |
| R41, upper divider | 12.6 kΩ | Keep 12.6 kΩ |
| R42, lower divider | 8.45 kΩ | **6.19 kΩ, 0.1%, RT0603BRD076K19L** |
| Installed trip screen | 118.5–131.5 mA | 97.0–108.5 mA |

R42 is the 0603 resistor centred at X 34.5, Y 3.4 mm from the lower left in the placement file. R41 is directly above it at Y 5.05 mm. Check the separate reel labels and loose values. R42 shares the [A.R63 lot](https://www.lcsc.com/product-detail/C861530.html). Keep the former 8.45 kΩ lot for A.R51 and A.R72. Mark the assembly **C52 on C51 S2** because the board silk still says C51 POWER S2. Retain the [supervisor inspection guide](inspect.svg). All 100 surface-mount positions, the copper, holes and stencil are unchanged.

**NZ$797.79 for one DIY unit**, including 15% GST and NZ$179.48 delivery allowances. Both resistor lots already cover the quantities, so the cost change from C51 is zero. The [C51 price basis and switch study](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c51/README.md) still apply. Allow another NZ$29.90 if the element14 shipment misses free delivery. The estimate assumes free printer access, purchased filament and owner assembly. Stock, supplier minimums and final shipping need confirmation. Labour, tools, inspection and rework are excluded.

The archive covers W. Retain the [C49 Home NZ](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/hardware/models/afx-1000c/c49/README.md) insert with A.C500 at 47 µF, controller, signal path, case and firmware. Keep W.R38 at 100 kΩ. Use the C52 measurement files for the overload monitor.

## Fault response

The [896 ngspice runs](trip.csv) use the same behavioural models as C51, with the comparator threshold changed. The [80 finer runs](fine.csv) agreed on shutdown decisions with a maximum 18 µs change in the timing checks. Counts represent selected corners, not probabilities. The 150 ms stimulus is a comparison interval, not a safe exposure limit.

| Insert fault at 4.8 V regulator target | C51 latch count | C52 latch count | Latest C52 trip within 150 ms |
| --- | ---: | ---: | ---: |
| 33 Ω | 64/64 | 64/64 | 54.3 ms |
| 34 Ω | 64/64 | 64/64 | 57.8 ms |
| 36 Ω | 48/64 | 64/64 | 65.8 ms |
| 39 Ω | 32/64 | 64/64 | 81.8 ms |
| 43 Ω | 0/64 | 64/64 | 123.5 ms |
| 47 Ω | — | 32/64 | 103.7 ms for trips |
| 51 Ω | — | 0/64 | No trip |

The [energy sweep](energy.csv) integrates voltage squared divided by the fault resistance over the 150 ms event, including the capacitor discharge after shutdown. At 4.55 V PROTECTED and 108 µF REG5, the maximum energy across 16 matched 43 Ω cases falls from **74.83 to 63.06 mJ**. The fault dissipates about 499 mW at the end of the C51 test and less than 1 mW on C52. In untripped C52 cases, the 47 Ω and 51 Ω loads still dissipate about **458 and 424 mW** at the end. A sustained fault requires a thermal assessment where the heat is generated. Some faults can resemble legitimate loads.

All 128 normal inrush and full-load cases stayed on. The C52 inrush fixture peaked at 94.52 mA filtered. The 2 ms, 15 Ω connector overload latched in **48/64** cases, up from 32/64 on C51. A separate stress fixture starts with 50 Ω at the connector plus the permanent loads. All 64 C52 cases tripped during that preload, before the scheduled overload. They supply no evidence about the later pulse. Cold 15 Ω board shutdown still took up to 465 ms. U15 branch cutoff is a separate event.

## Why the previous recharge limit cannot be reused

The earlier screen allowed up to 336.05 µC above 95.03 mA in any 90 ms. A 300 mA pulse lasting 1.6 ms over a settled 95.03 mA baseline adds 327.95 µC. It satisfies that charge restriction yet reaches 104.92 mA filtered at the shortest time constant. **C52 could shut down on that waveform.** It retains the 95 mA steady allocation with a stricter transient requirement. It needs measured evidence that the actual unit meets this requirement.

The revised estimate accounts for the current that leaves the insert capacitors between recharges. It also accounts for the smaller current through A.R500 and A.R57 + A.R58 when the local rail is low. The following argument is conditional on the stated load, charge and filter model.

1. Bound both cold coils at 61.62 mA combined. Allow 25.50 mA total for the remaining 5 V loads at 5.25 V plus 0.03 mA upstream. Of the 25.50 mA, reserve at most 18.70 mA for loads outside the four passive paths, including leakage. Account for sense currents separately in those paths. The two local resistor paths contribute at most **g = 0.500533 mA/V**. Hold all other contributions at their maxima, giving **84.52214 mA** fixed.
2. Let Q be combined charge downstream of the W.R39 shunt in µC. Require 0 ≤ Q ≤ 341.25 from 65 µF at 5.25 V. Require local voltage V ≤ Q / 37.6 + 0.25. This uses at least 37.6 µF effective at A.C500 with 250 mV allowed for terminal and interconnect effects. Validate both limits including bias, temperature, age, ESR, ESL and ringing. The upstream W.C35 affects U15 limiting separately.
3. In mA and ms, shunt current is bounded by **I ≤ B + gQ/37.6 + dQ/dt**, where B = 84.64727 mA includes the voltage allowance. This requires signed charge balance, no unaccounted backfeed or reverse-current rectification and a calibrated, unsaturated current monitor. A fixed nonnegative unity-gain input filter can be included by filtering Q with the same kernel and matching its initial state.
4. Express the monitor output y in mA. Define F by F′(y) equal to the differential filter time constant, 32.35–40.76 ms. Then dF/dt = I − y. At the boundary F(y) − Q = F(B), y ≥ B + Q/40.76. Since g/37.6 < 1/40.76, d(F − Q)/dt ≤ 0 there. From a discharged start below the boundary, F(y) − Q cannot cross it upwards. Hence **y ≤ B + Q/32.35 ≤ 95.196 mA**. This assumes a fixed charge law during the event. Residual filter charge after power loss, changing component characteristics, amplifier clipping or ringing outside the assumptions invalidate the argument.

The [calculation](https://github.com/AxelMcKenna/AFX-1000/blob/model/afx-1000c/c52_limits.py) evaluates 128 transfer corners, spanning 97.127–108.224 mA. Its 243 synthetic charge and discharge cases each repeat 20 cycles, peaking at 92.66 mA. These are analytic exercises. The relay currents, installed transfer, actual recharge behaviour and audio remain unmeasured.

## Evidence required for a prototype decision

- Verify actual trip and monitor transfer over temperature and supply. Use [screen.csv](screen.csv) for one serial. Include positive absolute uncertainties and evidence for all nine conditions. Residual current excludes the coils, R500, R542 and both divider paths. Record minimum differential A.C500 capacitance, peak terminal voltage excess over Q/37.6 and maximum charge downstream of R39. Obtain Q independently from calibrated capacitor charge measurements. Do not infer it from nominal capacitance. Run `python3 screen.py --measurements readings.csv`.
- For a discharged normal start with the reference stable, capture `time_us,r39_mA,u15_mA,local_mV,avg_mV,trip_mV` simultaneously. Use local voltage at A.C500 and comparator inputs W.U17.4 and W.U17.3 relative to W.U17.2. Keep maximum sample spacing including clock error at 5 µs or less. Include five slow time constants after recovery. Use `python3 recharge.py capture.csv --error 1 2 50` replacing the example absolute mA, mV and clock ppm errors with actual bounds including skew, probe loading, bandwidth and intersample peaks. The checker envelopes the shunt waveform using fastest rise and slowest decay, checks 12 mV comparator error plus measurement errors, and rejects possible 3 ms U15 limiting. It does not verify the capacitor model. Check residual-charge restarts separately.
- Repeat the C51 switch and C49 cold-start checks, including current at early U4 startup, both relay pickup states, display peaks, repeated switch travel, supply dropouts, partial charge and bypass. The [simultaneous limit estimate](overlap.csv) still leaves only 14.2 mV above the boost minimum and 59.6 mA to the provisional breaker floor. Confirm thermal margins on a separate protected fixture, including sustained low-current faults. Verify latency, noise, headroom and switching transients under load before release.
- From the repository model directory with the C51 tools and repository root on PYTHONPATH, run `python3 verify_c52.py`. Add `--spice` to regenerate simulations for comparison or `--archive` with a new ZIP path to export a review copy. The verifier checks byte identity of the PCB except for the value field, assembly data, placement, cost, ERC, DRC, connectivity, schematic parity and synthetic measurement tests. The two-layer copper matrices are reused with the new divider current.
