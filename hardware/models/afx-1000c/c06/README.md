# AFX-1000C C06 | Power architecture

**Hold fabrication and power-up.** This is a routed source and monitor prototype. Pair it with [C05 signal and wiring](../c05/README.md) and the [C03 panel plan](../SOURCING.md). C04 remains available for comparison. The converter change reduces parts but places new demands on sequencing, heat removal and noise control.

[KiCad 9 project](afx1000c.kicad_pro) · [Schematic](afx1000c.kicad_sch) · [PCB](afx1000c.kicad_pcb) · [BOM](bom.csv) · [Verification](verification.json) · [Cost](cost-check.json)

## Start with the load

- At +4 dBu nominal and 20 dB headroom, a sine needs 0.775 × 10^0.2 × 10 × √2 = 17.37 V peak at the load. Allow for the output network, gain error, DC offset and driver swing. Keep the [master driver](../../../electronics/output_stage/README.md) on ±19 V. The OPA1612 stages cannot run on that supply. Keep ±12 V for them.
- The −10 dBV send/return path needs 3.16 V RMS full scale. Keep the 102 dB send/return and 98 dB master SNR goals. With 20 dB headroom, the 119/120 dB differential converter example in the [audio screen](../../../electronics/audio_budget.py) gives about 96.5 dB at nominal level, even before analogue noise. Retain the external ESS path, clock, DSP, gain networks and dry bypass.
- Keep the low-noise analogue 5 V rail independent of the digital buck. All 24 supply, sense and permission assignments are checked. The signal board, 96 LED channels, controls, sample memory and firmware are unchanged. No claim of measured equivalence follows from this.

## Generate only two raw bipolar rails

C04 used separate boost and Ćuk pairs with six magnetic components. C06 uses one [ADP5071AREZ](https://www.analog.com/media/en/technical-documentation/data-sheets/ADP5071.pdf) and two identical 33 µH inductors. Each output feeds two independent linear regulators. R8 and R9 distribute part of the ±12 V regulator loss into the PCB. The legacy RAW_P17 and RAW_N17 names identify **load-dependent** filter outputs that can approach the full raw voltage at light load.

| Item | Positive | Negative magnitude |
| --- | ---: | ---: |
| Nominal raw voltage | 22.16 V | 21.60 V |
| Conditional DC interval | 21.596–22.728 V | 20.990–22.214 V |
| Allocated raw load | 191 mA | 236 mA |
| Estimated peak switch current | 0.688 A | 1.066 A |
| Minimum switch limit | 2.000 A | 1.200 A |
| Margin to 39 V before ringing | 15.27 V | 2.59 V |
| Remaining ±19 V dropout margin | 0.525 V | 1.468 V |
| Remaining ±12 V dropout margin | 2.224 V | 2.406 V |
| R8 / R9 full-load dissipation | 0.834 W | 1.090 W |

U1 uses the exposed-pad TSSOP pinout in Rev E Table 5 and Figure 53. SW1 feeds the positive Schottky anode. SW2 goes to the negative Schottky cathode and L2 returns to ground. The two enable pins share a divider from the digital source. SEQ and SLEW connect to VREG. Frequency is nominally 1.2 MHz. Confirm SYNC grounding, ripple, clock interaction and switching currents on the installed assembly.

The [analysis](../c06_analysis.py) uses 9.8–13.2 V, 1.13–1.27 MHz, ±20% inductance, ±1.5% feedback/reference, ±0.25% per feedback resistor, 100 nA bias, 100 mV additional raw uncertainty, 0.3–1 V diode drop and 75% conversion efficiency. The two bucks use an 85% allocation. At 2.4 A digital load the estimated low-line steady input is 3.10 A against the 4 A profile. R107 retains the 4.02 kΩ eFuse setting. Validate the adapter, fuse, voltage overshoot, efficiency, peak inductor saturation and actual hot limits.

The first-pass compensation screen uses 21–50 µF effective output capacitance, the Rev E transconductance range and the right-half-plane zero criterion on pp. 19–21. Measure effective capacitance, stability and step response with both post-regulator loads. The series branches and active SET loops change the impedance. The calculation assumes continuous conduction at full load and gives no stability guarantee at light load.

## Startup is a blocking issue

At the calculated 31.73–31.99 ms typical soft start, a simultaneous linear rise with local bulk at 120% nominal adds about 80 mA per rail. Full load during this rise gives a negative switch estimate of **1.386 A**, above the 1.2 A minimum limit. With the external 25 mA and 150 mA branches isolated, it falls to 0.682 A. Neither case models remote capacitance, actual current-limit timing or a partially powered codec.

1. Keep hardware load switches open and wet processing inhibited through source startup. J106 pin 4 provides coarse source readiness. It cannot isolate a load.
2. A separate interlock must check source limits, then slew-limit remote charging before admitting normal load. Require loss of any permission to force a safe shutdown. Keep J501–J504 sensing at the protected loads.
3. Validate the real ramp, short-circuit energy, reverse current, abrupt removal and restart. Do not bridge the source connectors to the signal board. The downstream protection and startup circuit remains unfinished.

## Manufacturing and checks

The four-layer 160 × 70 mm PCB has 402 fitted positions versus 426, 29 ICs versus 30 and four total inductors versus eight. Both switch nodes stay on F.Cu with zero vias. The [copper inventory](copper.csv) records 1,388 through vias. The [pad audit](via-in-pad.csv) flags 456 overlaps at 432 distinct via centres, down from 488. Include filled and capped vias and partial-overlap review in the quote. Nine ground vias sit under U1. Confirm the pad pattern, paste reduction, actual thermal resistance and the derating of both 2 W resistors.

KiCad 9.0.2 finds zero ERC violations, PCB errors, opens or schematic mismatches on C06. Review all 176 library footprint differences. The verifier checks the independent pin list, 73,728 monitor cases, the original post-regulator DC budgets, the C05 native file hashes and negative tests for wrong component values and reversed D2. The known A_U201 ESS footprint gap on C05 remains. Recheck the thermal lands, routing and stencil after the approved package arrives. Regenerate both power paste fields before using the old C05 stencil study.

Before accepting audio performance, compare both gain modes under maximum display, processing and relay activity. Measure response, weighted noise, clipping, THD+N, interchannel leakage, switch spurs, bypass transitions and recovery against the original reference hardware. Neither unit has bench results here.

## Landed cost for one

**NZ$1,571.70 including 15% GST and delivery allowances** is NZ$671.70 above target. The NZ$32.07 reduction uses the same C05 assumptions including US$55 delivery, US$40 minimums/spares and NZ$1.856944 per US dollar. The [ADI list](https://www.analog.com/en/products/adp5071.html) is US$4.02 at 1,000 units. The one-off allowance is US$6.834 (1.7 times list), pending a real quote. Each power resistor carries US$0.50. There is no PCB, stencil or labour credit. See [selected purchases](purchase.csv) and [kitting](kitting.csv). The ESS allowance is in the signal estimate despite the missing footprint.

Even free power electronics would leave NZ$1,224.31. Waiving all PCBs, wiring, consumables, delivery and reserves instead leaves NZ$926.79. This architecture cannot reach NZ$900 under the current assumptions. Protection, extra via processing, tooling and sensor PCB costs are open. DIY labour and test equipment are excluded. Replace complete landed lots once in [quotes.csv](quotes.csv), then run the cost check. All seven entries and a total below NZ$900 are required to pass the price screen.

## Reproduce

Run from the repository root with Python 3, KiCad 9 and its Python bindings. The schematic generator preserves the checked-in PCB, which owns the placement and routing. C05 uses KiCad 10 separately.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c06_power.py
/usr/bin/python3 copper.py c06
python3 verify_c06.py
python3 c06_costs.py
```
