# AFX-1000C · C37 insert and C37D S2 power board

**Hold fabrication and powered use.** Use the C37 stereo and C37D S2 power boards together. The new Omron H1 bypass relay cuts coil dissipation from 500 mW to 150 mW nominal. The C37D monitor uses three resistor values already ordered for the insert. Its slower filter allows a lower trip threshold while retaining charging headroom. Check the [timing trade-off](#simulations-and-limitations) before any hardware trial. The revised limit is **125 mA at the insert**. Require the [C37D trip screen](#c37d-trip-screen) for each assembly. Prove normal operation with the actual mixer and all relays engaged.

[Release checklist](TEST.md) · [Offline locator](assembly.html) · [21-wire checklist](wiring.html) · [Harness test](harness.html) · [All references](manifest.csv) · [Order lots](orders.csv) · [Quote request](service.md)

## Six changes to check before assembly

| Location | Required part | Identification |
| --- | --- | --- |
| A.K1 | [Omron G5V-2-H1 DC5](https://www.lcsc.com/product-detail/C28066.html) | Check the **H1** marking and 166.7 Ω winding before soldering. The old relay also fits. Use the [inspection card](relay-check.html). |
| W.J1 | GCT USB4125-GF-A-0190 | 1.90 mm stakes. Reflow the six contacts and solder four grounded tabs separately. Use the [S2 process](service.md#usb-c-inspection). |
| W.R39 | [Vishay WSL0805R0400FEA](https://www.lcsc.com/product-detail/C4203251.html) | 40 mΩ, 1%. Match **C37D POWER S2** and its stencil using the [inspection card](shunt-check.html). |
| W.R40 | 309 kΩ, 0.1% | Same C861311 lot as A.R53. Keep W.R27 at 180 kΩ. |
| W.R41 | 6.19 kΩ, 0.1% | Same C861530 lot as A.R63. C37C put this value at R42. |
| W.R42 | 8.45 kΩ, 0.1% | Same C861590 lot as A.R51. |

**Use one revision throughout.** C37D S2 changes the three monitor values and front legend. The copper, masks, paste, outline and drills match C37C S2. Reject the older divider and filter. The [board checks](checks.json) verify the power, insert and panel placements and compare the power artwork against C36 with only the documented shunt and USB stencil edits. The C37 insert retains its H1 relay. The audio electronics, 21 wires, firmware and case are unchanged.

### Assembly data

Use the [shop brief](service.md) with the [power BOM](shop/power-bom.csv), [power positions](shop/power-positions.csv), [insert BOM](shop/insert-bom.csv), [insert positions](shop/insert-positions.csv), [non-SMT operations](shop/non-smt.csv) and [eleven shared purchases](shop/shared-lots.csv). The positions are KiCad origins with a marked pad for orientation review. A uses the upper left and negative Y coordinates. W uses the lower left and positive Y coordinates. The panel is a separate factory job. The verifier compares all 440 markers to copper and checks 1,202 stencil flashes. Supplier pick centres, rotation conventions and stencil process still need approval.

The [S2 USB footprint](power/RMX_C12.pretty/USB4125_GF_A_0190_HandShell.kicad_mod) adapts the KiCad 9 library USB_C_Receptacle_GCT_USB4125-xx-x-0190_6P_TopMnt_Horizontal by KiCad Libraries contributors. It renames the part, updates its description and removes F.Paste from four S1 tabs. The modified footprint retains [CC BY-SA 4.0 with the KiCad library exception](https://www.kicad.org/libraries/license/).

The [tray check](fit.json) sweeps the S2 board and all 26 underside joints through insertion and seating. At each USB stake, the model has 4.0 mm under the PCB. Limiting the complete joint to 2.5 mm leaves **1.5 mm to the printed floor**. Nominal tab projection is 0.30 mm before solder. Check actual joints, tray flatness, board seating and USB retention on the first build.

## Try the rear switch before ordering boards

The [five-piece fit trial](../c36/mechanical/README.md) uses one loose switch and about 8.4 g of plastic. The slider is removable from outside. Fit W with the slider out, slide the board rearward to engage the switch fin, then install the slider. Remove it before lifting W. Follow the [capacitor fit card](reservoirs.md) and check for at least 0.75 mm from C8 to the mated J24 and wires.

![Rear RUN slider and unpowered test fixture](../c36/mechanical/guide.svg)

## Matched build

| Board | Source | Assembly |
| --- | --- | --- |
| A · C37 stereo | [PCB](audio/insert.kicad_pcb) · [Schematic](audio/insert.kicad_sch) · [BOM](audio/bom.csv) | 100 × 100 mm. Fit **TI SN74LVC1G17DBVR** at A.U35 and **SN74AUP1G17DBVR** at A.U38. Verify the DBV reel. Pin 1 is isolated, upper left at X 66.8625, Y 63.050 mm for U35 and X 70.1625, Y 67.150 mm for U38 from the top left. |
| W · C37D S2 power | [PCB](power/power.kicad_pcb) · [Schematic](power/power.kicad_sch) · [BOM](power/bom.csv) · [Service scope](service.md) | 94 × 58 mm. Request 100 shop placements and inspection of U1 and U4. Keep the latch-off suffix at W.U15. **Unplug W.J1 before service. SW1 leaves circuitry live.** |
| P · C21 panel | [PCB](../c21/controller/panel.kicad_pcb) · [Factory list](../c21/controller/assembly-bom.csv) · [Placement](../c21/controller/positions.csv) | 326 × 149 mm. Use 163 factory placements including the touch chip and swing lever sensor. |

Keep all three boards at two layers, 1.6 mm FR-4 and 1 oz copper. Retain the [C20 tray and jack keys](../c20/README.md), [21 connections](../c33/wires.csv), four removable lid plugs, Seed3 65 MB and the [C15 cold hold](../c15/firmware/Timing.h). Select **PROFILE=c33** for the controller. Verify the [application checksum](../c33/firmware/build-check.json) and inspect both relay channels independently.

### Assembly and sourcing

1. Open the locator locally, select the board and search by reference. The [manifest](manifest.csv) joins all 440 board references to the [order](orders.csv). A, W and P distinguish repeated names. The eight P electrodes are copper. Count shared A/W lots once and keep the two-panel factory buy separate.
2. Have the shop review [100 front placements](service.csv), USB shell tabs and hidden-joint inspection on W. Obtain a second price for the skilled insert work. Leave W.A1, C7, C8, J3, J4, J24 and SW1 for final assembly. Use direct 22 AWG tails at W.J4 despite the connector footprint. Verify the nine A tail interfaces against the wiring and jack drawings. C2337 covers five 40-position strips including stock for the Seed and tails.
3. Check [loose harnesses](TEST.md#loose-harness-acceptance) against the [wiring table](../c33/wires.csv) before fitting the cable capacitor or soldering to a board. Check orientation from the specified side. The [supply](probes.svg), [protection](protection.svg), [relay](relay.svg), [gate](gates.svg), [current monitor](monitor.svg) and [feedback](feedback.svg) maps identify measurement points. **SW1 leaves parts of W live. Unplug W.J1 to isolate.**
4. The [109 LCSC lots](sourcing.csv) and [three Mouser lots and one element14 lot](distributor.csv) cover 255 references. Checks match all 163 factory references to the panel assembly BOM and compare 182 resistor and capacitor placements with package or radial dimensions, values and specified electrical requirements. Confirm component drawings and biased capacitance independently. A.C22–27 require 0603 X7R. A.C502 is a Panasonic KS candidate subject to leakage testing. Order estimates include ten 47 µF parts for selection. Two must meet the 0.30 µA output limit. Yield remains unknown.

## One DIY unit delivered to New Zealand

**NZ$861.08** includes 15% GST, minimum buys, five of each PCB, two factory-populated panels, filament and NZ$209.38 delivery allowances. Printing access is free. The NZ$650 target is flexible. The [calculation](cost-check.json) uses NZ$1.856944 per US dollar. NZ$363.10 is provisional, including freight. A 10% rise in allowances gives NZ$897.39. Owner tools and labour are assumed. Paid W and A assembly and X-ray are extra. If service includes the W stencil, start at NZ$854.67 plus service and any additional delivery.

The H1 relay adds NZ$0.17 over C36. The distributor listed 3,182 at US$1.6039 each with a one-piece minimum. R40, R41 and R42 use existing purchases. The three [capacitor lots](reservoirs.md) cost NZ$4.19. The TI listings for [U16](https://www.ti.com/product/INA190/part-details/INA190A4IDCKR) and [U17](https://www.ti.com/product/TLV9021/part-details/TLV9021DCKR) contribute NZ$3.46 combined. Three 40 mΩ shunts cost NZ$4.70 at US$0.7332 each, one fitted and two spares. The listing showed 104 available with a one-piece minimum. The wider transfer allowance covers the modelled unsorted range and saves NZ$7.79 against ten at the quantity break. Verify incoming tolerance, installed transfer and trip on every first article. All three monitor resistors fit within existing purchase quantities. Check assembly loss, stock, freight and test charges independently.

The [NZ cut tape snapshot](distributor.csv) records one piece each, with supplier prices before GST. The [order](orders.csv) uses GST-inclusive NZD and pre-tax USD. W.R14 uses the [Yageo RT series](https://www.mouser.com/datasheet/3/203/1/PYU_RT_1_TO_0_01_ROHS_L.pdf) B tolerance and D temperature code. Check the reel specification against the full order code. A short listing description conflicts with the 0.1% specification.

| Ref | Manufacturer part | NZD including GST | Incoming check |
| --- | --- | ---: | --- |
| A.D24 | STPS2L40AF | 2.16 | F2L4, SMA Flat, band to A24. Verify leakage and forward drop. |
| W.R6 | CRCW25128R20FKEGHP | 2.55 | 8.2 Ω, pulse-rated HP suffix. The supplier SKU ends in H. Verify the full manufacturer code. |
| W.R14 | RT0805BRD0793K1L | 0.26 | 93.1 kΩ, 0.1%, 25 ppm/°C. Require ≤0.2% total over life. |

The three Mouser parts and W.R39 replace NZ$28.07 of allowances with NZ$9.67 of listed parts. Include the **NZ$30 Mouser delivery allowance**. Check actual shipping, taxes and component loss. If another parcel covers all three Mouser parts at these prices with no incremental shipping, the estimate falls to NZ$831.08. Stock and price observations are snapshots, without a checkout or reservation.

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
| R40 → C38 → U17.4 | 309 kΩ and 100 nF average the measured current. Require effective 80–120 nF and total resistance error ≤0.2%. |
| REF25 → R41 and R42 → U17.3 | 6.19 kΩ above 8.45 kΩ gives 1.443 V nominal. Keep both within 0.2% including drift. Check U10 with the divider drawing 170.77 µA nominally and up to 172 µA budgeted. |
| U17.1 → BAD_N → U8.4 | [TLV9021DCKR](https://www.ti.com/lit/ds/symlink/tlv9021.pdf) pulls the shared preset low on overload. Use the open-drain 1OT part. Verify CUT, both shutdown paths and actual current decay. **U16 and U17 remain live when SW1 is off.** |

### What the numbers mean

The [C37D copper extraction](copper.json) uses the actual two-layer layout. The WSL0805 footprint follows [Vishay 30100](https://www.vishay.com/docs/30100/wsl.pdf), page 2. Each land is 1.02 × 1.27 mm with a 0.50 mm gap. Separate sense tracks approach the inner edges. This is a two-terminal resistor. Current spreading, solder and temperature affect the measurement. The original mesh injected the whole load current at the centre of each land, giving 0.628–0.649 mΩ of apparent extra resistance at the sense pins. That approach exaggerates current crowding when solder conducts across the full termination.

The [distributed contact study](contact.csv) reuses the PCB copper and vias. Each overlapping cell conducts vertically through an assumed solder layer to an equipotential terminal. The two sides are solved separately with a 1 A test current and combined by linearity. Each of four mesh densities covers nine placement offsets and sixteen combinations of body length, width, terminal length and solder thickness. At nominal dimensions the centred estimates are 0.0085–0.0095 mΩ. The 100 cases span 0.00025–0.237 mΩ. **Use one model at a time.** The two contributions must never be added together.

The study assumes 30 µm copper at 50 °C, 0.13 mΩ·mm solder resistivity, 50–120 µm solder thickness, no voids, and no resistance along the terminal. It omits side fillets and actual internal current spreading. Offsets up to 0.10 mm each way apply only to the nominal body. The results help choose components. They cannot certify a joint or predict manufacturing yield.

**Require 39.40–40.90 mΩ installed** including uncertainty, ageing and temperature. At ±1% initial tolerance, ±75 ppm/°C and a 25 °C excursion, the unselected shunt and modelled contact spread give 39.526–40.713 mΩ. Confirm the incoming part at 25 °C and measure transfer at U16 on the assembled board. The range is conditional on the new divider. Reject a unit that fails either the [transfer record](screen.csv) or the [actual trip test](TEST.md#current-monitor-qualification).

The [calculation](checks.json) uses ±0.25% reference error, ±0.35% amplifier gain, ±50 µV input-referred error and ±12 mV at the comparator including leakage, offsets, noise and return shifts. TI SBOS863D gives ±15 µV at 1.8 V, up to 5 µV/V supply sensitivity, 80 nV/°C drift and 0.3% gain error with 7 ppm/°C drift. These allocations require verification under the actual common mode, reference connection and loading. A 10 nA leakage at the filter contributes about 3.09 mV at nominal R40. That leaves about 8.9 mV of the 12 mV allowance for all other comparator-side errors. Compare local grounds, especially during switching. Validate U10 stability with the additional divider and routing.

| Conditional limit | Calculation |
| --- | ---: |
| Calculated trip for 39.40–40.90 mΩ installed | 172.366–187.329 mA |
| Lower margin at 125 mA plus 30 µA sensing | 47.336 mA |
| Filter time constant | 24.67056–37.15416 ms |
| 456 mA for 3 ms after 125.03 mA | 162.926 mA filtered peak, 9.07 mA below the 172 mA acceptance floor |
| 20 Ω at 4.75 V, initially discharged filter | Up to 57.77 ms to calculated threshold, plus device and shutdown delays |

## Simulations and limitations

The [416 C37D cases](c37d.csv) use the outer acceptance values of 172 and 188 mA. All 80 normal cases ran or restarted and all 272 intended shutdowns latched. Among 64 stress cases both earlier steady overloads (210 and 300 mA) tripped 8/8. A 2 ms pulse at 15 Ω passed 8/8. Excessive charging load or capacitance caused four false trips each. Compare the [C37C results](screened.csv) and [earlier wide limits](transient.csv). These are behavioural ngspice models. KILL indicates a shutdown command. Verify time to current cessation and energy on hardware.

| Stimulus | C37D result | C37C latest KILL |
| --- | --- | --- |
| Running 15 Ω for 40 ms | 8/8 in 9.00–17.41 ms | 13.97 ms |
| Running 18 Ω for 40 ms | 8/8 in 12.51–24.81 ms | 20.81 ms |
| Remote 20 Ω plus 500 mΩ | 16/16 in 18.25–37.59 ms | 34.69 ms |
| Remote 22 Ω plus 500 mΩ at 4.80 V | 16/16 in 28.19–63.91 ms | 8/16 stayed on |

**Timing trade-off.** Lowering the threshold catches more sustained overloads. Increasing R40 to 309 kΩ avoids tripping on a single charging pulse. It delays some larger overload trips. Repeated pulses can accumulate charge. At 24.67 ms time constant, a train of 456 mA for 3 ms followed by 125.03 mA for 30 ms has a calculated steady peak of 176.41 mA. With 50 ms between pulses it falls to 167.93 mA. For a repeating rectangular current, the rise above baseline at the peak is the pulse amplitude above baseline times (1 − exp(−on/τ)) / (1 − exp(−period/τ)). Check partial restarts and sustained cycling separately.

The [independent RC check](filter_check.py) gives a critical gap of 37.56 ms for C37D versus 26.99 ms for C37C at the most sensitive corners. It assumes indefinite repetition of the full pulse and a fixed baseline. At a 30 ms gap C37D may trip where C37C would continue. This is a modelled stress case. Actual restart patterns remain unknown. Capture the actual current, C38 initial voltage and recovery interval. A single 3 ms pulse can reach the earliest threshold if the filter already represents about 135.28 mA.

### Does the charging pulse fit the board?

The [charge and restart check](recharge.md) puts a full 125 µF recharge at 646.25 µC. The imposed 3 ms pulse above supplies 992.91 µC beyond the allowed running load. At a 30 ms gap, shortening the pulse to the full recharge gives **159.71 mA** instead of 176.41 mA. Across 144 simulated interruptions with the load discharging the capacitor, the highest filtered reading was 133.68 mA. Retain C37D for review. Verify reverse current, startup loading, U15 timing and real traces before accepting the design.

The [reverse-current review](backflow.md) covers 216 shutdown and upstream fault cases. With no extra sink, the largest simulated return current through U15 was 0.158 mA in the first 5 ms. A hypothetical 2.5 Ω load on REG5 raised the peak to 1.336 A. U16 cannot report the magnitude of that negative pulse. Require separate evidence for reverse stress and latch reset.

![C37D charge-limited and fixed-pulse calculations](recharge.svg)

## C37D trip screen

**Require 172–188 mA measured rising trip current** including drift and uncertainty. Verify 24.67–37.16 ms separately. Of 324 ordered pairs from the existing precision resistor lots, two satisfy both the current window and 172 µA reference budget. The chosen pair uses the same Yageo series as R40 and has slightly lower divider source impedance than 7.32 kΩ over 10 kΩ. The chart compares both designs over the new transfer range. C37C originally required a narrower range.

![Calculated C37C and C37D trip limits over the new transfer window](trip.svg)

At 40 mΩ the nominal C37D trip is 180.37 mA. A **loaded 4.75 V at J3** driving 22 Ω plus 0.50 Ω gives 211.11 mA, leaving 23.11 mA at the high limit. At 37.16 ms time constant a fully discharged filter takes 82.20 ms to reach threshold before comparator and switch delays.

The [240 line and load cases](c37d-window.csv) specify voltage **before** the modelled 333 mΩ source and 190 mΩ switched path. Additional loop resistance covers the hot fuse, cable and other losses. Each row includes sixteen tests crossing monitor and switch extremes and eight controls with the monitor disabled. All 80 disabled controls stayed on. Compare the [C37C cases](window.csv). All six repeated stimuli tripped within the original 90 ms check. Four further stress rows extend the observation to the full 150 ms stimulus. Enable persistence is checked from 160 to 230 ms after onset. The simulation pairs low threshold with short filter time and high threshold with long filter time. The independent step model evaluates all four combinations with a 50 Ω preload. It agrees with all 240 trip outcomes. The 128 simulated KILL edges follow ideal RC crossing by 0.174–0.314 ms. This compares models with shared assumptions and cannot validate real shutdown delay.

| Source | Load plus loop | Latched | KILL delay for trips |
| --- | --- | ---: | ---: |
| 5.026 V | 22 Ω + 320 mΩ | 16/16 | 22.89–49.51 ms |
| 5.026 V | 22 Ω + 500 mΩ | 16/16 | 23.43–51.03 ms |
| 4.900 V | 22 Ω + 500 mΩ | 16/16 | 25.91–57.51 ms |
| 4.800 V | 22 Ω + 500 mΩ | 16/16 | 28.19–63.91 ms |
| 5.026 V | 23 Ω + 500 mΩ | 16/16 | 26.87–61.35 ms |
| 5.026 V | 24 Ω + 500 mΩ | 16/16 | 31.19–77.05 ms |
| 4.800 V | 24 Ω + 500 mΩ | 16/16 | 39.35–120.43 ms |
| 4.800 V | 25 Ω + 500 mΩ | **8/16** | 48.87 ms |
| 5.026 V | 26 Ω + 500 mΩ | **8/16** | 45.17 ms |
| 4.800 V | 27 Ω + 500 mΩ | **0/16** | Remained on |

**A resistive fault can still heat indefinitely.** At 5.17 V, 188 mA allows 0.972 W of sustained branch input power. Retain the wider 1.158 W thermal review and separate upstream and failed-monitor cases. The 150 ms simulation duration establishes no safe exposure. Bound local heating independently, including test uncertainty, contamination, repeated faults and ineffective cutoff.

## Protection window

W.R22 is 12.6 kΩ and W.R23 is 11.3 kΩ, both 0.1% initial and 0.2% total. The predicted trip range is 5.247–5.329 V against 5.170 V maximum steady regulation. At 12 pF the nominal sense time constant rises from 56.7 to 71.5 ns. Include that delay in the 1 µs limit. The independent energy estimate reaches **5.466 V**, only 34 mV below 5.50 V. It fails at 2 µs or with only 30 µF effective. Confirm actual switch cessation, temperature and local capacitance on a separately protected fixture.

Retain the C33 supply sequence and U15 qualifications. Hold charging load to 125 mA and downstream capacitance to 125 µF. Confirm startup with the real ramp. In [1,296 DC cases](checks.json), W.U15 output to J3 costs up to 7.04 mV including tracks and a conservative 41.5 mΩ DC loss allowance. The 4.77 V insert screen retains 88.942 mV at 200 mΩ hot A.F1 and 77.692 mV at the new 290 mΩ maximum. Modelled peak input demand during recovery is 1.935 A, 317.7 mA below the assumed breaker floor. The estimated ground shift at the comparator divider relative to U16 reaches 0.736 mV. Recheck the 1 µs shutdown budget with the shared BAD_N line and added U10 load.

## Audio, relay and controller

[Match MAIN and SEND levels](../c36/audio/README.md) with the intended mixer and load. The host engine reproduced neutral stereo exactly after 32 samples, excluding hardware delay. Depending on the codec scale, the analogue model predicts a 0.10 or 2.20 dB drop at 1 kHz for a 100 Ω source and 10 kΩ load. Use real measurements before changing any gain. The shared image remains at unity.

The [C34 feedback logic](../c34/README.md#relay-feedback), [gate timing](../c34/README.md#power-loss-and-restart), [3.3 V distribution](../c34/README.md#logic-supply-distribution) and [C33 firmware](../c33/firmware/README.md) still apply. Use C37 for the H1 winding, timing assumptions, power, assembly and price. The shared level tools use the unchanged amplifier values. Verify audio noise, switching transients, dropout, headroom, latency and both relay channels with the final power board.

## Reproduce the review

Run from the model directory with the repository on PYTHONPATH, KiCad 9, its system Python bindings and Shapely 2 for Gerber geometry. Keep assertions enabled. Add `--mesh` and `--spice` to regenerate the numerical studies with the required libraries. The complete chain checks the retained boards and the C33 guard. Verify the [ARM image](../c33/firmware/README.md#reproduction) separately.

```sh
python3 c37/screen.py --test
python3 c37/filter_check.py
python3 c37/recharge_test.py
python3 c37/backflow.py --spice
python3 verify_c37.py --review /tmp/c37-review --rfq /tmp/C37D-S2-RFQ.zip
cmp c37/checks.json /tmp/c37-review/checks.json
python3 c37_shop_test.py /tmp/c37-review
python3 c37/quote.py /path/to/completed-quote.csv
```

Use a fresh review directory and a new ZIP filename. The optional `--rfq` export contains the W and A quote files and a SHA-256 manifest. The handoff test injects nine faults into temporary copies, including a duplicate aperture and incorrect placement data.

For the separate mechanical audit install OpenSCAD, trimesh, manifold3d and NumPy. Run `python3 c36_switch.py --s2` to re-export the prints into a temporary directory, compare volumes and repeat the insertion checks. Run `python3 c36_switch_guide.py` to regenerate the guide.

The output is for review and quotes only. See the [release record](TEST.md).
