# AFX-1000C · C18 assembly review

**Hold fabrication.** The estimate for one complete DIY unit is **NZ$646.78** including GST, delivery, minimum purchases and filament. The NZ$3.22 margin depends on the supplier accepting a custom stencil at its starting price and one successful local touch-chip installation. The [acceptance record](TEST.md) lists the missing physical and supplier evidence.

[Assembly checks](checks.json) · [Order quantities](orders.csv) · [Cost assumptions](cost-check.json) · [Quote form](quote.csv) · [C17 electronics](../c17/README.md)

## Choose the assembly process before ordering

The factory fits the AS5600 lever sensor at U16 and leaves the MPR121 touch controller at U15 for local reflow. C18 keeps the C12 panel copper, C14 power board, C17 audio insert, C15 firmware, case, spring lever and harness. The X-Pad still reads eight electrodes. There is no change to audio routing, algorithms or control timing. Real audio quality and fault handling remain unverified.

| Build | Local panel work before through-hole assembly | Estimated NZD |
| --- | --- | ---: |
| C18 | Install one 3 × 3 mm QFN at U15 with the shared stencil | 646.78 |
| C18 with one spare U15 | Same process with a spare available | 652.31 |
| Fully populated panel | Factory fits both sensors using the earlier 163-placement files | 666.54 |

**The fully populated panel is the easier build.** Choose C18 only with access to magnification, controlled local reflow and suitable inspection. This moves 20 fine-pitch connections to the builder. A missing touch controller inhibits normal operation. The alternative keeps both sensors on the factory order and costs NZ$19.76 more. Both paths still require assembly of the separate power and insert boards.

![Shared stencil alignment with the spare bare panel supporting the main foil and the narrow end centred over U15](assembly.svg)

## Keep these three jobs separate

| Job | Matched files | Required outcome |
| --- | --- | --- |
| Factory panel | [BOM](panel/assembly-bom.csv) · [Positions](panel/positions.csv) · [Panel top paste](panel/panel-F_Paste.gbr) | Two of five panels assembled, 162 placements each. U16 present and U15 absent. Use the generated C18 panel plot ZIP. |
| Owner stencil | [Foil profile](stencil/shared-profile.gbr) · [Foil openings](stencil/shared-paste.gbr) | One custom 0.10 mm frameless foil, 100 × 98.48 mm. Profile is the outside cut. Keep the two patterns together at the plotted positions. |
| Owner electronics | [Power](../c14/power/bom.csv) · [Insert](../c17/audio/bom.csv) · [Orientation](../c17/orientation.csv) | The wide end prints power-board paste. The narrow tab prints only U15. The audio insert is assembled separately. |

**The older 162-placement option leaves the opposite chip off.** Match by reference designator. Regenerating panel paste directly from the C12 board includes both ICs. The C18 review export changes only top paste inside the panel fabrication ZIP. Never send the shared foil as the factory paste layer.

## Assembly sequence

1. Begin with the [enclosure fit checks](../c12/ASSEMBLY.md). For the sensor installation use the C18 sequence here in place of the older owner-U16 instructions. Leave all tall and through-hole parts off. Check the U16 mark, switch orientation and the twenty bare U15 lands before work.
2. Confirm the foil is flat and clean. Prove both patterns on spare bare boards from their respective lots. Align one pattern at a time with the unused region masked. When printing the power board, keep the projecting tab supported. Clean the foil completely between uses.
3. Place a spare bare panel of the same thickness against the front edge of the populated panel to support the wide foil. Hold both level. The tab enters from the front and its left notch clears R11. The centre of U15 is 104 mm from the left and 32 mm from the front. The lower-left foil origin sits 54 mm right and 64 mm forward of the panel origin. Align under magnification by the actual lands. Confirm the tab clears C12, C13 and R11 and lies flat.
4. Use a narrow blade on the tip, then lift vertically. Check all twenty prints for separation and consistent fill. The centre must remain clear. Remove the foil and support board before heating. Reject smeared deposits and clean before retrying. Keep paste and tape residue off the insulated electrodes.
5. U15 pin 1 is at the upper left, on the left row nearest C13. Align using the package dot and the footprint. Follow a qualified local reflow process for the actual paste and component lots. Check adjacent components for disturbed joints. Confirm hidden joint integrity, isolation and electrical behaviour before continuing with the C12 through-hole steps and [harness](../c12/harness.csv).

The 106 power paste flashes merge into 102 physical openings because four overlapping pairs form the corner lands of the power switch. Including U15 there are 122 openings. Minimum nominal web is 0.20 mm. Minimum area ratio at 0.10 mm foil thickness is 0.833. The closest computed footprint envelope is C13, 0.515 mm away. These are geometry checks. Foil distortion, tolerances and actual paste transfer need a trial.

## What the price covers

The [new listings](sourcing.csv) showed 1,178 [MPR121QR2](https://www.lcsc.com/product-detail/C91322.html) at US$2.5909 and 2,312 [G5V-2-DC5](https://www.lcsc.com/product-detail/C27269.html) at US$1.5288, each available singly. Use the standard 50 Ω, 500 mW relay. Check traceability and availability, particularly for the older touch IC. Loose stock is independent of [factory inventory](../c12/controller/sourcing.csv). Confirm the factory can allocate two AS5600-ASOT and two LP5866RKPR before selecting this route.

The estimate pays for five of each board and both assembled panels. It assumes existing tools, free printer access, one full filament spool and unpaid labour. It keeps the C17 exchange assumption of NZ$1.856944 per US dollar and 15% GST on USD amounts including delivery. NZD inputs include tax. There is no credit for unused parts. New tools, a second spin or paid rework would add cost.

[Factory rates](https://jlcpcb.com/help/article/pcb-assembly-price) cover 1,090 joints, three extended feeders and two QFN inspections across the pair. The [stencil page](https://jlcpcb.com/pcb-stencil) lists a US$3 starting price and supports custom frameless outlines and multiple designs. The special cut, minimum margins and any premium still need written confirmation. **NZ$327.68 remains allowances.** At fixed other prices, a US$4.51 foil or combined delivery of NZ$120.67 would break the strict target. A 10% increase in allowances raises the estimate to NZ$679.55.

Enter documented GST-inclusive totals in a copy of the quote form. Run `python3 c18/quote.py path/to/copy.csv` from the model directory. Blank forms and totals of NZ$650 or more fail. Validate the evidence separately.

## Reproduce

Use the [C17 toolchain](../c17/README.md) with Python 3.12, Gerbonara 1.6.3 and Shapely 2.2.0. From the repository root, use a fresh output directory.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 verify_c18.py --review /tmp/c18-review
cmp c18/checks.json /tmp/c18-review/checks.json
```

This reruns the KiCad checks and evaluates the saved simulation tables. Add `--spice` to rerun the C17 sweeps. To regenerate inputs after a design change run `python3 c18_costs.py`, then `python3 c18_stencil.py /tmp/c17-review --write` against fresh C17 exports and `python3 c18_guide.py`. Check the regenerated data before repeating the review.
