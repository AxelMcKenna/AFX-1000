# AFX-1000C · C37 insert and C37C S2 power board

**Hold fabrication and powered use.** Use the C37 stereo and C37C S2 power boards together. The new Omron H1 bypass relay cuts coil dissipation from 500 mW to 150 mW nominal. Three resistor changes lower the sustained overload threshold without adding wiring, placements or firmware. The revised limit is **125 mA at the insert**. Require the [C37C trip screen](#c37c-trip-screen) for each assembly. Prove normal operation with the actual mixer and all relays engaged.

[Release checklist](TEST.md) · [Offline locator](assembly.html) · [21-wire checklist](wiring.html) · [Harness test](harness.html) · [All references](manifest.csv) · [Order lots](orders.csv) · [Quote request](service.md)

## Six changes to check before assembly

| Location | Required part | Identification |
| --- | --- | --- |
| A.K1 | [Omron G5V-2-H1 DC5](https://www.lcsc.com/product-detail/C28066.html) | Check the **H1** marking and 166.7 Ω winding before soldering. The old relay also fits. Use the [inspection card](relay-check.html). |
| W.J1 | GCT USB4125-GF-A-0190 | 1.90 mm stakes. Reflow the six contacts and solder four grounded tabs separately. Use the [S2 process](service.md#usb-c-inspection). |
| W.R39 | [Vishay WSL0805R0400FEA](https://www.lcsc.com/product-detail/C4203251.html) | 40 mΩ, 1%. Match **C37C POWER S2** and its stencil using the [inspection card](shunt-check.html). |
| W.R40 | 180 kΩ, 1% | Same C22827 lot as W.R27. Keep R28 at 124 kΩ. |
| W.R41 | 3.30 kΩ, 0.1% | Same C309653 lot as A.R52. |
| W.R42 | 6.19 kΩ, 0.1% | Same C861530 lot as A.R63. |

**Discard earlier W fabrication files from this build.** C35 through the first C37 power board used oversized shunt lands. C37C keeps the corrected C37B pads and routing. The divider and legend have changed. Reject the old 4.99 kΩ and 10 kΩ combination. The [board checks](checks.json) compare all 140 insert and 107 power placements, track the six substitutions above and check the corrected pin 1 coordinate for R39. The C34 insert copper, paste, masks, outline and drills carry over. Compared with C36, W keeps its back layers, outline and drills. The front copper, mask, paste and legend change. No wire, firmware or audio path changes are needed for C37C.

### Assembly data

Use the [shop brief](service.md) with the [power BOM](shop/power-bom.csv), [power positions](shop/power-positions.csv), [insert BOM](shop/insert-bom.csv), [insert positions](shop/insert-positions.csv), [non-SMT operations](shop/non-smt.csv) and [ten shared purchases](shop/shared-lots.csv). The positions are KiCad origins with a marked pad for orientation review. A uses the upper left and negative Y coordinates. W uses the lower left and positive Y coordinates. The panel is a separate factory job. The verifier compares all 440 markers to copper and checks 1,202 stencil flashes. Supplier pick centres, rotation conventions and stencil process still need approval.

The [S2 USB footprint](power/RMX_C12.pretty/USB4125_GF_A_0190_HandShell.kicad_mod) adapts the KiCad 9 library USB_C_Receptacle_GCT_USB4125-xx-x-0190_6P_TopMnt_Horizontal by KiCad Libraries contributors. It renames the part, updates its description and removes F.Paste from four S1 tabs. The modified footprint retains [CC BY-SA 4.0 with the KiCad library exception](https://www.kicad.org/libraries/license/).

The [tray check](fit.json) sweeps the S2 board and all 26 underside joints through insertion and seating. At each USB stake, the model has 4.0 mm under the PCB. Limiting the complete joint to 2.5 mm leaves **1.5 mm to the printed floor**. Nominal tab projection is 0.30 mm before solder. Check actual joints, tray flatness, board seating and USB retention on the first build.

## Try the rear switch before ordering boards

The [five-piece fit trial](../c36/mechanical/README.md) uses one loose switch and about 8.4 g of plastic. The slider is removable from outside. Fit W with the slider out, slide the board rearward to engage the switch fin, then install the slider. Remove it before lifting W. Follow the [capacitor fit card](reservoirs.md) and check for at least 0.75 mm from C8 to the mated J24 and wires.

![Rear RUN slider and unpowered test fixture](../c36/mechanical/guide.svg)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C37 stereo | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [BOM](audio/bom.csv) | 100 × 100 mm. Fit **TI SN74LVC1G17DBVR** at A.U35 and **SN74AUP1G17DBVR** at A.U38. Verify the DBV reel. Pin 1 is isolated, upper left at X 66.8625, Y 63.050 mm for U35 and X 70.1625, Y 67.150 mm for U38 from the top left. |
| W · C37C S2 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [BOM](power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 100 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](../c33/wires.csv), four removable lid plugs, Seed3 65 MB and the [C15 cold hold](../c15/firmware/Timing.h). Select **PROFILE=c33** for the controller. Verify the [application checksum](../c33/firmware/build-check.json) and inspect both relay channels independently.

### Assembly and sourcing

1. Open the locator locally, select the board and search by reference. The [manifest](manifest.csv) joins all 440 board references to the [order](orders.csv). A, W and P distinguish repeated names. The eight P electrodes are copper. Count shared A/W lots once and keep the two-panel factory buy separate.
2. Have the shop review [100 front placements](service.csv), USB shell tabs and hidden-joint inspection on W. Obtain a second price for the skilled insert work. Leave W.A1, C7, C8, J3, J4, J24 and SW1 for final assembly. Use direct 22 AWG tails at W.J4 despite the connector footprint. Verify the nine A tail interfaces against the wiring and jack drawings. C2337 covers five 40-position strips including stock for the Seed and tails.
3. Check [loose harnesses](TEST.md#loose-harness-acceptance) against the [wiring table](../c33/wires.csv) before fitting the cable capacitor or soldering to a board. Check orientation from the specified side. The [supply](probes.svg), [protection](protection.svg), [relay](relay.svg), [gate](gates.svg), [current monitor](monitor.svg) and [feedback](feedback.svg) maps identify measurement points. **SW1 leaves parts of W live. Unplug W.J1 to isolate.**
4. The [109 LCSC lots](sourcing.csv) and [three Mouser lots and one element14 lot](distributor.csv) cover 255 references. Checks match all 163 factory references to the panel assembly BOM and compare 182 resistor and capacitor placements with package or radial dimensions, values and specified electrical requirements. Confirm component drawings and biased capacitance independently. A.C22–27 require 0603 X7R. A.C502 is a Panasonic KS candidate subject to leakage testing. Order estimates include ten 47 µF parts for selection. Two must meet the 0.30 µA output limit. Yield remains unknown.

## One DIY unit delivered to New Zealand

**NZ$868.87** includes 15% GST, minimum buys, five of each PCB, two factory-populated panels, filament and NZ$209.38 delivery allowances. Printing access is free. The NZ$650 target is flexible. The [calculation](cost-check.json) uses NZ$1.856944 per US dollar. NZ$363.10 is provisional, including freight. A 10% rise in allowances gives NZ$905.18. Owner tools and labour are assumed. Paid W and A assembly and X-ray are extra. If service includes the W stencil, start at NZ$862.46 plus service and any additional delivery.

The H1 relay adds NZ$0.17 over C36. The distributor listed 3,182 at US$1.6039 each with a one-piece minimum. R40, R41 and R42 use existing purchases. The three [capacitor lots](reservoirs.md) cost NZ$4.19. The TI listings for [U16](https://www.ti.com/product/INA190/part-details/INA190A4IDCKR) and [U17](https://www.ti.com/product/TLV9021/part-details/TLV9021DCKR) contribute NZ$3.46 combined. Ten 40 mΩ shunts for selection cost NZ$12.49. The listing showed 104 available, one minimum at US$0.7332 and ten at US$0.5849 each. Ten instead of three adds NZ$7.79 to the C37B estimate. The previous 39 mΩ variant was unavailable in small quantities at the suppliers checked. Verify order code, minimums and screening yield. The other six monitor parts share existing lots. Include any extra freight and shop testing in the quote.

The [NZ cut tape snapshot](distributor.csv) records one piece each, with supplier prices before GST. The [order](orders.csv) uses GST-inclusive NZD and pre-tax USD. W.R14 uses the [Yageo RT series](https://www.mouser.com/datasheet/3/203/1/PYU_RT_1_TO_0_01_ROHS_L.pdf) B tolerance and D temperature code. Check the reel specification against the full order code. A short listing description conflicts with the 0.1% specification.

| Ref | Manufacturer part | NZD including GST | Incoming check |
| --- | --- | ---: | --- |
| A.D24 | STPS2L40AF | 2.16 | F2L4, SMA Flat, band to A24. Verify leakage and forward drop. |
| W.R6 | CRCW25128R20FKEGHP | 2.55 | 8.2 Ω, pulse-rated HP suffix. The supplier SKU ends in H. Verify the full manufacturer code. |
| W.R14 | RT0805BRD0793K1L | 0.26 | 93.1 kΩ, 0.1%, 25 ppm/°C. Require ≤0.2% total over life. |

The three Mouser parts and W.R39 replace NZ$28.07 of allowances with NZ$17.46 of listed parts. A separate **NZ$30 Mouser delivery allowance** raises the estimate by NZ$19.39 against the original C37 budget. Check actual shipping, taxes and component loss. If another parcel covers all three Mouser parts at these prices with no incremental shipping, the estimate falls to NZ$838.87. Stock and price observations are snapshots, without a checkout or reservation.

For W.J1, [element14 NZ 3777661](https://nz.element14.com/gct-global-connector-technology/usb4125-gf-a-0190/usb-conn-type-c-r-a-rcpt-6pos/dp/3777661) listed the longer connector singly at NZ$1.12 before GST. The model replaces the NZ$2.23 short version with NZ$1.29 and adds [NZ$26 standard freight before GST](https://nz.element14.com/help/delivery-information). The net increase is NZ$28.96. Combining this part with an existing delivery at the same unit price would save NZ$29.90. Check warehouse, freight and tray clearance before committing.

W.U5 alone costs NZ$66.27 in the model. Keep the industrial grade. [element14 NZ 4023698](https://nz.element14.com/analog-devices/ltc6994is6-1-trmpbf/delay-block-1-timer-tsot-23/dp/4023698) showed NZ$12.35 before GST for the industrial non-automotive version but no stock in the search results. LTFCV also appears on commercial parts. Check the reel code and review any substitution. Seek a traceable quote for the same [ADI rising-edge timer](https://www.analog.com/media/en/technical-documentation/data-sheets/699412fb.pdf). The LCSC listings showed eight W.U5 timers, six W.R7 resistors and exactly one minimum buy for the 36.5 kΩ lot. [Mouser also listed W.R7](https://nz.mouser.com/en/ProductDetail/Vishay/CRCW25126R80FKEGHP?qs=h6fGum7Wt975C9uSA%252BSP2g%3D%3D) at NZ$1.47 before GST if the LCSC stock runs out. No stock is reserved. Confirm A.D24 STPS2L40AF, W.R6 CRCW25128R20FKEGHP, W.R14 93.1 kΩ precision, the capacitor selections, leads, factory stock and all freight before relying on the figure. Complete a copy of the [quote sheet](quote.csv) with evidence. Keep W.U15 TPS2553DBVR-1 separate from W.U2 TPS2553DBVR.

## Running current

The [load model](checks.json) checks every +5V connection on A. The processor, display and 24 V stage have separate feeds. The 125 mA limit covers normal running and the initial load excluding capacitor charging. Keep coils off during charging.

| Sustained allocation at 5.25 V | mA |
| --- | ---: |
| K1, winding at 0 °C and −10% initial resistance | 38.47 |
| K2 and K3 together, same assumptions | 54.12 |
| All other insert loads | 25.00 |
| Total | 117.59 |

The 25 mA allocation covers 1.64 mA for bias and sensing, 3.40 mA for four feedback resistors, 0.16 mA for two feedback capacitors at 20 kHz, 3 mA quiescent for U28, 11 mA total driving the two Seed inputs, 1.5 mA for U27 and the gate clamp and 2 mA for leakage. These are design allowances. Verify actual Seed input impedance and current including coupling capacitors and bleed resistors. Check clamp injection in both directions. Measure startup, clipping, hot plugging and relay transitions separately. Verify the coldest winding temperature, since colder copper draws more current.

If the assembled unit exceeds either allowance, revisit the hardware before use. Do not reduce audio level, disable gain ranges or count firmware intervention as protection.

## Relay trade-offs

The [Omron drawing](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) shows the same eight terminals and bifurcated Ag + Au-alloy contacts. At 23 °C the 5 V winding drops from 100 to 30 mA. The cold model saves 89.79 mA. Rated operate and release times remain 7 and 3 ms under the catalogue conditions. The initial contact limit increases from 50 to 100 mΩ and the malfunction shock rating falls from 200 to 100 m/s². The H1 switching current rating is 1 A. Check the mounting and repeat contact tests after transport.

One 100 mΩ contact into a 10 kΩ resistive load adds about 0.000087 dB of calculated attenuation. This excludes oxidation, low-level nonlinearity, crosstalk and bounce. Omron warns of contact film after long energised periods. Verify both channels after extended wet operation and under vibration. D28 reports permission only.

**Release timing needs a real relay.** The H1 model assumes 136.47 Ω cold resistance, 5.25 V held, a 12 V drain plateau and constant inductance. With 20 µs sensing, 250 µs gate and logic delay and 3 ms travel, a 200 mH example leaves 887 µs of the 5 ms budget for bounce. At 400 mH only 44 µs remain. At 500 mH the budget is exceeded by 378 µs. These are sensitivity cases. The actual inductance, clamp and release time are unknown. Verify both contacts with the [dropout procedure](TEST.md#wet-to-dry-fault-recording) before accepting H1.

## Sustained overload protection

The fast U15 switch has to pass charging current. Its guaranteed limit cannot distinguish every running fault from startup. The [previous calculation](../c33/branch.json) puts the required charging current at 340.45 mA and the low-line 15 Ω fault near 328.50 mA even before cable loss. C37 retains the filtered monitor introduced in C35.

| Path | Function |
| --- | --- |
| U15.6 → LIMITED5 → R39 → INSERT5 → J3.1 | A 40 mΩ shunt feeds the same connector. W.C35 decouples U15 before R39. R24 senses the delivered side. U15 and U2 have different suffixes. |
| U16.4 and .5 → U16.6 | [INA190A4IDCKR](https://www.ti.com/lit/ds/symlink/ina190.pdf) senses across R39 at gain 200. Pins 1 and 2 are grounded. Check the 1DS marking. |
| R40 → C38 → U17.4 | 180 kΩ and 100 nF average the measured current. Require effective 80–120 nF and total resistance error ≤1.5%. |
| REF25 → R41 and R42 → U17.3 | 3.30 kΩ above 6.19 kΩ gives 1.631 V nominal. Keep both within 0.2% including drift. Check U10 with the divider drawing 263.44 µA nominally and up to 266 µA budgeted. |
| U17.1 → BAD_N → U8.4 | [TLV9021DCKR](https://www.ti.com/lit/ds/symlink/tlv9021.pdf) pulls the shared preset low on overload. Use the open-drain 1OT part. Verify CUT, both shutdown paths and actual current decay. **U16 and U17 remain live when SW1 is off.** |

### What the numbers mean

The [C37C copper extraction](copper.json) uses the actual two-layer layout. The WSL0805 footprint follows [Vishay 30100](https://www.vishay.com/docs/30100/wsl.pdf), page 2. Each land is 1.02 × 1.27 mm with a 0.50 mm gap. Separate sense tracks approach the inner edges. This is a two-terminal resistor. Current spreading, solder and temperature affect the measurement. The original mesh injected the whole load current at the centre of each land, giving 0.628–0.649 mΩ of apparent extra resistance at the sense pins. That approach exaggerates current crowding when solder conducts across the full termination.

The [distributed contact study](contact.csv) reuses the PCB copper and vias. Each overlapping cell conducts vertically through an assumed solder layer to an equipotential terminal. The two sides are solved separately with a 1 A test current and combined by linearity. Each of four mesh densities covers nine placement offsets and sixteen combinations of body length, width, terminal length and solder thickness. At nominal dimensions the centred estimates are 0.0085–0.0095 mΩ. The 100 cases span 0.00025–0.237 mΩ. **Use one model at a time.** The two contributions must never be added together.

The study assumes 30 µm copper at 50 °C, 0.13 mΩ·mm solder resistivity, 50–120 µm solder thickness, no voids, and no resistance along the terminal. It omits side fillets and actual internal current spreading. Offsets up to 0.10 mm each way apply only to the nominal body. The results help choose components. They cannot certify a joint or predict manufacturing yield.

**Require 39.70–40.50 mΩ installed**, including uncertainty, ageing and temperature. The ±1% shunt, ±75 ppm/°C and a 25 °C excursion from room temperature give about 39.526–40.713 mΩ when combined with the modelled contact spread. Ask the shop to select a loose part near 40 mΩ using a validated four-wire fixture. Target 39.90–40.10 mΩ including uncertainty. With that starting range and an assumed 0–0.25 mΩ contact contribution, the estimate is 39.825–40.425 mΩ. Only 0.075 mΩ remains at the upper end before other errors. Record the [assembled measurements](screen.csv) and verify the [actual trip](TEST.md#current-monitor-qualification).

The [calculation](checks.json) uses ±0.25% reference error, ±0.35% amplifier gain, ±50 µV input-referred error and ±12 mV at the comparator including leakage, offsets, noise and return shifts. TI SBOS863D gives ±15 µV at 1.8 V, up to 5 µV/V supply sensitivity, 80 nV/°C drift and 0.3% gain error with 7 ppm/°C drift. These allocations require verification under the actual common mode, reference connection and loading. A 10 nA leakage at the filter contributes about 1.80 mV. Compare local grounds, especially during switching. Validate U10 stability with the additional divider and routing.

| Conditional limit | Calculation |
| --- | ---: |
| Calculated trip for 39.70–40.50 mΩ installed | 197.123–209.673 mA |
| Lower margin at 125 mA plus 30 µA sensing | 72.093 mA |
| Filter time constant | 14.184–21.924 ms |
| 456 mA for 3 ms after 125 mA | 188.125 mA filtered peak, 9.00 mA below minimum trip |
| 20 Ω at 4.75 V, initially discharged filter | Up to 47.01 ms to threshold, plus device and shutdown delays |

## Simulations and limitations

The [416 C37C simulations](screened.csv) use the 196.8–210 mA acceptance endpoints. All 80 normal cases ran or restarted and all 272 intended shutdowns latched. Among 64 stress cases, all sixteen 22 Ω runs at 5.026 V with the 320 mΩ loop shut down. The worst 20 Ω time with the hot 500 mΩ loop fell from 49.17 ms to 34.69 ms. A 2 ms pulse at 15 Ω still passed without tripping. The [additional source and load tests](#c37c-trip-screen) show where failures return.

### Earlier wide limits for comparison

The [416 original control cases](transient.csv) below retain the earlier wide 196.8–224 mA range for comparison. They use a behavioural regulator and current monitor. All 80 normal cases ran or restarted. All 272 intended shutdowns latched. The remaining 64 probe the limits. Crossed cases swap the monitor threshold and filter extremes against the switch limit and arming pair. The model includes 50 µs amplifier lag and 60 pF on BAD_N. Times below end at KILL. Current may continue after that edge.

| Stimulus | Modelled KILL response |
| --- | --- |
| Running 15 Ω for 40 ms at J3 | 8/8 in 7.62–16.63 ms. Monitor disabled gave 0/8. |
| Cold 15 Ω | 8/8 at 39.86–167.96 ms from simulation start. Check reset overlap. |
| Running 16 Ω and 18 Ω for 40 ms | 8/8 each in 8.59–19.13 and 11.00–25.81 ms respectively |
| Remote 15 Ω for 150 ms | 8/8 in 8.54–18.81 ms |
| Remote 18 Ω | 16/16 in 12.55–30.19 ms |
| Remote 20 Ω | 16/16 in 16.67–46.67 ms. With a 500 mΩ loop another 16/16 in 17.15–49.17 ms. |
| Remote 22 Ω before screening | **8/16**. Sustained heating remains possible. |
| 2 ms at 15 Ω | 0/8. Check repeated pulses separately. |
| 220 µF or 158 mA during initial charge | 4/8 nuisance trips for each condition |
| Earlier 210 mA and 300 mA running loads | 4/8 and 8/8 tripped respectively |

Remote faults use a 5.026 V source behind 333 mΩ, a 190 mΩ switched path and a further 320 mΩ loop unless noted. The 500 mΩ test allows 290 mΩ hot fuse, 96 mΩ cable pair and 114 mΩ other resistance. These are test conditions. The source may sag farther. A 22 Ω fault at 4.75 V draws only 216 mA, below the highest calculated trip point. A downstream fault could dissipate up to **1.158 W indefinitely** at 5.17 V within the stated window. Retain the [2.358 W review](../c33/protection.md#where-heat-can-appear) for faults before R39 or monitor failure. Verify local heating, series faults, repeated overloads, threshold tolerances and current decay on an independently reviewed fixture.

## C37C trip screen

**Require 196.8–210.0 mA measured rising trip current on the finished assembly**, with uncertainty, temperature and drift included. The [divider calculation](checks.json) evaluates all 324 ordered pairs of 0603 precision resistor values in the basket, with a 266 µA current budget. Only 3.30 kΩ over 6.19 kΩ met the trip range over all 128 combinations of resistor, shunt, reference, gain, offset and comparator error limits. The result assumes the installed resistance passes its own test.

| Divider | Trip range using the same 39.70–40.50 mΩ installed range |
| --- | ---: |
| C37B · 4.99 kΩ over 10 kΩ | 201.684–214.370 mA |
| C37C · 3.30 kΩ over 6.19 kΩ | **197.123–209.673 mA** |

![Predicted rising trip limits against the acceptance window](trip.svg)

At 40 mΩ installed, the nominal C37C trip is 203.83 mA. The calculated extreme values leave only about 0.32 mA on either side inside the screen. Measure over temperature and include test error. Reject any unit outside either limit. The shop must check the higher reference current and stability on the assembled board. The [measurement checker](screen.py) also tests whether the measured transfer and trip could correspond to the same 7.983–8.325 mV sense threshold, allowing for measurement error.

For 22 Ω plus 0.50 Ω beyond J3, **4.75 V at J3 under fault** gives 211.11 mA. That leaves just 1.11 mA at the high trip limit. At 21.93 ms filter time constant an initially discharged filter takes 115.07 ms to cross, before comparator and shutdown delays. The 150 ms modelled fault duration does not establish a safe thermal exposure. The connector voltage under fault needs its own measurement.

The [144 additional simulations](window.csv) vary the source, loop resistance and load. Each row below includes sixteen monitor cases spanning the two timing extremes and both current limit corners, plus eight controls with the monitor disabled. All 48 disabled controls stayed powered. Source voltage here is before the modelled 333 mΩ source impedance and 190 mΩ switched path. It differs from the loaded voltage at J3.

| Source | Load and additional loop | Latched | KILL delay for trips |
| --- | --- | ---: | ---: |
| 5.026 V | 22 Ω + 320 mΩ | 16/16 | 23.59–54.93 ms |
| 5.026 V | 22 Ω + 500 mΩ | 16/16 | 24.47–58.75 ms |
| 4.900 V | 22 Ω + 500 mΩ | 16/16 | 28.29–81.83 ms |
| 4.800 V | 22 Ω + 500 mΩ | **8/16** | 32.51 ms |
| 5.026 V | 23 Ω + 500 mΩ | **8/16** | 31.17 ms |
| 5.026 V | 24 Ω + 500 mΩ | **8/16** | 45.95 ms |

**A resistive fault can still heat indefinitely.** The screened static ceiling at 5.17 V corresponds to 1.086 W. Retain the broader 1.158 W thermal review and the separate upstream and failed-monitor cases. Compare the raw captures with the [release record](TEST.md#current-monitor-qualification). Keep the hold if loading, source sag, trip timing, temperature rise or measurement error is unresolved.

## Protection window

W.R22 is 12.6 kΩ and W.R23 is 11.3 kΩ, both 0.1% initial and 0.2% total. The predicted trip range is 5.247–5.329 V against 5.170 V maximum steady regulation. At 12 pF the nominal sense time constant rises from 56.7 to 71.5 ns. Include that delay in the 1 µs limit. The independent energy estimate reaches **5.466 V**, only 34 mV below 5.50 V. It fails at 2 µs or with only 30 µF effective. Confirm actual switch cessation, temperature and local capacitance on a separately protected fixture.

Retain the C33 supply sequence and U15 qualifications. Hold charging load to 125 mA and downstream capacitance to 125 µF. Confirm startup with the real ramp. In [1,296 DC cases](checks.json), W.U15 output to J3 costs up to 7.04 mV including tracks and a conservative 41.5 mΩ DC loss allowance. The 4.77 V insert screen retains 88.942 mV at 200 mΩ hot A.F1 and 77.692 mV at the new 290 mΩ maximum. Modelled peak input demand during recovery is 1.935 A, 317.7 mA below the assumed breaker floor. The estimated ground shift at the comparator divider relative to U16 reaches 0.667 mV. Recheck the 1 µs shutdown budget with the shared BAD_N line and added U10 load.

## Audio, relay and controller

[Match MAIN and SEND levels](../c36/audio/README.md) with the intended mixer and load. The host engine reproduced neutral stereo exactly after 32 samples, excluding hardware delay. Depending on the codec scale, the analogue model predicts a 0.10 or 2.20 dB drop at 1 kHz for a 100 Ω source and 10 kΩ load. Use real measurements before changing any gain. The shared image remains at unity.

The [C34 feedback logic](../c34/README.md#relay-feedback), [gate timing](../c34/README.md#power-loss-and-restart), [3.3 V distribution](../c34/README.md#logic-supply-distribution) and [C33 firmware](../c33/firmware/README.md) still apply. Use C37 for the H1 winding, timing assumptions, power, assembly and price. The shared level tools use the unchanged amplifier values. Verify audio noise, switching transients, dropout, headroom, latency and both relay channels with the final power board.

## Reproduce the review

Run from the model directory with the repository on PYTHONPATH, KiCad 9, its system Python bindings and Shapely 2 for Gerber geometry. Keep assertions enabled. Add `--mesh` and `--spice` to regenerate the numerical studies with the required libraries. The complete chain checks the retained boards and the C33 guard. Verify the [ARM image](../c33/firmware/README.md#reproduction) separately.

```sh
python3 c37/screen.py --test
python3 verify_c37.py --review /tmp/c37-review --rfq /tmp/C37C-S2-RFQ.zip
cmp c37/checks.json /tmp/c37-review/checks.json
python3 c37_shop_test.py /tmp/c37-review
python3 c37/quote.py /path/to/completed-quote.csv
```

Use a fresh review directory and a new ZIP filename. The optional `--rfq` export contains the W and A quote files and a SHA-256 manifest. The handoff test injects nine faults into temporary copies, including a duplicate aperture and incorrect placement data.

For the separate mechanical audit install OpenSCAD, trimesh, manifold3d and NumPy. Run `python3 c36_switch.py --s2` to re-export the prints into a temporary directory, compare volumes and repeat the insertion checks. Run `python3 c36_switch_guide.py` to regenerate the guide.

The output is for review and quotes only. See the [release record](TEST.md).
