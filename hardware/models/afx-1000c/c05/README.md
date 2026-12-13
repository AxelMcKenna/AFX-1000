# AFX-1000C C05 signal board

**Engineering review only. Hold fabrication and power-up.** Use the [signal project](signal/signal_main.kicad_pro), [schematic](signal/signal_main.kicad_sch) and [PCB](signal/signal_main.kicad_pcb) with [C04 power](../c04/README.md) and the [C03 panel plan](../SOURCING.md). Keep the project directory structure for the shared S06 libraries. The original AFX-1000 is unchanged.

## What one unit costs

The [estimate](cost-check.json) is **NZ$1,603.77**, or **NZ$703.77 above** the NZ$900 limit. This includes 15% GST, NZ$1.856944 per US dollar, US$55 for delivery and US$40 for order minimums and spares. One builder pays for whole lots and surplus. Labour and test equipment are excluded. No supplier has quoted the complete order. Protection and startup circuitry, extra via processing, panel tooling and the sensor PCB could increase the total.

| One DIY unit | NZ$ incl GST |
| --- | ---: |
| Seed3 | 74.72 |
| Signal electronics | 338.08 |
| C04 parts and external adapter | 379.46 |
| Board orders | 249.85 |
| Controls, panel and housing | 166.59 |
| Harness, connectors and assembly supplies | 192.19 |
| Delivery, minimums and spares | 202.87 |

The total uses unrounded amounts. The NZ$9.82 difference from C04 comes entirely from the resistor price assumptions in [costs.py](../costs.py). No credit is taken for assembly time, the seven unpopulated headers or a shared stencil. Even with free signal electronics, the other lots total NZ$1,265.69. With free boards, hardware and shipping including reserves, the four remaining lots total NZ$958.86. The current architecture needs reductions across several lots.

[Purchase comparison](purchase.csv) covers selected lines. [Kitting](kitting.csv) groups existing positions and includes mechanical features. It omits the unplaced A_U201, which still carries a US$20 allowance. For an actual quote, replace each complete lot once in [quotes.csv](quotes.csv) using landed NZ dollars, including GST. Assign freight once. Blank lots retain estimates. The budget check requires all seven entries and a total strictly below NZ$900. Validate coverage and stock separately.

## Circuit change

The [ADC sheet](signal/A_adc.kicad_sch) revises the TLV9024 bias window at A_U107. The board keeps both bias pumps, the original gain and filter networks, DAC resistor matching, converter specification, clocks, bypass, DSP and control assignments. The eight-layer copper, placement, zones and drills are unchanged.

| References | S06 | C05 |
| --- | --- | --- |
| A_R134 / A_R135 and A_R136 / A_R137 | 100 kΩ / 10 kΩ | 115 kΩ / 7.87 kΩ |
| A_R138 / A_R139 | 161 kΩ / 10 kΩ | 249 kΩ / 7.87 kΩ |
| A_R140 / A_R141 | 240 kΩ / 10 kΩ | 249 kΩ / 2.94 kΩ |

The eight 0.01% resistors move to 0.05%, 5 ppm/°C. The [calculation](../verify_c05.py) allows each new part 1,600 ppm total (500 initial, 500 over 100 °C, 400 ageing, 200 assembly) against 1,200 ppm previously. Confirm these limits with actual part numbers and package sizes. Over 4.975–5.025 V, allow ±2 mV offset and another ±0.6 mV combined for common mode, supply rejection and leakage. Each channel and threshold uses 64 combinations of supply, four independent resistor errors and input error.

| Calculated trip range | S06, mV | C05, mV |
| --- | ---: | ---: |
| Lower | −285.929 to −274.091 | −285.299 to −274.386 |
| Upper | −183.982 to −172.765 | −183.749 to −173.270 |

Both windows contain the assumed normal pump range of −256 to −201.98 mV. Using the [E12-R2](../../../electronics/adc_driver/revision2/README.md) minimum internal output of 0.144875 V gives conditional headroom of 0.318145 V against 0.300 V required. Recheck input common mode at the lower reference near 58 mV, pump loading, noise, transient trips, backfeed and partial power. These DC calculations cannot establish audio performance.

## Assembly changes

1. Leave A_J203, A_J602, A_J606, D_J1003, D_J1005, D_J1006 and D_J1007 unpopulated. The links are already on copper. The [32 plated contacts](probes.csv) retain probe access. A plug-in service fixture would require fitted headers or spring probes.
2. Cut the remaining 25 standard headers from [two stock types](headers.csv) following [cuts.csv](cuts.csv). Count columns from one end, reserving a waste column between pieces. The [order](order.csv) pays for five strips of each type, using three single-row and two dual-row strips. NZ$5.39 is included within the existing connector allowance. Confirm body, post dimensions, mating depth, current rating and clearance before accepting the parts.
3. Use the [wiring list](loom.csv) with the [panel position map](../panels/lot-pick.csv). The 171 pins serve 227 terminals, covering 96 LED channels, 32 controls and 10 pots. Use both digital supply pins 25 and 26 per LED connector. Keep each digit's commons together. Use one feed per contact and [13 insulated junctions](junctions.csv) for shared supplies and returns. Confirm harness length, strain relief, current, ground drop and continuity on a physical mock-up.
4. The [stencil study](stencil-study.csv) fits four separate paste fields on one nominal 380 × 280 mm sheet. Coordinates start at top left. The reverse fields are mirrored horizontally. Mask unused areas. Confirm usable margins, foil thickness, squeegee travel, support and registration with the supplier. Regenerate after the ESS layout is complete.

## Verification and release blockers

[KiCad 10.0.8 results](verification.json) match 467 schematic components, 1,680 pin assignments and all 24 C04 interface paths. ERC, refilled PCB DRC and open connections for placed parts are zero. The verifier requires the known parity warning and fails on any other mismatch.

- A_U201 (ESS ES9292QPRO) still needs approved package data, land and paste geometry, placement and routing. Review the TLC5947 thermal lands before ordering.
- Resolve C04 protection and sequencing, review the 199 footprint warnings and obtain a filled and capped via quote for the 488 flagged locations. Follow the C04 release checks.
- Compare both channels to a reference build under load, including input overload, THD+N, dynamic range, response, crosstalk, bypass transitions, startup and shutdown. Exercise all controls and displays during audio tests. No bench results are available.

Reproduce from the repository root with Python 3 and KiCad 10 for C05. Keep KiCad 9 for the separate C04 project. The generator overwrites the derived signal project.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c05_signal.py
KICAD10_CLI=kicad-cli python3 verify_c05.py
python3 c05_costs.py
```
