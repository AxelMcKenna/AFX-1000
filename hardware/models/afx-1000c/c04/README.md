# AFX-1000C C04   /   Shared analogue reference

**Engineering candidate. Hold fabrication and power-up.** C04 replaces the [C02 source board](../power/afx1000c.kicad_pro) in a separate KiCad project. C03 control panels, the 24 logical paths to S06, the original audio PCB and firmware stay in place. Use one source board per unit.

[Project](afx1000c.kicad_pro) · [Schematic](afx1000c.kicad_sch) · [Routed board](afx1000c.kicad_pcb) · [BOM](bom.csv) · [Checks](verification.json) · [Cost](cost-check.json)

## Decision for one unit

The estimate falls from NZ$1,692.89 to **NZ$1,613.59**. The power lot including the adapter goes from NZ$458.75 to NZ$379.46. Seven deleted positions account for NZ$27.85. Changed resistor allowances account for another NZ$51.44 net. The comparison uses unrounded totals, the same C03 catalog, pack rules and exchange rate, 15% GST, and the same delivery and minimum-order reserve. All seven lots lack delivered quotes. No reduction is credited for fabrication or shipping.

The other six lots alone cost an estimated **NZ$1,234.14**. This leaves no path to NZ$900 through power-board changes alone under these assumptions. Protection and startup, via treatment surcharges, panel tooling, sensor PCB, test equipment, redesign and labour remain outside this estimate. Check [purchase lines](purchase.csv) against the [kitting index](kitting.csv) and [C03 buying notes](../SOURCING.md). The two lists overlap. Use the C04 files for quantities and the C03 panel map for carrier locations. Do not buy parts from the allowances.

## Circuit changes

| Stage | C04 implementation |
| --- | --- |
| Source reference | U21 ADR4550BRZ on the separate 6 V pre-regulator now supplies the analogue 5 V, positive and negative control loops through three filters. U4, U12, C30, C31 and R18 are removed. |
| Positive outputs | R17 and C32 filter the 5 V reference before U5. Gains of 1 + 560/200 and 1 + 280/200 set +19 V and +12 V. Single upper arms replace the series pairs, removing R21 and R26. |
| Negative outputs | U6 now uses AGND on its non-inverting inputs. R19 and C33 feed both 150 kΩ injection resistors. At nominal DC, 5 V × 75/76 gives 4.93421 V on INV_REF. Feedback arms of 577.6 kΩ and 364.75 kΩ set about −19.000 V and −11.998 V. |
| Analogue 5 V | U24 and U22 retain the original SET loop and dedicated R240 filter. The 5 V digital converter retains its separate divider including R200 and R201. |
| Monitoring | U506 retains its own REF5025EIDR for the eight precision windows. U25 retains the separate coarse presence and debounce circuit. Neither substitutes for a physical disconnect. |

The [source calculations](../c04_analysis.py) test the negative loops together, including opposite op-amp offsets, shared filter leakage and independent divider limits. The [ADR4550 data sheet, Table 6](https://www.analog.com/media/en/technical-documentation/data-sheets/adr4520_4525_4530_4533_4540_4550.pdf) specifies 80 ppm **per mA** maximum sourcing load regulation. C04 reserves 0.400 mV at 1 mA, correcting the P03 calculation that used amperes. Calculated steady reference load is about 66.4 µA. Filter charging during startup is a separate transient.

There are now 426 fitted positions and 30 ICs. The 0.01% resistor count falls from 37 to two. Each new 0.05%, 5 ppm/°C part must stay within the same 1,000 ppm total allocation. Initial tolerance takes 500 ppm and a 65 °C excursion takes 325 ppm, leaving only 175 ppm for mounting, self-heating and drift. Verify actual parts, voltage coefficients and lifetime limits. If unavailable, retain more accurate parts and reprice.

## What the tests establish

| Rail | Calculated source magnitude, V | Required load magnitude, V | Remaining downward allowance, mV |
| --- | ---: | ---: | ---: |
| +19 | 18.9288–19.0714 | 18.81–19.19 | 103.8 |
| −19 | 18.9279–19.0723 | 18.81–19.19 | 102.9 |
| +12 | 11.9516–12.0484 | 11.88–12.12 | 56.6 |
| −12 | 11.9505–12.0463 | 11.88–12.12 | 55.5 |
| 5 V analogue | 4.9967–5.0153 | 4.975–5.025 | 18.2 |
| 5 V digital | 4.9922–5.0628 | 4.90–5.10 | 70.2 |

These are source calculations. The last column subtracts the P03 dynamic and return allocations of 15 mV for bipolar rails, 3.5 mV for analogue 5 V and 22 mV for digital 5 V. Disconnects, distribution and actual ground drops still need a measured end-to-end budget. The analogue 5 V upper margin after reserve is only 6.2 mV. The ideal loop pole calculation omits finite amplifier response, pass-device dynamics, wiring and parasitics.

Retain both LT3471 converters. Combining the negative loads on one −22 V converter gives a conditional 1.093 A peak at 9.8 V input against the 0.900 A room-temperature screen. Individual estimates are 0.361 A and 0.642 A. This uses 75% efficiency, 1 MHz, 80% of nominal 68 µH, 26/151 mA external allocations and the control and ground current allowances in the calculation. It cannot establish hot operation, startup capacity or transient stability.

KiCad 9.0.2 found zero schematic violations, PCB errors, opens and schematic mismatches. All 199 warnings are embedded footprint differences. Review them before any library update. The [routing inventory](copper.csv) has 1,518 through vias. [Via centres](via-in-pad.csv) overlap 512 same-net pads at 488 distinct positions. Confirm filled and capped processing, including partial overlaps, and quote the entire lot. The PCB remains four layers and 160 × 70 mm.

## Acceptance before use

1. A U21 fault now affects all five analogue rails. Test reference loss, stuck-high output, AGND faults, U6 common-mode operation at its positive supply, injection during partial power, and each input and rail ramp. Verify independent hardware disconnects and startup sequencing before connecting S06. The missing guard remains required.
2. Check shared-reference noise and crosstalk on P03_REF5 and INV_REF. Each traverses about 90 mm of copper with layer changes. Measure coupling from the buck and Ćuk paths, return continuity, reference settling and loop gain with real capacitor bias, temperature and load. Test simultaneous lighting, SD, relay and audio transients, including one missing rail.
3. Preserve the [reference audio and bypass tests](../README.md#audio-and-controls). Compare the same S06 at matched gain on reference and C04 supplies. Verify output swing, THD+N, noise, separation, frequency response, clipping, latency and switching transients. ESS land approval, routing, thermal tests and physical qualification remain open. There is no measured performance comparison.

## Reproduce

Use Python 3.11+ with NumPy, KiCad 9.0.2 and its standard libraries. From the repository root run the following commands. The checked-in PCB is the routing source. The first Python command regenerates only the source description, schematic, BOM and project metadata.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 shared_reference.py
/usr/bin/python3 copper.py c04
python3 verify_c04.py
```

The verifier reads an exported KiCad netlist, checks each declared pin, rejects six deliberately incorrect ratios or connections, replays 73,728 monitor corners, checks the C03 panel maps and pins S06 by hash. The [verification record](verification.json) binds the C04 board and schematic. Run the original [C03 checks](../README.md#routing-and-verification) separately for the earlier project.
