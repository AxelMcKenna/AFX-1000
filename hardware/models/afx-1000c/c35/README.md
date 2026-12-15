# AFX-1000C · C35 build guide

**Superseded power board.** The W.R39 land pattern is oversized. Hold the board and stencil. See the [corrected C37C supply with its matched C37 insert](../c37/README.md). Keep the earlier assembly files separate.

**Hold fabrication and powered use.** C35 measures the current going to the stereo insert and can shut down a sustained overload independently of firmware. The [C34 stereo board](../c34/README.md#relay-feedback), C21 controller, four lid plugs, C20 tray and C33 firmware are unchanged. The new circuit passed the 15 Ω simulation. Higher resistance faults can still heat small areas. See the [release checklist](TEST.md) before considering any hardware.

[Release checklist](TEST.md) · [Offline locator](assembly.html) · [21-wire checklist](wiring.html) · [Harness test](harness.html) · [All references](manifest.csv) · [Order lots](orders.csv) · [Quote request](service.md)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C34 stereo | [PCB](../c34/audio/insert.kicad_pcb) · [Schematic](../c34/audio/insert.kicad_sch) · [BOM](../c34/audio/bom.csv) | 100 × 100 mm. Fit **TI SN74LVC1G17DBVR** at A.U35 and **SN74AUP1G17DBVR** at A.U38. Verify the DBV reel. Pin 1 is isolated, upper left at X 66.8625, Y 63.050 mm for U35 and X 70.1625, Y 67.150 mm for U38 from the top left. |
| W · C35 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [BOM](power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 100 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](../c33/wires.csv), four removable lid plugs, Seed3 65 MB and the [C15 cold hold](../c15/firmware/Timing.h). Select **PROFILE=c33** for the controller. Verify the [application checksum](../c33/firmware/build-check.json) and inspect both relay channels independently.

### Assembly and sourcing

1. Open the locator locally, select the board and search by reference. The [manifest](manifest.csv) joins all 440 board references to the [order](orders.csv). A, W and P distinguish repeated names. The eight P electrodes are copper. Count shared A/W lots once and keep the two-panel factory buy separate.
2. Have the shop review [100 front placements](service.csv), USB shell tabs and hidden-joint inspection on W. Obtain a second price for the skilled insert work. Leave W.A1, C7, C8, J3, J4, J24 and SW1 for final assembly. Use direct 22 AWG tails at W.J4 despite the connector footprint. Verify the nine A tail interfaces against the wiring and jack drawings. C2337 covers five 40-position strips including stock for the Seed and tails.
3. Check [loose harnesses](TEST.md#loose-harness-acceptance) against the [wiring table](../c33/wires.csv) before soldering. Check orientation from the specified side. The [supply](probes.svg), [protection](protection.svg), [relay](../c34/relay.svg), [gate](../c34/gates.svg), [current monitor](monitor.svg) and [feedback](../c34/feedback.svg) maps identify measurement points. **SW1 leaves parts of W live. Unplug W.J1 to isolate.**
4. The [distributor snapshot](sourcing.csv) covers 106 loose lots and 249 references. Checks match all 163 factory references to the panel assembly BOM and compare 177 resistor and capacitor placements with package or radial dimensions, values and specified electrical requirements. Confirm component drawings and biased capacitance independently. A.C22–27 require 0603 X7R. A.C502 is a Panasonic KS candidate subject to leakage testing. Order estimates include ten 47 µF parts for selection. Two must meet the 0.30 µA output limit. Yield remains unknown.

## One DIY unit delivered to New Zealand

**NZ$820.00** includes 15% GST, minimum buys, five of each PCB, two factory-populated panels, filament and NZ$149.48 delivery allowances. Printing access is free. The NZ$650 target is flexible. The [calculation](cost-check.json) uses NZ$1.856944 per US dollar. NZ$335.11 is provisional, including freight. A 10% rise in allowances gives NZ$853.51. Owner tools and labour are assumed. Paid W and A assembly and X-ray are extra. If service includes the W stencil, start at NZ$813.59 plus service and any additional delivery.

C35 adds NZ$14.14 over C34. The TI listings for [U16](https://www.ti.com/product/INA190/part-details/INA190A4IDCKR) and [U17](https://www.ti.com/product/TLV9021/part-details/TLV9021DCKR) contribute NZ$3.46 combined. The NZ$10.68 allowance for ten shunts assumes the shop can bundle them. Verify order code, minimums and screening yield. The other six additions share existing lots. Include any extra freight and shop testing in the quote.

W.U5 alone costs NZ$66.27 in the model. Seek a traceable quote for the same [ADI rising-edge timer](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf). The listing showed eight pieces, W.R7 six pieces and the 36.5 kΩ lot exactly one minimum buy. No stock is reserved. Confirm A.D24 STPS2L40AF, W.R6 CRCW25128R20FKEGHP, W.R14 93.1 kΩ precision, the remaining reservoir capacitors, leads, factory stock and all freight before relying on the figure. Complete a copy of the [quote sheet](quote.csv) with evidence. Keep W.U15 TPS2553DBVR-1 separate from W.U2 TPS2553DBVR.

## Sustained overload protection

The fast U15 switch has to pass charging current. Its guaranteed limit cannot distinguish every running fault from startup. The [previous calculation](../c33/branch.json) puts the required charging current at 340.45 mA and the low-line 15 Ω fault near 328.50 mA even before cable loss. C35 keeps the switch and adds a separate time-dependent decision.

| Path | Function |
| --- | --- |
| U15.6 → LIMITED5 → R39 → INSERT5 → J3.1 | A 39 mΩ shunt feeds the same connector. C35 bypasses U15 before R39. R24 senses the delivered side. U15 and U2 have different suffixes. |
| U16.4 and .5 → U16.6 | [INA190A4IDCKR](https://www.ti.com/lit/ds/symlink/ina190.pdf) senses across R39 at gain 200. Pins 1 and 2 are grounded. Check the 1DS marking. |
| R40 → C38 → U17.4 | 100 kΩ and 100 nF average the measured current. Require effective 80–120 nF and total resistance error ≤1.5%. |
| REF25 → R41 and R42 → U17.3 | 2.43 kΩ above 100 kΩ gives about 2.441 V nominal. Keep R41 within 0.2% and R42 within 1.5% including drift. |
| U17.1 → BAD_N → U8.4 | [TLV9021DCKR](https://www.ti.com/lit/ds/symlink/tlv9021.pdf) pulls the shared preset low on overload. Use the open-drain 1OT part. Verify CUT, both shutdown paths and actual current decay. **U16 and U17 remain live when SW1 is off.** |

### What the numbers mean

The [copper extraction](copper.json) uses the actual two-layer layout. The WSL0805 footprint differs from [Vishay 30100](https://www.vishay.com/docs/30100/wsl.pdf), page 2. Each land is 1.27 × 1.93 mm with a 0.76 mm gap. Separate sense tracks approach the inner edges. This is a two-terminal resistor. Current spreading, solder and temperature affect the measurement. At 50 °C the two grid resolutions estimate an extra 0.667–0.689 mΩ using point terminals at the pad centres. The model does not resolve the solder fillets or resistor ends.

**Require 39.65 mΩ ±0.5% measured across the installed sense points**, including operating temperature, ageing and error. A nominal 39 mΩ part alone cannot establish that. Reject a board that falls outside the range. The [bench screen](screen.csv) and [procedure](TEST.md#current-monitor-qualification) also require the complete trip measurement. Confirm yield before ordering any quantity.

The [calculation](checks.json) uses ±0.25% reference error, ±0.35% amplifier gain, ±50 µV input-referred error and ±11 mV at the comparator including leakage, offsets, noise and return shifts. TI SBOS863D gives ±15 µV at 1.8 V, up to 5 µV/V supply sensitivity, 80 nV/°C drift and 0.3% gain error with 7 ppm/°C drift. These allocations require verification under the actual common mode, reference connection and loading. A 10 nA leakage at the filter contributes about 1 mV. Compare local grounds, especially during switching. Validate U10 stability with the additional divider and routing.

| Conditional limit | Calculation |
| --- | ---: |
| Static trip range | 301.66–313.98 mA |
| Lower margin at 300 mA plus 30 µA sensing | 1.63 mA |
| Filter time constant | 7.88–12.18 ms |
| 456 mA for 3 ms after a 125 mA load | 229.8 mA filtered peak |
| Same pulse after 300 mA | 349.4 mA filtered peak, possible nuisance trip |
| 15 Ω at 4.75 V, initially discharged filter | Up to 58.09 ms to threshold, plus device and shutdown delays |

## Simulations and limitations

[320 ngspice cases](transient.csv) exercise the existing behavioural converter, two switch limits, a 55 mΩ allowance for the new path including copper, a 50 µs amplifier lag, two filter corners and a shared 60 pF BAD_N node. The code pairs early and late corners. It does not cover every independent combination. The 64 normal cases stayed on or restarted as required. All 208 intended shutdowns latched. The remaining 48 are stress tests and negative controls.

| Test | Observed latch response |
| --- | --- |
| Running 15 Ω, 40 ms application at J3 | 8/8 in 15.94–30.85 ms |
| Same test with monitor decision disabled | 0/8 |
| Cold 15 Ω | 8/8 at 50.42–167.96 ms from simulation start. Reset can defer or interrupt latching. |
| Remote 15 Ω with 320 mΩ additional loop | 8/8 in 21.00–52.23 ms. The 5.026 V source behind 333 mΩ gives about 4.92 V at REG5 under fault. |
| 40 ms at 16 Ω and 18 Ω | 4/8 and 0/8 respectively |
| 2 ms at 15 Ω | 0/8. Check repetitive pulses separately. |
| 220 µF or 158 mA during initial charge | 4/8 nuisance trips for each condition |

The times refer to the modelled KILL signal. Current can continue after that edge. At the high threshold a shunt downstream of R39 can still dissipate roughly **1.62 W continuously** at 5.17 V. A fault ahead of R39 or failure of the new monitor still needs the [earlier 2.358 W assessment](../c33/protection.md#where-heat-can-appear). A series fault may draw less current. No sign-off follows from these simulations. Sweep initial capacitor charge, independent corners, RESET_N overlap, comparator chatter, common-mode steps, warm starts, reverse feed, series faults and repeated short pulses on an independently reviewed fixture. Use measured temperatures and insulation ratings to decide whether further protection is needed.

## Protection window

W.R22 is 12.6 kΩ and W.R23 is 11.3 kΩ, both 0.1% initial and 0.2% total. The predicted trip range is 5.247–5.329 V against 5.170 V maximum steady regulation. At 12 pF the nominal sense time constant rises from 56.7 to 71.5 ns. Include that delay in the 1 µs limit. The independent energy estimate reaches **5.466 V**, only 34 mV below 5.50 V. It fails at 2 µs or with only 30 µF effective. Confirm actual switch cessation, temperature and local capacitance on a separately protected fixture.

Retain the C33 supply sequence and U15 qualifications. Hold charging load to 125 mA and downstream capacitance to 125 µF. Confirm startup with the real ramp. The [C35 analysis](checks.json) uses a 40.2 mΩ upper allowance for the resistor itself in the delivery calculation, separately from the sense transfer. At 300 mA the switch output to J3 costs up to 16.41 mV including board tracks. Keep **A.F1 ≤150 mΩ hot** for 21.56 mV calculated headroom above the 4.77 V screen. At 200 mΩ only 6.56 mV remains and 290 mΩ fails by 20.44 mV. The former 200 mΩ acceptance limit is superseded. Recheck the 1 µs shutdown budget with BAD_N now 92.45 mm, REF25 now 31.84 mm and the extra open drain connected.

## Audio, relay and controller

The [C34 relay design](../c34/README.md#relay-feedback), [gate timing](../c34/README.md#power-loss-and-restart), [3.3 V distribution](../c34/README.md#logic-supply-distribution) and [C33 firmware](../c33/firmware/README.md) still apply. Use C35 for all power, assembly and price decisions. Verify audio noise, switching transients, dropout, headroom, latency and both relay channels with the final power board.

## Reproduce the review

Run from the model directory with the repository on PYTHONPATH, KiCad 9 and system Python bindings. Keep assertions enabled. Add `--mesh` and `--spice` to regenerate the numerical studies with the required libraries. The complete chain checks the retained boards and the C33 guard. Verify the [ARM image](../c33/firmware/README.md#reproduction) separately.

```sh
python3 c35/screen.py --test
python3 verify_c35.py --review /tmp/c35-review
cmp c35/checks.json /tmp/c35-review/checks.json
python3 c35/quote.py /path/to/completed-quote.csv
```

The output is for review and quotes only. See the [release record](TEST.md).
