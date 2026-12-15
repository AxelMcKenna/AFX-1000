# AFX-1000C · C36 build guide

**Superseded power board.** The W.R39 land pattern is oversized. Hold the board and stencil. See the [corrected C37C supply with its matched C37 insert](../c37/README.md). Keep the earlier assembly files separate.

**Hold fabrication and powered use.** C36 changes four resistor specifications on W. It keeps the C34 stereo board, all three relays, controller, 21 wires and C33 firmware. The new limit is **210 mA sustained at the insert**. Prove it with both channels active before accepting the design. The model trips at the former 300 mA load. Do not mix power board revisions or use a C35 placement list.

[Release checklist](TEST.md) · [Offline locator](assembly.html) · [21-wire checklist](wiring.html) · [Harness test](harness.html) · [All references](manifest.csv) · [Order lots](orders.csv) · [Quote request](service.md)

## Try the rear switch before ordering boards

The [five-piece fit trial](mechanical/README.md) uses one loose switch and about 8.4 g of plastic. The slider is removable from outside. Fit W with the slider out, slide the board rearward to engage the switch fin, then install the slider. Remove it before lifting W. Follow the [capacitor fit card](reservoirs.md) and check for at least 0.75 mm from C8 to the mated J24 and wires.

![Rear RUN slider and unpowered test fixture](mechanical/guide.svg)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C34 stereo | [PCB](../c34/audio/insert.kicad_pcb) · [Schematic](../c34/audio/insert.kicad_sch) · [BOM](../c34/audio/bom.csv) | 100 × 100 mm. Fit **TI SN74LVC1G17DBVR** at A.U35 and **SN74AUP1G17DBVR** at A.U38. Verify the DBV reel. Pin 1 is isolated, upper left at X 66.8625, Y 63.050 mm for U35 and X 70.1625, Y 67.150 mm for U38 from the top left. |
| W · C36 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [BOM](power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 100 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](../c33/wires.csv), four removable lid plugs, Seed3 65 MB and the [C15 cold hold](../c15/firmware/Timing.h). Select **PROFILE=c33** for the controller. Verify the [application checksum](../c33/firmware/build-check.json) and inspect both relay channels independently.

### Assembly and sourcing

1. Open the locator locally, select the board and search by reference. The [manifest](manifest.csv) joins all 440 board references to the [order](orders.csv). A, W and P distinguish repeated names. The eight P electrodes are copper. Count shared A/W lots once and keep the two-panel factory buy separate.
2. Have the shop review [100 front placements](service.csv), USB shell tabs and hidden-joint inspection on W. Obtain a second price for the skilled insert work. Leave W.A1, C7, C8, J3, J4, J24 and SW1 for final assembly. Use direct 22 AWG tails at W.J4 despite the connector footprint. Verify the nine A tail interfaces against the wiring and jack drawings. C2337 covers five 40-position strips including stock for the Seed and tails.
3. Check [loose harnesses](TEST.md#loose-harness-acceptance) against the [wiring table](../c33/wires.csv) before fitting the cable capacitor or soldering to a board. Check orientation from the specified side. The [supply](probes.svg), [protection](protection.svg), [relay](../c34/relay.svg), [gate](../c34/gates.svg), [current monitor](monitor.svg) and [feedback](../c34/feedback.svg) maps identify measurement points. **SW1 leaves parts of W live. Unplug W.J1 to isolate.**
4. The [distributor snapshot](sourcing.csv) covers 109 loose lots and 251 references. Checks match all 163 factory references to the panel assembly BOM and compare 179 resistor and capacitor placements with package or radial dimensions, values and specified electrical requirements. Confirm component drawings and biased capacitance independently. A.C22–27 require 0603 X7R. A.C502 is a Panasonic KS candidate subject to leakage testing. Order estimates include ten 47 µF parts for selection. Two must meet the 0.30 µA output limit. Yield remains unknown.

## One DIY unit delivered to New Zealand

**NZ$820.35** includes 15% GST, minimum buys, five of each PCB, two factory-populated panels, filament and NZ$149.48 delivery allowances. Printing access is free. The NZ$650 target is flexible. The [calculation](cost-check.json) uses NZ$1.856944 per US dollar. NZ$331.27 is provisional, including freight. A 10% rise in allowances gives NZ$853.48. Owner tools and labour are assumed. Paid W and A assembly and X-ray are extra. If service includes the W stencil, start at NZ$813.94 plus service and any additional delivery.

The three [reservoir capacitor lots](reservoirs.md) cost NZ$4.19, increasing the C35 estimate by NZ$0.35. The TI listings for [U16](https://www.ti.com/product/INA190/part-details/INA190A4IDCKR) and [U17](https://www.ti.com/product/TLV9021/part-details/TLV9021DCKR) contribute NZ$3.46 combined. The NZ$10.68 allowance for ten shunts assumes the shop can bundle them. Verify order code, minimums and screening yield. The other six monitor parts share existing lots. Include any extra freight and shop testing in the quote.

W.U5 alone costs NZ$66.27 in the model. Seek a traceable quote for the same [ADI rising-edge timer](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf). The listing showed eight pieces, W.R7 six pieces and the 36.5 kΩ lot exactly one minimum buy. No stock is reserved. Confirm A.D24 STPS2L40AF, W.R6 CRCW25128R20FKEGHP, W.R14 93.1 kΩ precision, the capacitor selections, leads, factory stock and all freight before relying on the figure. Complete a copy of the [quote sheet](quote.csv) with evidence. Keep W.U15 TPS2553DBVR-1 separate from W.U2 TPS2553DBVR.

## Running current

The previous 300 mA envelope assigned 158 mA to electronics after the nominal relay loads. The [new calculation](checks.json) checks the actual +5V connections on A and keeps the standard G5V-2 DC5 bypass relay. The processor, display and 24 V output stage have separate feeds.

| Sustained allocation at 5.25 V | mA |
| --- | ---: |
| K1, winding at 0 °C and −10% initial resistance | 128.26 |
| K2 and K3 together, same assumptions | 54.12 |
| All other insert loads | 25.00 |
| Total | 207.38 |

The 25 mA allocation covers 1.64 mA for bias and sensing, 3.40 mA for four feedback resistors, 0.16 mA for two feedback capacitors at 20 kHz, 3 mA quiescent for U28, 11 mA total driving the two Seed inputs, 1.5 mA for U27 and the gate clamp and 2 mA for leakage. These are design allowances. Verify actual Seed input impedance and current including coupling capacitors and bleed resistors. Check clamp injection in both directions. Measure startup, clipping, hot plugging and relay transitions separately. Verify the coldest winding temperature, since colder copper draws more current.

If the assembled unit exceeds either allowance, revisit the hardware before use. Do not reduce audio level, disable gain ranges or count firmware intervention as protection.

## Sustained overload protection

The fast U15 switch has to pass charging current. Its guaranteed limit cannot distinguish every running fault from startup. The [previous calculation](../c33/branch.json) puts the required charging current at 340.45 mA and the low-line 15 Ω fault near 328.50 mA even before cable loss. C36 retains the filtered monitor introduced in C35.

| Path | Function |
| --- | --- |
| U15.6 → LIMITED5 → R39 → INSERT5 → J3.1 | A 39 mΩ shunt feeds the same connector. W.C35 decouples U15 before R39. R24 senses the delivered side. U15 and U2 have different suffixes. |
| U16.4 and .5 → U16.6 | [INA190A4IDCKR](https://www.ti.com/lit/ds/symlink/ina190.pdf) senses across R39 at gain 200. Pins 1 and 2 are grounded. Check the 1DS marking. |
| R40 → C38 → U17.4 | 124 kΩ and 100 nF average the measured current. Require effective 80–120 nF and total resistance error ≤1.5%. |
| REF25 → R41 and R42 → U17.3 | 3.01 kΩ above 10 kΩ gives 1.922 V nominal. Keep both within 0.2% including drift. Check U10 with the divider drawing 192 µA nominally. |
| U17.1 → BAD_N → U8.4 | [TLV9021DCKR](https://www.ti.com/lit/ds/symlink/tlv9021.pdf) pulls the shared preset low on overload. Use the open-drain 1OT part. Verify CUT, both shutdown paths and actual current decay. **U16 and U17 remain live when SW1 is off.** |

### What the numbers mean

The [C35 copper extraction](../c35/copper.json) uses the actual two-layer layout. The WSL0805 footprint differs from [Vishay 30100](https://www.vishay.com/docs/30100/wsl.pdf), page 2. Each land is 1.27 × 1.93 mm with a 0.76 mm gap. Separate sense tracks approach the inner edges. This is a two-terminal resistor. Current spreading, solder and temperature affect the measurement. At 50 °C the two grid resolutions estimate an extra 0.667–0.689 mΩ using point terminals at the pad centres. The model does not resolve the solder fillets or resistor ends.

**Require 38–41.5 mΩ measured across the installed sense points**, including operating temperature, ageing and error. The candidate WSL0805R0390FEA has 1% initial tolerance. Using a conservative ±110 ppm/°C assumption over 25 °C either side of room temperature, initial tolerance and temperature alone give roughly 38.50–39.50 mΩ before pickup and ageing. Verify the exact lot, body temperature and solder process. Reject a board that falls outside the range. The [bench screen](screen.csv) and [procedure](TEST.md#current-monitor-qualification) also require the complete trip measurement. Confirm yield before ordering any quantity.

The [calculation](checks.json) uses ±0.25% reference error, ±0.35% amplifier gain, ±50 µV input-referred error and ±11 mV at the comparator including leakage, offsets, noise and return shifts. TI SBOS863D gives ±15 µV at 1.8 V, up to 5 µV/V supply sensitivity, 80 nV/°C drift and 0.3% gain error with 7 ppm/°C drift. These allocations require verification under the actual common mode, reference connection and loading. A 10 nA leakage at the filter contributes about 1.24 mV. Compare local grounds, especially during switching. Validate U10 stability with the additional divider and routing.

| Conditional limit | Calculation |
| --- | ---: |
| Static trip range | 227.395–257.368 mA |
| Lower margin at 210 mA plus 30 µA sensing | 17.365 mA |
| Filter time constant | 9.771–15.104 ms |
| 456 mA for 3 ms after a 125 mA load | 212.53 mA filtered peak |
| Same pulse after 210 mA | 275.06 mA filtered peak, possible nuisance trip |
| 18 Ω at 4.75 V, initially discharged filter | Up to 55.89 ms to threshold, plus device and shutdown delays |

## Simulations and limitations

[368 ngspice cases](transient.csv) use the behavioural converter, two switch limits, a 55 mΩ allowance for the added path, 50 µs amplifier lag and 60 pF on BAD_N. The 80 normal cases stayed on or restarted. All 240 intended shutdowns latched. The other 48 cases test the limits. The crossed cases swap monitor threshold and filter extremes relative to the switch and timer pair. Other combinations still need checking.

| Stimulus | Modelled KILL response |
| --- | --- |
| Running 15 Ω for 40 ms at J3 | 8/8 in 7.78–17.09 ms. Disabling the monitor gave 0/8. |
| Cold 15 Ω | 8/8 at 37.78–167.96 ms from simulation start. Check reset overlap. |
| Running 16 Ω and 18 Ω for 40 ms | 8/8 each in 8.96–20.43 and 12.18–32.05 ms respectively |
| Remote 15 Ω for 150 ms | 8/8 in 8.82–19.79 ms |
| Remote 18 Ω for 150 ms | 16/16 including crossed cases in 14.33–44.05 ms |
| Remote 20 Ω for 150 ms | 4/8. Assume sustained heating is possible. |
| 2 ms at 15 Ω | 0/8. Check repetitive pulses separately. |
| 220 µF or 158 mA during initial charge | 4/8 nuisance trips for each condition |
| Former 300 mA running allowance | 8/8 tripped |

Remote cases add a 320 mΩ loop and use a 5.026 V source behind 333 mΩ. The times refer to the modelled KILL signal. Current can continue after that edge. At the high threshold a shunt downstream of R39 can still dissipate up to **1.331 W continuously** at 5.17 V. A fault ahead of R39 or failure of the new monitor still needs the [earlier 2.358 W assessment](../c33/protection.md#where-heat-can-appear). A series fault may draw less current. No sign-off follows from these simulations. Sweep initial capacitor charge, independent corners, RESET_N overlap, comparator chatter, common-mode steps, warm starts, reverse feed, series faults and repeated short pulses on an independently reviewed fixture. Use measured temperatures and insulation ratings to decide whether further protection is needed.

## Protection window

W.R22 is 12.6 kΩ and W.R23 is 11.3 kΩ, both 0.1% initial and 0.2% total. The predicted trip range is 5.247–5.329 V against 5.170 V maximum steady regulation. At 12 pF the nominal sense time constant rises from 56.7 to 71.5 ns. Include that delay in the 1 µs limit. The independent energy estimate reaches **5.466 V**, only 34 mV below 5.50 V. It fails at 2 µs or with only 30 µF effective. Confirm actual switch cessation, temperature and local capacitance on a separately protected fixture.

Retain the C33 supply sequence and U15 qualifications. Hold charging load to 125 mA and downstream capacitance to 125 µF. Confirm startup with the real ramp. In [1,296 DC cases](checks.json), W.U15 output to J3 costs up to 11.76 mV including tracks and a 41.5 mΩ resistor allowance. The 4.77 V insert screen retains 48.775 mV at 200 mΩ hot A.F1 and 29.875 mV at the new 290 mΩ maximum. Modelled peak input demand during recovery is 2.056 A, 196.5 mA below the assumed breaker floor. The estimated ground shift at the comparator divider relative to U16 reaches 0.584 mV. Recheck the 1 µs shutdown budget with the shared BAD_N line and added U10 load.

## Audio, relay and controller

[Match MAIN and SEND levels](audio/README.md) with the intended mixer and load. The host engine reproduced neutral stereo exactly after 32 samples, excluding hardware delay. Depending on the codec scale, the analogue model predicts a 0.10 or 2.20 dB drop at 1 kHz for a 100 Ω source and 10 kΩ load. Use real measurements before changing any gain. The shared image remains at unity.

The [C34 relay design](../c34/README.md#relay-feedback), [gate timing](../c34/README.md#power-loss-and-restart), [3.3 V distribution](../c34/README.md#logic-supply-distribution) and [C33 firmware](../c33/firmware/README.md) still apply. Use C36 for all power, assembly and price decisions. Verify audio noise, switching transients, dropout, headroom, latency and both relay channels with the final power board.

## Reproduce the review

Run from the model directory with the repository on PYTHONPATH, KiCad 9 and system Python bindings. Keep assertions enabled. Add `--mesh` and `--spice` to regenerate the numerical studies with the required libraries. The complete chain checks the retained boards and the C33 guard. Verify the [ARM image](../c33/firmware/README.md#reproduction) separately.

```sh
python3 c36/screen.py --test
python3 verify_c36.py --review /tmp/c36-review
cmp c36/checks.json /tmp/c36-review/checks.json
python3 c36/quote.py /path/to/completed-quote.csv
```

For the separate mechanical audit install OpenSCAD, trimesh, manifold3d and NumPy. Run `python3 c36_switch.py` to re-export the prints into a temporary directory, compare volumes and repeat the insertion checks. Run `python3 c36_switch_guide.py` to regenerate the guide.

The output is for review and quotes only. See the [release record](TEST.md).
