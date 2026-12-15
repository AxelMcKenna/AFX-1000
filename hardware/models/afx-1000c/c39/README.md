# AFX-1000C · C39 gain relay insert

**Engineering review only. Hold fabrication and powered use.** C39 improves the calculated restart margin of both gain relays while keeping the 100 × 100 mm two-layer insert, H1 bypass, C37D S2 supply, C21 panel, C33 firmware, enclosure and 21 wires. It retains the [C38 reverse-current circuit](../c38/README.md) and its unresolved power tests. Use C39 placement, stencil and order files together. The C37 baseline and C38 alternative remain separate.

[Interactive assembly map](assembly.html) · [Schematic](audio/insert.kicad_sch) · [PCB](audio/insert.kicad_pcb) · [Parts](audio/bom.csv) · [SMT BOM](insert-bom.csv) · [Positions](insert-positions.csv) · [Manual operations](non-smt.csv) · [One-unit order](orders.csv) · [Checks](checks.json)

![C39 gain relay positions, part identification and contact check](relays.svg)

## Why change these two relays?

In SEND, K2 opens the input feedback branches and K3 closes the output feedback branches. The intended changes are +6.02 dB and −6.02 dB at 1 kHz. If both stick, the final output can sound right while the ADC sees the wrong level. The [C38 study](../c38/pickup.md) identified little voltage margin for switching again when the windings are hot.

C39 uses **two TE IM21GR monostable relays** with one 82 Ω high-power resistor in each return. The resistor drops more voltage when the coil draws more current. As the winding warms and its resistance increases, more of the available voltage appears across it. Separate resistors keep a difference in coil resistance from setting the current in the other branch. Q2 and the D2 clamp are shared. No switching converter, PWM or extra harness is needed.

| Screen | C38 | C39 |
| --- | ---: | ---: |
| Maximum room pickup per gain relay | 4.00 V | 2.55 V |
| K3 pickup margin, 70 °C winding, other coils at 0 °C | +45 mV | +318 mV |
| K3 pickup margin, 75 °C winding, other coils at 0 °C | −34 mV | +284 mV |
| K3 pickup margin, all coils at 75 °C | −25 mV | +289 mV |
| Running insert current allowance at 5.25 V, cold | 118.09 mA | 110.20 mA |
| One DIY unit including GST and delivery allowances | NZ$873.94 | NZ$892.11 |

The margins use voltage divided by resistance, including supply droop, and take the lower of two copper grids. Winding temperature is a stress input. It is **not** a predicted enclosure temperature. The 0.4%/°C copper coefficient and constant pickup current are approximations. Confirm the actual winding temperature, drive range and pickup after reflow.

## Parts and assembly

1. Match K2 and K3 to **TE 2-1462039-6**, IM21GR, 3 V DC, 180 Ω ±10% at 23 °C, gull wing, non-latching. Review the [TE IM data sheet, Rev 0117](https://www.farnell.com/datasheets/2239850.pdf), pages 1–5. The ordering table directs the user to check the application for this version. Obtain the current specification and confirm continuous operation, restart, polarity, low-level contacts, packing and the exact lot before adoption.
2. On the component side pin 1 is positive and pin 8 is the winding return. The body centres stay at (28, 42) and (55, 42) mm. The new pads are 2.0 × 0.7 mm on 6 mm row centres. The Omron pattern used 1.8 × 0.8 mm on 7 mm centres. **Do not fit an IM21GR on the C38 board or a G6K on C39.** Keep the same H1 K1.
3. R540 and R541 must be **Vishay CRCW120682R0FKEAHP**, 82 Ω, 1%, high-power 1206. Both are top-side placements. Check the actual packages, resistor derating and dry-pack history. Inspect the joints. With all supplies unplugged, check the two paths against the [pin map](assembly.html). Each relay pin 8 connects to pad 1 of its own resistor. Both resistor pad 2 ends connect to Q2.3 and D2.2. Verify isolated resistor and winding values before soldering. Parallel paths affect in-circuit measurements.
4. Use the [C37 wiring guide](../c37/wiring.html) for the unchanged connectors, with the C39 map for insert parts. The locator labels insert work as Owner for the DIY estimate. The SMT files also support a separate assembly quote. The insert has 122 top placements, 335 paste openings and 22 manual locations. The 118 other SMT positions and all 22 manual positions carry over from C38. The orientation drawing uses positive Y down. The exported placement file uses negative Y down. Confirm feeder rotation with the assembler.

## Voltage and heat

[The calculation](../c39_dc.py) reduces the [routed copper](copper.json) at both grid resolutions to a common driver and two private return paths. It retains the C38 125 mA load envelope as a stress case, even with the lower running demand. The 1,728 supply cases use the same contacts, cables, fuse, 100 mΩ drivers, control loads and assumed 50 mV U39 loss as [C38](../c38/pickup.md#what-the-supply-model-covers). The largest change between grids is 0.314 mV or less. U39 output reaches a minimum of 4.7968 V. The lower local U27/U28 supply is 4.7917 V.

The lowest modelled voltage across a **coil plus its series resistor** is 4.7826 V. Use the worst resistor at 83.64 Ω, allowing 2% total variation. The low winding resistance is 162 Ω multiplied by the copper temperature factor. At 75 °C that divider gives 3.351 V at the coil against 3.080 V estimated pickup, a **270 mV** margin. At 85 °C it gives 201 mV margin. K1 then has 107 mV. These fixed-load bounds and the 42 coupled calculations above are separate estimates of the same margins.

**The new tradeoff is coil overdrive.** With a 5.25 V branch, a high-resistance hot winding and an 80.36 Ω series resistor, coil voltage can reach 3.962 V, about 1.32 times nominal. The highest calculated winding dissipation is 78.4 mW in a separate cold case. The 50 mW catalogue figure is at nominal drive. Confirm the TE operating curves at the actual ambient, duty cycle and contact current. Check temperature rise in the closed enclosure. Do not infer approval from the graph alone.

| Condition at 5.25 V | Current or dissipation bound | Implication |
| --- | ---: | --- |
| One cold gain branch | 23.09 mA | Both branches plus K1 and 25.5 mA other load stay below 125 mA |
| Each resistor, intact winding | 43.4 mW | Measure heat near Q2, the bypass components and the audio feedback traces |
| One shorted winding | 152.46 mA total, 343 mW in one resistor | Below the 172 mA lower trip screen. Treat as a sustained local heat source |
| Two shorted windings | 194.71 mA total upper bound | Can enter the trip band. A high-side bound cannot prove shutdown at low voltage |
| Bypassed series resistor | Up to 5.25 V directly on a nominal 3 V winding | Reject bridges or wrong parts. A bypassed resistor can overheat a coil without a trip |

The 0.75 W resistor rating depends on temperature and the mounting conditions. Verify local pad and film temperatures, copper spreading and nearby parts under independently limited fixture conditions. **Never short or bypass parts on a live insert.** Check an open winding or resistor for a one-sided range change. Characterise the shared flyback path, D2 current, the Q2 drain peak and any delayed release or reclosure. A correct logic command cannot detect a stuck contact.

## Verify one serial

After independent electrical clearance, use the [pickup and range procedure](../c38/pickup.md) with the C39 differences below. Preserve the [C37 system checks](../c37/TEST.md) and [C38 evidence requirements](../c38/README.md#evidence-needed-before-adoption). These include the persistent 25–27 Ω overload risk, U39 opening and restart, the 125 µF effective charging limit and supply sequencing.

- Use the C39 map and the actual installed parts. K1 keeps its 3.75 V room pickup screen. K2 and K3 use **2.55 V at 23 °C**. Measure each winding differentially from pin 1 to pin 8. Using Q2.3 as the return would include the resistor and overstate the coil voltage. Never apply the 5 V feed directly to the loose 3 V parts.
- Copy the [winding template](../c38/pickup.csv) and [range template](../c38/ranges.csv). Record room and hot results and raw evidence from one serial. Use the C39 checker below. It applies the revised limits, flags implausibly high minimum coil readings and checks the actual C39 feedback connections. Check peaks and thermal compliance separately.
- Check both channels through MAIN → SEND → MAIN and rapid reversals. Verify the 20 ms dry wait, 30 ms gain settling interval, both poles and K1 remaining dry during gain changes. Recheck the [stereo level, headroom and noise procedure](../c36/audio/README.md) with the actual mixer. Four audio nets have local routing changes. Equal resistor values and unchanged close parallel trace lengths cannot prove identical noise or distortion.

From the model directory, use the following offline commands. The first two need only Python 3 and the adjacent C38 templates and scripts. Exit 2 indicates malformed records, 1 flags a limit and 0 covers only the supplied measurements.

```sh
python3 c39/bench.py --test
python3 c39/bench.py --records /path/to/pickup.csv /path/to/ranges.csv
```

## One unit delivered in New Zealand

The [complete estimate](orders.csv) removes NZ$6.58 for two G6K parts, adds NZ$22.38 for two [element14 2748121 relays](https://nz.element14.com/te-connectivity-axicom/im21gr/signal-relay-dpdt-2a-250vac-smd/dp/2748121) and NZ$2.37 for ten [1738997 resistors](https://nz.element14.com/vishay/crcw120682r0fkeahp/res-82r-1-0-75w-1206-thick-film/dp/1738997). Prices include 15% GST. Two resistors are fitted. The estimate assumes shipment with the existing element14 parcel, free printer access, paid filament and owner assembly. Professional assembly, X-ray and test gear are extra. Confirm stock, part identity, minimums and freight at checkout.

A second [element14 listing, 274812101](https://nz.element14.com/te-connectivity-axicom/im21gr/signal-relay-dpdt-2a-250vac-smd/dp/274812101) showed the same manufacturer number at NZ$4.95 before GST. If that rate applies to two units with the same delivery and packaging, the estimate falls to about NZ$881.12. The order list retains the standard listing.

## Rebuild the evidence

Use the [C38 prerequisites](../c38/README.md#reproduce) and fresh output directories. The first command repeats the baseline transient comparison. Its switch delays remain assumptions. C39 inherits the same entry circuit and still needs its own measured load waveforms.

```sh
python3 verify_c38.py --review /tmp/c38-base --spice
python3 verify_c39.py --review /tmp/c39-review --mesh
cmp c39/checks.json /tmp/c39-review/checks.json
```

[Design source](../c39_design.py) · [Route changes](../c39_route.py) · [Pin and trace checks](../c39_inspect.py) · [Verifier](../verify_c39.py)
