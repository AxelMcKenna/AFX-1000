# AFX-1000C · C16 engineering review

**Superseded by [C17](../c17/README.md).** C16 lacks high reference detection and local timer hold-up. Retain these files for comparison only.

**Hold fabrication.** The revised insert passes the simulated loss test that the earlier bias circuit failed. No prototype has validated the reference, switching, audio or mechanical fit. The delivered cost is an estimate. Start with the [acceptance checklist](TEST.md) before committing to boards.

[Independent findings and corrections](REVIEW.md) · [Checks](checks.json) · [Order quantities](orders.csv) · [One-unit cost](cost-check.json) · [Quote form](quote.csv)

| Matched set | Files | Assembly notes |
| --- | --- | --- |
| C16 insert | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [121 parts](audio/bom.csv) | Fit C55, C56 and R60–R64. U34 faces the opposite direction from U33. D24 stripe goes to A24. |
| C14 power | [PCB](../c14/power/power.kicad_pcb) · [BOM](../c14/power/bom.csv) | R6 is 8.2 Ω, R7 is 6.8 Ω. Use the specified pulse ratings. R10 is 75 kΩ and C11 is 4.7 µF. |
| C12 controls and enclosure | [Panel](../c12/controller/panel.kicad_pcb) · [Fit and assembly](../c12/ASSEMBLY.md) · [Harness](../c12/harness.csv) | Keep the lever, four lid plugs and previous case. The owner-162 option requires hand fitting U16. |
| Seed3 65 MB | [C15 timing](../c15/firmware/Timing.h) · [Binary check](../c15/firmware/build-check.json) | Reuse the c15 application and verify bootloader compatibility on the target first. |

## Why the reference changed

When the 24 V feed falls, a divider moves the output amplifier's DC bias while the processed signal is still connected. The output coupling capacitors pass that change to the mixer. A longer startup delay cannot prevent it.

U36 now sets a roughly 11.6 V reference. R52 isolates the reference from the 100 µF reservoir at C51. R59 and R54 feed the rail monitor U33 directly. R53 and R63 feed a second monitor U34 from the filtered bias. Either low voltage inhibits the relay. U34 also holds U33 in reset so that the C55 recovery delay starts after both checks clear. The new circuitry fits the existing insert outline and harness. It adds eight placements over C15.

The codec, output amplifier, feedback values, 48 kHz processing, controls and effect set are unchanged. At 22.10 V the calculated worst remaining margin for the previous 6.6085 V RMS MAIN target is **0.36 V peak** after a 2% output allowance and 0.30 V amplifier reserve. The revised bias changes positive and negative clipping margins. Verify the real clipping levels, noise and distortion on both channels. The calculated 18.8 ms of nominal-level swing after the low trip is separate from the 5 ms transfer requirement. Full-level audio may clip during supply collapse.

## Assembly checks

- U26, U32, U33 and U34 use [TPS3808G18DBVR](https://www.ti.com/lit/ds/symlink/tps3808.pdf), marking AVR. Leave U34 pin 4 open. Fit the qualified 1.5 µF C55 at U33 pin 4. U25 and U27 remain G33.
- U36 uses the [TL431BIDBZR](https://www.ti.com/lit/ds/symlink/tl431.pdf) DBZ pinout. Pin 1 is cathode, 2 is REF and 3 is anode. TL432 interchanges the first two pins. Fit R51 at 4.32 kΩ with at least 0.1 W nameplate and confirm derating. R52 is 3.3 kΩ. R61 and R62 are 36.5 kΩ and 10 kΩ.
- Check the [insert orientation table](orientation.csv) against a top view before soldering. Its Y axis is positive up. U34 pin 1 is at the lower right and U36 pin 1 at the upper left. Fit the three 100 µF 35 V radial capacitors positive to pad 1. Keep C502 separate. Screen C414 and C434 as a pair before installation.
- Startup waits 12.5 s. Manual rearm takes at least 550 ms with healthy rails. Loss of permission can latch a fault until a cold restart. The controller cannot observe the physical contacts directly.

## One complete DIY unit

**NZ$642.12** including 15% GST, delivery, order minimums and one spool with free printer access, owner labour and tools. The estimate includes NZ$357.49 of allowances. NZ$7.88 remains to the ceiling. A 10% increase in allowances gives NZ$677.87. Factory fitting U16 gives NZ$650.78. Additional capacitor screening purchases or freight can exhaust the margin.

The [G18 listing](https://www.lcsc.com/product-detail/C129330.html) showed 9,882 pieces with a one-piece minimum at US$0.4576 each. The [TL431B listing](https://www.lcsc.com/product-detail/C41283.html) showed 41,900 pieces with a five-piece minimum at US$0.0698 each. The estimate pays for four supervisors and five references. Reconfirm availability and every passive lot at checkout. Fill a copy of the quote form with documented NZD totals including GST. Run `python3 c16/quote.py path/to/copy.csv` from the model directory. A blank form must fail.

## Reproduce

Use KiCad 9.0.2 with its Python bindings and footprint libraries, Python 3.12, C++20 and ngspice 44.2. Run from the repository root. Regeneration replaces derived insert files. Use a fresh review directory.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c16_design.py
python3 verify_c16.py --review /tmp/c16-review --spice
cmp c16/checks.json /tmp/c16-review/checks.json
cmp c16/orientation.csv /tmp/c16-review/insert-orientation.csv
```

Omitting `--spice` checks the stored tables without rerunning ngspice. The exported files are for engineering review. Keep owner-162 and factory-163 stencils and placement files together with their respective BOMs.
