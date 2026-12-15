# AFX-1000C · C17 insert review

**Hold fabrication.** The current one-unit estimate is **NZ$658.93** including GST and freight. It exceeds the target by NZ$8.93. The loose lever sensor still needs a source. No physical prototype has confirmed the measurements in the [acceptance record](TEST.md).

[Verification results](checks.json) · [Top-side orientation](orientation.csv) · [Loose parts](sourcing.csv) · [Order quantities](orders.csv) · [Cost model](cost-check.json) · [Quote form](quote.csv)

| Matched set | Files | Assembly notes |
| --- | --- | --- |
| C17 audio insert | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [134 parts](audio/bom.csv) | Use the C17 layout and parts together. U34 changed pinout. D24 stripe goes to A24. |
| C14 power | [PCB](../c14/power/power.kicad_pcb) · [BOM](../c14/power/bom.csv) | R6 is 8.2 Ω and R7 is 6.8 Ω. Keep the specified pulse ratings. R10 is 75 kΩ. Qualify C11. |
| C12 controller and enclosure | [Panel](../c12/controller/panel.kicad_pcb) · [Assembly](../c12/ASSEMBLY.md) · [Harness](../c12/harness.csv) | Retain spring lever and four lid plugs. Fit U16 by hand only on owner-162 panels. |
| Seed3 65 MB | [C15 timing](../c15/firmware/Timing.h) · [Build check](../c15/firmware/build-check.json) | Check target bootloader compatibility before flashing. Allow 12.5 s cold and at least 550 ms to rearm. |

## What changed

When the reference moves, the output coupling capacitors pass some of that movement to the mixer. A relay takes milliseconds to disconnect. C17 detects movement early and slows its arrival at the amplifier.

1. U34 is a [TPS3700DDCR](https://www.ti.com/lit/ds/symlink/tps3700.pdf), marked PXVQ with pin 1 at lower right. R65/R66 watch the unfiltered reference for a high fault. R71 and R53 sample opposite sides of R52 into R63. Either source dropping to ground brings the low input below threshold even with the other source fully charged. This avoids waiting for the reservoir to empty. Both open drains inhibit U33 through MID_OK.
2. R51 and R72 share feed current. Both must be 8.45 kΩ, 0.1%, 100 mW. At 24.96 V with the reference grounded each dissipates at most 73.88 mW before thermal derating. Use the [TL431BIDBZR](https://www.ti.com/lit/ds/symlink/tl431.pdf) DBZ pinout at U36, cathode on pin 1 at upper left. TL432 reverses the first two pins.
3. R68/C59 and R69/C60 filter VMID before R70 feeds both U29 inputs. Use 100 nF 1206 C0G parts and clean the board carefully. At 10 nA per node the estimated DC error reaches 20.04 mV. R70 limits current from the capacitors. The 8.65 mA calculation assumes an ideal clamp at ground and 12.943 V initial bias. Validate the actual input currents during collapse and restart.
4. R67/C57/C58 maintain TIMER_VDD long enough for U37 to request a reset as +3V3 collapses. Fit [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) G33 at U25/U27/U37 and G18 at U26/U32/U33. Leave U37 CT open. Fit 1.5 µF at U33 CT. A missed permission can keep the device in bypass until cold restart.

## Electrical limits

With both low-sense sources swept together the calculated bounds are 10.004 V falling minimum and 10.532 V rising maximum. With different voltages use the weighted sum at MID_SENSE. The minimum healthy value is 425.2 mV against a 404 mV rising limit. A single hard low gives at most 234.5 mV. A partial fault can be masked by the other source. The high trip is 12.579–12.942 V with 177 mV minimum release margin. The reference budget leaves 1.078 mA minimum cathode current through a 5 ms transfer at 26 mA and 80 µF. Check the small margin over 1 mA on real parts.

The codec, audio gains, 48 kHz processing and effects are unchanged. The filter's calculated resistor noise contribution at MAIN is about **6.02 µV RMS** from 20 Hz to 20 kHz at 50 °C. Its calculated attenuation of VMID disturbance at 20 Hz is 36.5 dB. At the 22.10 V rail minimum the estimated remaining peak margin for 6.6085 V RMS MAIN is **0.254 V** after leakage, 2% output loss and 0.30 V amplifier reserve. Full-level audio can clip during a supply failure. Measure noise, distortion, response, switching and clipping on both channels before claiming equivalent performance.

## Simulations

| Scenario | Cases | Largest zero-input excursion or limiting result |
| --- | ---: | --- |
| [Active supply loss](loss.csv) | 96 nominal and 48 late trips | 2.50 mV, versus 4.64 V for the old divider comparison |
| [U36 cathode open](fault.csv) | 32 per circuit | 732 mV with the filter removed, 2.22 mV with C17 |
| [U36 reference short](fault.csv) | 32 per circuit | 804 mV sensing only VMID, 1.69 mV with C17 |
| [Cold startup](startup.csv) | 192 | 2.97 mV at connection. 664 ms minimum timing slack including a 200 ms logic allowance |
| [Recovery](recovery.csv) | 96 per leakage value | 2.97 mV with up to 0.30 µA leakage. All 96 cases exceeded 5 mV at 1 µA |
| [Logic supply loss](logic.csv) | 24 | 4.06 ms minimum to 1.8 V. Require measured assertion and CT discharge within 2 ms |

The reference fault comparisons change one circuit feature at a time. The simulations cover one muted channel into 10 kΩ, MAIN and SEND, 22.1 and 24.96 V fixed rails, 80 and 120 µF reservoir cases, 90 nF filter capacitors and idealised 3 or 5 ms transfer after crossing. The reference opens over 10 µs or a switch connects a 0.1 Ω fault. The reported trip time is the modelled crossing, excluding real comparator delay. The 5 ms budget includes detection, logic and contact settling. The tests omit relay bounce, real IC overload behaviour, backfeed and coincident faults. They cannot qualify downstream bias faults or the audio output under signal.

Screen C414 and C434 individually at working bias and temperature. The 0.30 µA requirement is a selection criterion. The supplier listing does not guarantee the yield from five parts. Measure startup, recovery, loss and bypass with both physical outputs monitored continuously.

## Cost of one complete DIY unit

The [51 loose-part lots](sourcing.csv) record LCSC listing snapshots, including stock, minimums and the price tier used. The order table links to the listings. The 57 insert resistors cost NZ$20.88 across 20 purchased values. Confirm 0.1% parts at ≤25 ppm/°C and verify total error within ±0.2% in service. The [36.5 kΩ listing](https://www.lcsc.com/product-detail/C861352.html) showed only one 20-piece lot. The [loose AS5600-ASOT](https://www.lcsc.com/product-detail/C499458.html) showed zero stock. The assumed NZ$3.20 for U16 needs a different source. The alternative with all 163 panel placements at the factory is estimated at NZ$667.59 subject to factory stock.

The NZ$658.93 estimate charges full board lots, two assembled panels, 15% GST on USD items including freight at NZ$1.856944 per USD, GST-inclusive NZD purchases and a full spool. It assumes free printer access, owner labour and existing reflow and test equipment. It excludes extra prototype spins and replacement lots for failed screening. NZ$328.74 remains allowances, including NZ$117.45 freight. A 10% rise in allowances gives NZ$691.80. At unchanged parts prices combined delivery and fees must be **below NZ$108.52**. Complete a copy of the quote form with supplier records, then run `python3 c17/quote.py path/to/copy.csv` from the model directory. It rejects incomplete evidence and totals at or above NZ$650.

## Reproduce

Use KiCad 9.0.2 with its Python bindings and footprint libraries, Python 3.12, C++20 and ngspice 44.2. Run from the repository root. Regeneration replaces derived insert files. Use a fresh review directory.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c17_design.py
python3 verify_c17.py --review /tmp/c17-review --spice
cmp c17/checks.json /tmp/c17-review/checks.json
cmp c17/orientation.csv /tmp/c17-review/insert-orientation.csv
```

Omitting `--spice` checks the stored tables without rerunning ngspice. The exported files are for engineering review. Keep owner-162 and factory-163 stencils and placement files together with their respective BOMs.
