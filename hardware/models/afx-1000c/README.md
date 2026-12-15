# AFX-1000C

A standalone stereo DJ effector with three-band isolation, ten scene effects, an X-Pad sampler and a spring-return release lever.

**[C53 Home 129k](c53/precision/README.md) · [NZ$774.51 combined estimate](c53/purchasing/README.md)** for one DIY unit including GST and delivery allowances, subject to inventory and shipping. [Offline freight checklist](c53/purchasing/review.html) · [NZ$801.52 reference estimate](c53/precision/estimate.csv)

Both estimates include the NZ$0.78 precision resistor at W.R43. The board layout, audio and controls stay unchanged. Hold fabrication and powered use pending startup, thermal and audio tests. [Assembly map](c53/precision/assembly.html) · [Controller startup study](c53/startup/README.md) · [Gate results](c53/precision/results.json) · [Verification](c53/precision/kit.json)

**[C53 Home · matched three-board review](c53/README.md) · NZ$800.74 for one DIY unit including GST and delivery allowances.** The revised power board adds a startup delay with hysteresis for NZ$2.95. Audio, controls, case and cabling stay unchanged. Hold fabrication and powered use pending physical checks. [Assembly map](c53/assembly.html) · [One-unit estimate](c53/estimate.csv) · [Cost comparison](c53/README.md#cost-for-one-delivered-diy-unit) · [Verification results](c53/kit.json)

## Previous engineering reviews

**[C49 Home NZ engineering review](c49/README.md) · NZ$796.33 estimated for one DIY unit including GST and delivery allowances after the TI price update. Hold orders, fabrication, flashing and powered use.** C49 changes W.R38 and A.C500 together to reduce peak demand during a restart. It keeps the three PCB layouts and full display allowance. The calculated boost margin is only 14 mV in the worst simultaneous load case. Confirm adapter performance, startup, fault recovery and audio on hardware before release.

[C49 one-unit order](c49/orders.csv) · [Display current and audio checks](c49/DISPLAY.md) · [Cost since C10](c49/README.md#delivered-cost) · [Cold-start check](c49/COLD.md) · [Supply card](c49/supply.svg) · [Verification results](c49/checks.json) · [Restart test](c49/README.md#check-repeated-recharge)

**[C52 insert protection](c52/README.md)** uses a 6.19 kΩ resistor from an existing lot on the C51 power PCB. The estimate stays at **NZ$797.79**. It stopped all 64 simulated 43 Ω faults within 124 ms. Verify the narrower restart margin, early regulator startup and sustained heating before fabrication. [C52 measurements](c52/screen.csv) · [Simulation results](c52/checks.json)

**[C51 routed power board](c51/README.md) · NZ$797.79 estimated for one DIY unit including GST and delivery allowances.** A shared switch signal replaces C50’s matched timing filters. The new power PCB and stencil need their own [placement guide](c51/inspect.svg). Startup current and sustained fault heating remain open. **Hold fabrication.**

### Previous C48B assembly

Use the following files for the original component values. Keep these assembly and order sheets separate from C49.

**[C48B engineering review](c48/README.md) · Hold orders, fabrication, flashing and powered use.** C48B corrects all 116 pushbutton lands. Use the C48B controller and stencil together. The display capacitor mounts on the controller. All four power wires run straight from their crimps to the power board without splices. C48B keeps the C47B stereo insert, C45B S2 power board and C44 firmware profile. Omit the earlier C21 cable capacitor. Use the flat-backed C48B keycaps and the revised knobs and dials.

[Adapter qualification](c48/SUPPLY.md) · [First prototype checks](c48/README.md#first-prototype) · [Pushbutton trial](c48/KEYS.md) · [Rotary caps](c48/ROTARY.md) · [Switch trial](c48/SELECTORS.md) · [Quote brief](c48/service.md) · [Assembly map](c48/assembly.html) · [Capacitor polarity](c48/polarity.svg) · [Unpowered cord trial](c48/bundle.svg) · [Display power review](c48/POWER.md) · [One-unit order list](c48/orders.csv) · [Verification results](c48/checks.json) · [Previous C47B and C21 set](c47/README.md)

**[NZ$792.11 combined home order](c48h/nz/README.md)** if element14 NZ confirms free standard delivery. Separate purchases are estimated at **[NZ$820.14 for home use](c48h/README.md)** with the 0–70 °C startup timer, or **NZ$873.85** with the industrial timer. Estimates include minimum quantities for one DIY unit, filament, GST and delivery allowances. This assumes free printer access. Labour, tools, professional assembly, inspection and rework are extra. [Why the estimate rose NZ$236.23 since C10](c48/README.md#cost-since-c10).

## Historical C24 engineering review

**[C24 power and build guide](c24/README.md)** · [Wiring card](c24/wiring.html) · [Offline assembly map](c24/assembly.html) · [Order list](c24/orders.csv) · [Assembly quote request](c24/service.md) · [Release record](c24/TEST.md)

**Hold PCB orders.** C24 adds a comparator to the power board. All 384 startup simulations and 64 sustained-fault cases now meet the [timing checks](c24/timing.svg). Actual converter startup, protection, audio quality, temperature, fit, quotes and independent review remain open. It uses the [C21 panel](c21/README.md), [C19 stereo insert](c19/README.md) and C20 case.

One DIY unit is estimated at **NZ$681.95 including GST and delivery**, with a NZ$32.03 allowance for a separate shipment. NZ$650 remains a target. Professional power-board assembly and inspection are recommended and unpriced. The gallery below illustrates C10.

**[C20 rear jack assembly](c20/README.md)** · [Fit sample](c20/mechanical/rcaFit.stl) · [Printed key](c20/mechanical/jackKey.stl) · [Cutaway guide](c20/mechanical/guide.svg) · [Fit checks](c20/TEST.md)

<details>
<summary>Earlier engineering revisions and review notes</summary>

[C23 power limits](c23/README.md) corrected the recovery overload. Eight reduced-power startup cases exceeded its earliest shutdown time. Use C24 for review.

[Earlier C22 power board](c22/README.md) introduced the regulated insert supply. C23 changes R5, R10 and R15. Keep the resistor lists separate.

[Earlier C18 assembly](c18/README.md) · [C17 four-layer electronics](c17/README.md). C19 keeps the C17 circuit and uses the full 163-placement panel. Keep the earlier 162-placement variants separate.

[Previous C16 insert](c16/README.md) · [Earlier independent review](c16/REVIEW.md). C17 adds high reference detection and a timer supply reserve. Keep earlier board sets separate.

[Earlier C15 recovery design](c15/README.md) · Superseded. Its recovery tests started in bypass and missed the transient while effects were active. Do not order the earlier inserts.

**[C14 power and bypass review](c14/README.md)** · [Checks](c14/checks.json) · [Acceptance record](c14/TEST.md). Use the C14 insert and supply together with the C12 controller and case. The one-unit estimate is NZ$649.63 including GST and delivery with U16 fitted by hand. **Hold fabrication** for sample tests, supplier review and a delivered quote.

**[C13 line supply revision](c13/README.md)** · [Revised insert](c13/audio/insert.kicad_pcb) · [Checks](c13/checks.json) · [Bench plan](c13/TEST.md). Pair the C13 insert with C12 controls and power. The calculated 22 V margin is 108 mV after allowances. Hold PCB orders until sample, power and supplier checks are complete.

**[C12 fabrication corrections](c12/README.md)** · [Fit tests and assembly](c12/ASSEMBLY.md) · [Verification](c12/checks.json). The three C12 boards are routed. Hold orders pending sample checks, power qualification, supplier review and delivered pricing. Earlier boards share issues documented in the [C11 audit](c11/audit/README.md).

**[C11 engineering review](c11/README.md)** · [Fit check and wiring](c11/ASSEMBLY.md) · [Test plan](c11/TEST.md). C11 adds a routed power board and revises the case and button fit. Fabrication and powered testing remain on hold.

</details>

**[C10 render gallery](c10/GALLERY.md)** · [C10 design and pricing](c10/README.md) · [C10 assembly guide](c10/ASSEMBLY.md) · [C10 plug map](c10/underside.svg) · [C10 controller](c10/controller/panel.kicad_pro)

C10 moves the controls onto one PCB and reduces the lid harness to four keyed plugs. Estimated one-unit cost is **NZ$637.62** including GST, delivery and a full spool. This assumes factory assembly of the panel surface-mount parts and owner assembly of the remaining electronics. Pricing, physical fit and audio performance still need confirmation.

## C09 classic panel

**[C09 render gallery](c09/GALLERY.md)** · [Playability and fit](c09/QUALITY.md) · [Interactive lighting](c09/viewer.html) · [Design and validation](c09/README.md) · [Order lots](c09/orders.csv)

C09 keeps the swing lever and classic 334 × 157 mm footprint. One matrix board replaces the four tiles. The cardless build generates its drum banks at startup. Estimated cost for one DIY unit is **NZ$631.29** with GST, delivery and a full spool, or **NZ$607.30** with supplied filament. Hold fabrication and power-up pending component, mechanical and electrical review.

## C08 home insert

**[C08 design and verification](c08/README.md)** · [Audio board](c08/audio/insert.kicad_pcb) · [Two-layer control board](c08/tile/tile.kicad_pcb) · [Wiring](c08/loom.csv) · [Orders](c08/orders.csv)

C08 estimates **NZ$785.54** for one complete DIY unit including GST and delivery, down NZ$105.29 from C07. NZ$556.10 is allowances. Both designs are routed. Hold fabrication for power protection, harness, mechanical and part review. Use the C08 bypass wiring and firmware together.

## C07 two-range insert

**[C07 engineering review](c07/README.md)** · [Audio PCB](c07/audio/insert.kicad_pcb) · [Repeated controller](c07/tile/tile.kicad_pcb) · [Panel wiring](c07/panel.csv) · [One-unit orders](c07/orders.csv)

C07 estimates **NZ$890.83** delivered including GST, with NZ$650 in allowances. The original noise and master headroom targets are relaxed. Use the opt-in F06 `c07` profile only with this design. Both boards are routed. **Hold fabrication and power-up** pending the checks in the review. C06 and earlier designs remain separate.

## C06 power architecture

**[C06 engineering review](c06/README.md)** · [Power project](c06/afx1000c.kicad_pro) · [Routed PCB](c06/afx1000c.kicad_pcb) · [C05 signal](c05/signal/signal_main.kicad_pro) · [Budget](c06/cost-check.json)

C06 uses one dual converter and keeps the six regulated outputs. The one-unit estimate is **NZ$1,571.70** including GST and a delivery allowance. **Hold fabrication and power-up.** The full-load startup estimate exceeds the inverter's minimum current limit. Load isolation, sequencing, ESS integration, sourcing and physical qualification remain open.

## C05 signal redesign

**[C05 engineering review](c05/README.md)** · [Signal project](c05/signal/signal_main.kicad_pro) · [PCB](c05/signal/signal_main.kicad_pcb) · [Panel wiring](c05/loom.csv) · [One-unit cost](c05/cost-check.json)

Pair C05 with the C04 supply and C03 panel plan. The one-unit estimate is **NZ$1,603.77** including GST and a delivery allowance. The NZ$900 ceiling and audio equivalence remain unproven. **Hold fabrication and power-up.** The ESS footprint is missing and the power protection design is incomplete.

## C04 power redesign

**[C04 engineering review](c04/README.md)** · [KiCad project](c04/afx1000c.kicad_pro) · [Schematic](c04/afx1000c.kicad_sch) · [Routed PCB](c04/afx1000c.kicad_pcb) · [Parts](c04/bom.csv) · [One-unit estimate](c04/cost-check.json)

The C04 prototype shares one source reference across five analogue regulators and preserves independent load monitoring. Its estimated one-unit cost of **NZ$1,613.59** includes GST and a delivery allowance. It remains over budget and has no fabrication or power-up approval. Use the separate C04 folder and checks for the new design. The C03 and C02 files below remain available for comparison.

## C03 sourcing study and C02 electronics

**Hold fabrication and power-up.** AFX-1000C is a separate cost-reduction experiment for the standalone AFX-1000. The original [S06/P06 pair](../../cad/engineering-06/README.md), active profile, firmware and enclosure remain unchanged. Neither the price ceiling nor audio equivalence has been demonstrated.

![C02 board placement and reserved protection bay](overview.svg)

[Power project](power/afx1000c.kicad_pro) · [Schematic](power/afx1000c.kicad_sch) · [Board](power/afx1000c.kicad_pcb) · [BOM](power/bom.csv) · [S06 interface schedule](interfaces.csv) · [Open connections](opens.json)

## C03 manufacturing and sourcing

[One-unit buying plan](SOURCING.md) · [Price comparison](purchase.csv) · [Kitting index](kitting.csv) · [Panel assembly map](panels/lot-pick.csv) · [LED connections](panels/lot-channels.csv)

C03 changes procurement and control-carrier panelisation. The C02 supply, audio PCB, firmware and product features remain unchanged. The two new panels use a five-copy minimum to supply the 34 installed carriers. They include trim tabs and need shop approval. Keep the original arrays below as the C02 reference.

![Carrier layouts for a five-copy minimum](panels/lot.svg)

## C02 electronics

- The **160 × 70 mm, four-layer** [power board](power/afx1000c.kicad_pcb) combines [P03](../../electronics/power_distribution/p03/README.md) and [E13](../../electronics/rail_monitor/README.md). The [C01 checkpoint](https://github.com/AxelMcKenna/AFX-1000/tree/7925cd4/hardware/models/afx-1000c) had 147 opens. C02 has zero. This covers the source and monitoring circuit only. The connector schedule, downstream protection and S06 remain separate work.
- **433 populated positions** plus bare J103. U5 uses the OPA2192 dual for the positive regulators. U24 uses a single OPA192 for analogue 5 V. These remove three unused channels. The [TI D-package pinouts](https://www.ti.com/lit/ds/symlink/opa192.pdf) differ. Check the new layouts and verify start-up and loop stability. U24 still runs from protected VIN ahead of buck enable. Neither regulator relies on a spare channel in another stage.
- R1/R3 now use 210 kΩ and 10 kΩ. R47 uses 210 kΩ against R46 at 15 kΩ. Removing R2 and R48 preserves both nominal raw feedback ratios. The positive divider draws 100 µA at 22 V, up from 66.7 µA. Check its changed impedance, C12 compensation and the two single resistors' availability and voltage ratings. Keep the eight raw divider elements within 0.1% total error.
- Of the 79 monitor resistors initially assigned 0.05% in C01, **16 series positions** now use 1% and **39 ratio positions** use 0.1%. The remaining 24 keep 0.05%. [Grade limits](grades.py) budget initial tolerance, 65 °C temperature excursion and drift separately. The eight windows pass only within those combined limits. Include solder shift and self-heating when qualifying parts. Coarse supervision still uses 0.1% total error. The other 37 source precision positions retain 0.01%.
- J101 is a vertical JST VH inlet next to Q101. Check the plug height, harness bend and clearance at H1 and J501. The new input pour, protected supply pour and ground returns require a current and thermal review. No P03 qualification transfers to this stack.
- The original [panel circuits](../../cad/two_board_controls_04/panel_electrical/README.md) are grouped in two translation-only arrays, [25 thin carriers](panels/array-06.kicad_pcb) at 0.6 mm and [nine thicker carriers](panels/array-16.kicad_pcb) at 1.6 mm. Both fit inside a 100 mm square before rails and tabs. [Offsets](panels/placement.csv) map back to each original. Copper, holes and relative LED positions stay intact. There are still 12 unique designs. Get fabrication pricing for mixed designs, tooling borders, tabs and separation. The separate sensor is outside these arrays.
- [Mechanical study](boards.scad) places S06 at its original XY datum, with 3 mm nominal board gap to C02. This tests bare outlines only. The 81 × 70 mm reserved area has no proven component fit, no mounting solution and no guard PCB. Do not use the P06 tray as a verified C02 housing.

## Power boundaries

Use a certified external 12 V supply as the design input. Retain the guarded P03 inlet, direct digital buck and separate preregulated quiet 5 V path. The source rating review must cover **2.4 A digital** and **251 mA analogue**, including startup and control loads. The earlier 1.8 A allowance missed the later P03 reserve. Keep the ±12 V pair at 150 mA per side and the ±19 V master pair at 25 mA per side pending load tests. The latter serves the OPA2992 rather than the entire audio chain.

**The guard is a required missing circuit.** Source outputs must pass through independent overvoltage disconnect, reverse-current blocking and sequenced startup before reaching S06. J501 and J502 sense the protected side. J503 returns the two bias measurements and J504 carries PRE_ANALOG_OK. Never bridge the source and sense headers to bypass the guard. The [interface schedule](interfaces.csv) associates logical endpoints, not approved physical leads or current ratings. The digital allocation is shared. The eFuse and voltage windows do not replace downstream isolation.

The target sequence starts dry, checks input and thermal conditions, qualifies the six sources, then closes the protected distribution paths under controlled inrush. Require all six load windows and both bias windows before enabling converter qualification. Preserve [E11](../../electronics/sequenced_bypass/README.md) settling, independent watchdog and manual bypass. The software truth table describes steady-state requirements only. Verify open, short, reverse feed, single-rail loss, brownout, startup, shutdown, stuck gate, cooling failure and watchdog loss on current-limited fixtures before connecting audio hardware. Keep active cooling in scope until the thermal design is demonstrated.

## Audio and controls

Use the original [S06](../../cad/engineering-06/signal/signal_main.kicad_pro), external ESS converter profile, full-memory Seed3, DSP, switches, 96 lighting channels, sensors, sample storage and lever. S06 still needs approved ESS lands and routing. The project preserves the same [audio targets](../../../research/hardware/audio-design-history.md). With a 10 kΩ load, master requires 12.283 V RMS (17.37 V peak) and send/return 3.162 V RMS for 20 dB headroom. Compare the same signal board on reference bench supplies and the candidate supply at matched gain with both channels driven, full lighting, SD access, relay switching and temperature extremes. Measure clipping, response, noise spectrum, channel separation, THD+N, latency and switching transients. Neither board has a measured baseline yet.

## One-unit cost decision

**NZ$1,692.89 including GST and estimated delivery** is an optimistic DIY scenario on 13 December 2026. The strict NZ$900 target is unmet. None of the seven lots has a delivered quote. The model excludes the missing guard and sequencer, incremental via fill and capping, panel tooling, the separate sensor board, test equipment, labour and redesign. The ESS allowance is US$20 with no confirmed supply. The price can rise materially.

| Lot | NZD incl. GST |
| --- | ---: |
| Full-memory Seed3 | 74.72 |
| S06 components and ESS allowance | 347.91 |
| C02 supply and external adapter | 458.75 |
| Prototype PCB lots | 249.85 |
| Controls, lighting, enclosure and cooling | 166.59 |
| Connectors, wiring and assembly supplies | 192.19 |
| Freight, minimum buys and spares | 202.87 |
| **Scenario total before missing costs** | **1,692.89** |

Compared with C02 at NZ$1,829.99, the 19 catalog lines reduce the estimate by **NZ$137.10**. The remaining gap is **NZ$792.89** before the costs above. Even deleting the entire PCB, hardware and freight allowances leaves NZ$1,047.97. Keeping the panel fabrication budget unchanged avoids guessing what a shop will charge for mixed designs. Totals are rounded after summing.

[Power IC inputs](ic-prices.csv) and [S06 IC inputs](signal-prices.csv) use TI quantity 1–99 tiers, assumed Analog Devices family price multipliers and allowances. Confirm that tape versions are available in singles. [Procurement](procurement.py) applies the [catalog snapshot](catalog.csv) with order multiples and stock checks to this baseline. The [calculation](costs.py) counts the two component schedules and prices remaining parts and services with explicit allowances. It converts at NZ$1.856944/USD with 15% GST. Enter complete, non-overlapping delivered quotes in [quotes.csv](quotes.csv). [Cost check](cost-check.json) replaces only the quoted lots and requires every lot before accepting a total below NZ$900. The historical NZ$880 allocation is a target only.

## Routing and verification

The [review record](verification.json) binds the board and schematic by SHA-256. KiCad 9.0.2 reports **zero opens, zero DRC errors, no dangling tracks or vias, clean ERC and zero schematic parity issues**. Both original arrays and both C03 panels pass DRC. All 199 residual warnings concern differences between embedded footprints and installed libraries. Review pad, paste, mask and courtyard geometry before accepting library updates. The original C01 library identifiers and UUID namespace are retained to preserve CAD references.

The [trace inventory](copper.csv) counts 1,517 through vias. [Via inspection](via-in-pad.csv) finds 491 distinct via centres inside same-net SMD pads, with 515 pad hits including opposite faces. Explicitly quote filled and capped vias or redesign those transitions. This centre test can miss partial pad overlap. Check drill registration, plating and annular rings separately. Trace totals omit zones and cannot establish current capacity. Review thin branches on VIN_PROTECTED, DC_IN and 5V_DIG_SRC, ground-plane interruptions, converter hot loops, feedback pickup, return currents and rail drops with actual copper thickness. The 73,728 monitor cases are static corner calculations. There are no manufacturing outputs.

From the repository root, use Python 3.11+ without optimization and KiCad 9.0.2 with its standard footprint libraries for this study. S06 itself remains in KiCad 10 format. The model reads its pinned geometry and board locator without rewriting S06.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 costs.py
python3 verify.py
```

To regenerate C02 and C03 in a clean checkout with Shapely 2.2.0 installed for lot.py use the following sequence. It replaces only the generated files in this model directory. The board generator expects Debian's /usr/share/kicad/footprints. The second command uses the interpreter providing KiCad's pcbnew bindings.

```sh
python3 board.py
/usr/bin/python3 refill.py
python3 panel.py
python3 lot.py
python3 model.py
python3 view.py
/usr/bin/python3 copper.py
python3 costs.py
python3 verify.py
```

The checked-in native PCB is the source of routed tracks and vias. The generator reads those items by net name before rebuilding placements and zones. Keep the PCB in the checkout and review CAD edits before regeneration. The checks reject routing regressions. Fabrication remains on hold pending physical and electrical qualification.

### S07 compatibility

The separate [S07 signal candidate](https://github.com/AxelMcKenna/AFX-1000/blob/945bdbadfb531a2a693dad35aec5ff1f4ab8878e/hardware/cad/engineering-07/signal/signal_main.kicad_pcb) appeared after the branch was cut. All 24 logical rows in the interface schedule matched S07 pad numbers and net names at board SHA-256 `8d5c45c3db50caec8fbd651ca33815ef04d24d0e1a2cdc4a2e930905bd199124`. Repeat with `python3 check_signal.py /path/to/signal_main.kicad_pcb` using the same environment as above. This test covers the named electrical endpoints only. It leaves the S06 baseline in place and makes no claim about harness reach, board fit or converter performance.
