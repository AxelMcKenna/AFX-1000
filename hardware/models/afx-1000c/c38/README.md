# AFX-1000C · C38 insert evaluation

**Hold fabrication and powered use.** C38 is a routed alternative to the [C37 stereo insert](../c37/README.md). It adds a reverse-current blocking device and one input capacitor. It keeps C37D S2 power, the C21 panel, C33 firmware, H1 bypass relay, case and all 21 connections. The existing C37 assembly remains the comparison unit. Never use C37 insert placement files with C38.

[PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [Interactive locator](assembly.html) · [Parts](audio/bom.csv) · [SMT BOM](insert-bom.csv) · [Positions](insert-positions.csv) · [Manual operations](non-smt.csv) · [One-unit order](orders.csv) · [Checks](checks.json)

![C38 component-side orientation and pin map](entry.svg)

## Why change the insert?

If REG5 falls faster than the charged insert rail, current can flow back through the harness and W.U15. The [C37 analysis](../c37/backflow.md) found that the stored charge can disappear before the protection timer responds. The grounded reference on W.U16 prevents it from measuring the magnitude of the reverse pulse. Firmware cannot interrupt this discharge.

C38 puts **U39 directly after A.F1**. Its input is FUSED5. Its output supplies the existing +5V branches including C500. C504 bypasses the input. The fuse remains upstream of both new parts. No extra cable, connector, panel change or firmware control is required. W.U15 and W.R39 retain their overload functions. The W undervoltage comparator sees the upstream feed while A.U26 sees the retained load voltage. These can now differ during a fault.

The [LTC4411 data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/4411fa.pdf) gives an 8–28 mV forward turn-on range and a −4 to 14 mV reverse turn-off threshold at the stated 3.6 V conditions. The status output timing does **not** specify when MOSFET current ceases. STAT is open and CTL is grounded. Confirm the exact S5 land pattern, marking, thermal limits, input bypass and stability with the actual output network. The 100 µF C500 and 100 nF C501 remain in place.

## What changed in the simulations?

[1,280 ngspice rows](pulse.csv) compare the same two upstream faults across five switch behaviours. The table gives separate maxima through **W.U15** for the 4.7 µF candidate group. The C37 reference has no C504. Repeated baseline rows keep each comparison paired.

| Behaviour | Peak reverse | Returned charge | Cases with possible reclosure |
| --- | ---: | ---: | ---: |
| C37 direct feed | 1.411 A | 81.08 µC | — |
| C38 channel held on | 1.305 A | 76.83 µC | — |
| Opens after 1 µs | 0.389 A | 11.04 µC | 0 / 128 |
| Opens after 5 µs | 0.670 A | 12.60 µC | 0 / 128 |
| Opens after 20 µs | 1.244 A | 26.88 µC | 0 / 128 |

**The delays are assumptions.** In all 384 timed comparisons the candidate reduced returned charge and peak current relative to its paired C37 case. The smallest reduction in charge was about 46%. With the channel held on, individual peaks could increase by 0.92%. A real decision needs the measured opening behaviour.

A smaller 1 µF input part gave 68 possible reclosures in 384 timed comparisons. In the slowest group simulated input voltage reached 5.615 V, above the stated 5.5 V operating ceiling. Changing C504 to 4.7 µF suppressed that rebound in this sweep. The larger part itself returns more charge upstream and requires tighter control of total capacitance.

### Model limits

- The [study](../c38_pulse.py) uses the [C37 passive network](../c37/backflow.py) at 5.17 V. It removes drive and applies a hypothetical 10 Ω or 2.5 Ω shunt on REG5 for analysis. Compare the first 150 or 70 µs respectively. The shorter windows and added 1 µH cable cases differ from the earlier study. Never apply these fault loads directly to an assembly.
- Vary the W bank between 50 and 108 µF, switch between 85 and 135 mΩ, loop between 100 and 500 mΩ, active load between 5 and 124 mA and cable between 0.5 and 1 µH. Use 0.5 and 1.1 µF for the smaller bypass and 2.5 and 5.17 µF for the candidate. These values explore sensitivity to bias and tolerance. The stress model retains 125 µF **after** U39 in addition to C504. This exceeds the normal combined qualification limit.
- Model a 100 mΩ channel until OUT exceeds IN by 14 mV, then wait the imposed delay. Ramp conductance to 1 nS over 50 ns and keep the channel open. Flag possible reclosure when IN exceeds OUT by at least 8 mV after opening. Real regulation, hysteresis, reclosure, protection logic and the low-voltage tail are outside this model. Use the smaller-capacitor results beyond first reclosure only to identify a problem. The 20 ns maximum step is reduced to 5 ns for selected extreme cases.

## Electrical and cost limits

| Item | Evaluation assumption |
| --- | --- |
| Running current | C37 allocation of 117.59 mA plus 0.50 mA provisional U39 allowance gives 118.09 mA. Keep total insert draw within 125 mA. Measure U39 current over load and temperature. |
| Forward voltage | The [C37 hot-fuse case](../c37/checks.json) had 77.69 mV above 4.77 V at F1 output. Reserving 50 mV for U39 and 10 mV for copper and contacts leaves **17.69 mV** at the new checkpoint, U39.5. These are allocations. The LTC4411 turn-on threshold alone does not bound loaded drop. The [loaded copper model](pickup.md) predicts 26.85 mV at the same checkpoint using the routed paths. Keep the original planning margin until measured. |
| Charging | C500 and the three 100 nF parts total 120.33 µF at catalogue maxima. Adding C504 gives **125.50 µF**. Screen the total effective charging requirement on both sides of U39 to ≤125 µF and C504 to 2.5–5.17 µF under bias. Reject or revise a failing combination. At 125 µF plus W.C35 the ideal full-limit duration remains 2.730 ms. Measure the actual staged inrush and gate behaviour. |
| One DIY unit | **NZ$873.94** including GST and existing delivery allowances. [element14 NZ 4026045](https://nz.element14.com/analog-devices/ltc4411es5-trpbf/ideal-diode-controller-40-to-125deg/dp/4026045) listed one LTC4411ES5#TRPBF at NZ$11.18 before GST. The NZ$12.86 increase assumes it ships with W.J1. Check stock and freight. [TDK C2012X7R1V475KT000E](https://www.lcsc.com/product-detail/C76651.html) uses a third part from the five already budgeted for W.C2 and W.C4. Free printer access, paid filament and owner assembly are assumed. Professional assembly and X-ray remain unpriced. |

## Evidence needed before adoption

- [ ] Independently review the two node voltages, shared return, C504 effective capacitance, C500 path inductance and stability, surge and loss of either supply. Confirm U39 pulse limits and performance at the actual 5 V operating point. A channel short restores a reverse path. A channel open can leave W.J3 valid with a dead insert. Require safe dry bypass in both cases.
- [ ] On a separately reviewed fixture with independent current and energy limits, record signed U15 and U39 currents, REG5, both U39 voltages, U16 recovery, relay gates and contacts during shutdown, dips, cold start and reclose. Resolve repeated conduction, voltage spikes, latch behaviour and heating. Verify loaded U39.5 at 4.77–5.25 V and local U27 and U28 at 4.75–5.25 V. Keep the [C37 release checks](../c37/TEST.md), including the persistent 25–27 Ω overload hazard. Repeat downstream overload tests with the extra series drop.
- [ ] Check [warm restart at the relay pins](pickup.md) and record both poles of each relay in [pickup.csv](pickup.csv). At 75 °C winding temperature the estimated gain relay pickup requirement can exceed drive by 34 mV. Confirm actual winding temperatures, pickup voltages and local rail margins. [Measure both gain stages separately](pickup.md#catch-two-stuck-relays-that-sound-the-right-volume) to catch two stuck relays even if the final volume is correct.
- [ ] Verify both channels with the actual mixer. Check headroom, noise, clipping, transient clicks, latency, relay dropout and contact bounce. Signal tracks are unchanged. Supply impedance and timing can still affect audio.
- [ ] Confirm the C38-specific parts, fabrication data and placement orientation. The insert is 100 × 100 mm, two layers. All 140 existing component locations are retained. The top stencil has 331 flashes for 120 placements. There are 22 manual locations. The native origin is upper left, with negative Y for exported positions. Do not submit the C37 quote package for C38.

## Reproduce

From the model directory with the repository on PYTHONPATH, KiCad 9 with its system Python bindings, NumPy, SciPy, Pillow, CVXOPT with CHOLMOD and ngspice 44, run the following against a new review directory.

```sh
python3 verify_c38.py --review /tmp/c38-review --mesh --spice
cmp c38/checks.json /tmp/c38-review/checks.json
```

The two flags rebuild the insert copper matrices and rerun the transient study. Omit both for a quicker check against the stored results. The verifier checks all 24 relay pins, schematic and PCB parity, netlist, existing pad positions, unchanged signal routing, the relay logic and the Gerbers against every position and stencil flash. Run [verify_c37.py](../verify_c37.py) separately for the shared power and panel baseline. The [design generator](../c38_design.py) and [routing script](../c38_route.py) derive the insert from C37. Keep the two revisions in separate directories.
