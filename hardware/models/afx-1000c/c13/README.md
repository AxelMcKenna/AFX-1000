# AFX-1000C · C13 line supply revision

**Prototype review only. Hold PCB orders.** C13 replaces the insert's isolation diode and its footprint. It retains the C12 panel and power boards, 21-wire harness, printed parts and audio circuit. No new board, wiring or hand-soldering step is required for a new build. Use the C13 insert artwork for this part.

[Checks](checks.json) · [Startup sweep](startup.csv) · [Parts to purchase](orders.csv) · [Test record](TEST.md) · [C12 comparison](../c12/README.md)

| Use together | Layout | Instructions |
| --- | --- | --- |
| A · **C13** insert | [KiCad project](audio/insert.kicad_pro) · [Schematic](audio/insert.kicad_sch) · [PCB](audio/insert.kicad_pcb) · [Parts](audio/bom.csv) | D24 is STPS2L40AF. Fit the cathode stripe on the left at pad 1 (A24), with the C13 label upright in the board editor. D2 remains SS16. |
| W · C12 power | [PCB](../c12/power/power.kicad_pcb) · [Parts](../c12/power/bom.csv) | Keep the sealed 5.1 V supply, electronic breaker, boost protection and both 10 Ω resistors. |
| P · C12 controls | [PCB](../c12/controller/panel.kicad_pcb) · [Assembly and mechanical fit](../c12/ASSEMBLY.md) | Select one placement option, including its matching paste plot. Use the [existing harness](../c12/harness.csv). |

## Why the change works

The [converter](https://www.pololu.com/product/5588) is specified at 24 V ±4%. At its 23.04 V low end, each volt lost in the filter, cable and diode counts against the 22 V target at C54. Keeping both resistors, the 220 µF and 47 µF capacitors and the bleed path preserves the passive filter values and stored-energy design. The reduction comes from the forward voltage of D24.

The [ST data sheet](https://www.st.com/resource/en/datasheet/stps2l40.pdf) specifies a maximum forward drop of 0.39 V **at 1 A pulsed and 25 °C**. The board draws much less. The specification alone cannot guarantee performance for continuous operation across temperature. C13 requires a measured drop of at most **0.44 V at the 20 mA design load** over the use range. Reject a lot that misses this test.

| Analytical case at 20 mA | A24 | Margin over 22 V |
| --- | ---: | ---: |
| C12 published assumptions, 0.60 V diode | 22.011 V | 11 mV |
| Same calculation with 0.39 V for comparison | 22.221 V | 221 mV |
| C13 acceptance limit of 0.44 V | 22.171 V | 171 mV |
| C13 with additional allowances below | **22.108 V** | **108 mV** |

The last row allows 0.50 Ω round-trip wiring, 50 mV additional negative ripple or sag, 1% resistor tolerance and another 0.5% drift (100 ppm/K over 50 K). R6 also carries the bleed current, bounded using 24.96 V and the lowest bleed resistance. These are explicit design assumptions. The old and new voltage drops are estimates, so the table cannot establish an actual improvement in a built unit.

At 25 mA the same calculation leaves only 4 mV. At 26 mA it fails. A diode dropping 0.60 V also fails the expanded test. Confirm the real current, ripple and trough voltage under stereo load. Measure shutdown leakage and reverse peaks because the new diode has a 40 V reverse rating, down from 60 V on SS16.

## What was verified

- The four-layer insert retains all 111 placements. Only the two supply nets at D24 change routing. ST drawing DS2146 Rev 6, figure 21 gives 1.20 × 1.52 mm pads, 3.12 mm gap, 4.32 mm pitch. The verifier checks the footprint and both flashes in copper, mask and paste. The top marking is F2L4.
- KiCad checks all three boards, including schematic parity and drill alignment. The power and panel files come directly from C12. The C13 review archive contains a single insert revision.
- 64 ngspice runs span both gain modes, reservoir tolerances, two converter targets, start delays, ramp rates and diode offsets. Minimum settled A24 was 22.152 V before the separate 50 mV ripple allowance. Maximum absolute modelled muted output at 10 µs after relay closure was 2.13 mV. The model uses a one-way power-limited source, a piecewise diode and an idealised left channel. It omits converter switching, reverse leakage, real contact bounce, codec behaviour and thermal shutdown. These are simulations. No hardware or audio measurements are available.

## One-unit budget

[Estimated cost](cost-check.json) remains **NZ$648.78** including GST and delivery with the owner installing U16, or NZ$657.44 with all top placements fitted. The estimate keeps the previous NZ$9 grouped allowance for protection parts, now including STPS2L40AF. The new part has no verified delivered price. Only NZ$1.22 remains across the whole bill. Check quantities and freight in a copy of [quote.csv](quote.csv) with `python3 quote.py path/to/copy.csv`.

## Reproduce

From the repository root with KiCad 9.0.2, its libraries, pcbnew for system Python and ngspice 44.2 on PATH, use an empty review directory.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c13_design.py
python3 verify_c13.py --review /tmp/c13-review --spice
cmp c13/checks.json /tmp/c13-review/checks.json
```

The design script regenerates the schematic, libraries for its symbols and order lists. The routed PCB is an editable master. Use `python3 c13_spice.py` to regenerate the simulation CSV after intentional model changes.
