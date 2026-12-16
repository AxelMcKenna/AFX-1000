# AFX-1000C

A standalone stereo DJ effector with three-band isolation, ten scene effects, an X-Pad sampler and a spring-return release lever.

**[C54 Home](hardware/models/afx-1000c/c54/README.md) · NZ$777.03 estimated for one DIY unit including GST and delivery allowances.** Hold orders, fabrication and powered use. The revised power board delays processor startup while the display supply charges. It adds NZ$2.52 without changing the audio board, controls, case or cable pin order. The narrow power margins still need bench measurements.

[Switch orientation and J4 pinout](hardware/models/afx-1000c/c54/placement.svg) · [Assembly map](hardware/models/afx-1000c/c54/assembly.html) · [One-unit estimate](hardware/models/afx-1000c/c54/estimate.csv) · [Verification](hardware/models/afx-1000c/c54/kit.json)

## Previous engineering reviews

**[C53 Home 129k](hardware/models/afx-1000c/c53/precision/README.md) · [NZ$774.51 combined estimate](hardware/models/afx-1000c/c53/purchasing/README.md)** for one DIY unit including GST and delivery allowances, subject to inventory and shipping. [Offline freight checklist](hardware/models/afx-1000c/c53/purchasing/review.html) · [NZ$801.52 reference estimate](hardware/models/afx-1000c/c53/precision/estimate.csv)

Both estimates include the NZ$0.78 precision resistor at W.R43. The board layout, audio and controls stay unchanged. Hold fabrication and powered use pending startup, thermal and audio tests. [Assembly map](hardware/models/afx-1000c/c53/precision/assembly.html) · [J4 lid trial and printable guide](hardware/models/afx-1000c/c53/cord/README.md) · [Controller startup study](hardware/models/afx-1000c/c53/startup/README.md) · [Proposed processor power delay](hardware/models/afx-1000c/c53/startup/stage/README.md) · [Gate results](hardware/models/afx-1000c/c53/precision/results.json) · [Firmware startup and memory tests](hardware/models/afx-1000c/c53/firmware/README.md) · [Verification](hardware/models/afx-1000c/c53/precision/kit.json)

**[C53 Home · matched three-board review](hardware/models/afx-1000c/c53/README.md) · NZ$800.74 for one DIY unit including GST and delivery allowances.** The revised power board adds a startup delay with hysteresis for NZ$2.95. Audio, controls, case and cabling stay unchanged. Hold fabrication and powered use pending physical checks. [Assembly map](hardware/models/afx-1000c/c53/assembly.html) · [One-unit estimate](hardware/models/afx-1000c/c53/estimate.csv) · [Cost comparison](hardware/models/afx-1000c/c53/README.md#cost-for-one-delivered-diy-unit) · [Verification results](hardware/models/afx-1000c/c53/kit.json)

**[C52 Home · matched three-board review](hardware/models/afx-1000c/c52/KIT.md) · NZ$797.79 for one DIY unit including GST and delivery allowances.** Hold fabrication and powered use. This pairs the C52 power assembly with the C49 insert population, C48B controller and C49 firmware. [Downloadable assembly map](hardware/models/afx-1000c/c52/assembly.html) · [Parts and cost](hardware/models/afx-1000c/c52/estimate.csv) · [Verification results](hardware/models/afx-1000c/c52/kit.json)

**[C52 insert protection](hardware/models/afx-1000c/c52/README.md)** uses a 6.19 kΩ resistor from an existing lot on the C51 power PCB. The estimate stays at **NZ$797.79**. It stopped all 64 simulated 43 Ω faults within 124 ms. Verify the narrower restart margin, early regulator startup and sustained heating before fabrication. [Cold-start comparison](hardware/models/afx-1000c/c52/startup/README.md) · [Unrouted enable option](hardware/models/afx-1000c/c52/startup/gate/README.md) · [C52 measurements](hardware/models/afx-1000c/c52/screen.csv) · [Simulation results](hardware/models/afx-1000c/c52/checks.json)

**[C49 Home NZ engineering review](hardware/models/afx-1000c/c49/README.md) · NZ$796.33 estimate for one DIY unit including GST and delivery allowances after the TI price update. Hold orders, fabrication, flashing and powered use.** C49 changes W.R38 and A.C500 together to reduce peak demand during a restart. It keeps the three PCB layouts and full display allowance. The calculated boost margin is only 14 mV in the worst simultaneous load case. Confirm adapter performance, startup, fault recovery and audio on hardware before release.

[Stock and price update](hardware/models/afx-1000c/c49/sourcing/README.md) · [C49 firmware and timer checks](hardware/models/afx-1000c/c49/firmware/README.md) · [C49 one-unit order](hardware/models/afx-1000c/c49/orders.csv) · [Display current and audio checks](hardware/models/afx-1000c/c49/DISPLAY.md) · [Cost since C10](hardware/models/afx-1000c/c49/README.md#delivered-cost) · [Cold-start check](hardware/models/afx-1000c/c49/COLD.md) · [Supply card](hardware/models/afx-1000c/c49/supply.svg) · [Verification results](hardware/models/afx-1000c/c49/checks.json) · [Restart test](hardware/models/afx-1000c/c49/README.md#check-repeated-recharge)

**[C50 power review](hardware/models/afx-1000c/c50/README.md)** tests a different RUN filter and two available chip variants on the same PCB. The estimated one-unit cost is NZ$798.01. Capacitor selection and physical restart checks are outstanding. Keep this trial separate from C49.

**[C51 routed power board](hardware/models/afx-1000c/c51/README.md) · NZ$797.79 estimated for one DIY unit including GST and delivery allowances.** A shared switch signal replaces C50’s matched timing filters. The new power PCB and stencil need their own [placement guide](hardware/models/afx-1000c/c51/inspect.svg). Startup current and sustained fault heating remain open. **Hold fabrication.**

### Previous C48B assembly

Use the following files for the original component values. Keep these assembly and order sheets separate from C49.

**[C48B engineering review](hardware/models/afx-1000c/c48/README.md) · Hold orders, fabrication, flashing and powered use.** C48B corrects all 116 pushbutton lands. Use the C48B controller and stencil together. The display capacitor mounts on the controller. All four power wires run straight from their crimps to the power board without splices. C48B keeps the C47B stereo insert, C45B S2 power board and C44 firmware profile. Omit the earlier C21 cable capacitor. Use the flat-backed C48B keycaps and the revised knobs and dials.

[Adapter qualification](hardware/models/afx-1000c/c48/SUPPLY.md) · [First prototype checks](hardware/models/afx-1000c/c48/README.md#first-prototype) · [Pushbutton trial](hardware/models/afx-1000c/c48/KEYS.md) · [Rotary caps](hardware/models/afx-1000c/c48/ROTARY.md) · [Switch trial](hardware/models/afx-1000c/c48/SELECTORS.md) · [Quote brief](hardware/models/afx-1000c/c48/service.md) · [Assembly map](hardware/models/afx-1000c/c48/assembly.html) · [Capacitor polarity](hardware/models/afx-1000c/c48/polarity.svg) · [Unpowered cord trial](hardware/models/afx-1000c/c48/bundle.svg) · [Display power review](hardware/models/afx-1000c/c48/POWER.md) · [One-unit order list](hardware/models/afx-1000c/c48/orders.csv) · [Verification results](hardware/models/afx-1000c/c48/checks.json) · [Previous C47B and C21 set](hardware/models/afx-1000c/c47/README.md)

**[NZ$792.11 combined home order](hardware/models/afx-1000c/c48h/nz/README.md)** if element14 NZ confirms free standard delivery. Separate purchases are estimated at **[NZ$820.14 for home use](hardware/models/afx-1000c/c48h/README.md)** with the 0–70 °C startup timer, or **NZ$873.85** with the industrial timer. Estimates include minimum quantities for one DIY unit, filament, GST and delivery allowances. This assumes free printer access. Labour, tools, professional assembly, inspection and rework are extra. [Why the estimate rose NZ$236.23 since C10](hardware/models/afx-1000c/c48/README.md#cost-since-c10).

[![Assembled C10 with three isolator knobs, a recessed beat strip, ten scene selectors and the orange swing release](hardware/models/afx-1000c/c10/renders/complete.jpg)](hardware/models/afx-1000c/c10/renders/complete.jpg)

*The C10 render illustrates the shape and controls. Use the C49 guide for the revised parts and the C48B guide for the controller gauge.*

<details>
<summary>Earlier hardware revisions and cost studies</summary>

**[C45 power with C44 audio](hardware/models/afx-1000c/c45/README.md)** lowers the current trip point using two resistor values already in the order. All 32 simulated 33 Ω faults shut down within 117 ms. The one-unit estimate remains **NZ$877.25 including GST and delivery allowances**. **Hold fabrication and powered use.** Lower-current heating, retained charge, bypass timing, mixer limits and audio still need bench evidence. [Assembly map](hardware/models/afx-1000c/c45/assembly.html) · [Verification report](hardware/models/afx-1000c/c45/checks.json)

**[C44 fixed stereo input](hardware/models/afx-1000c/c44/README.md)** removes the input relay so a range mistake cannot increase the voltage at the converter. The tradeoff is about 6.6 dB less signal above converter noise in SEND. **Hold fabrication and powered use.** Hot mixer outputs can still exceed the pin limit. One DIY unit is estimated at **NZ$877.25 including GST and delivery allowances**. [Source limits](hardware/models/afx-1000c/c44/README.md#where-the-margin-ends) · [Assembly map](hardware/models/afx-1000c/c44/assembly.html) · [Inspection sheet](hardware/models/afx-1000c/c44/pads.csv)

**[C43 passive input study](hardware/models/afx-1000c/c43/README.md)** removes 12 components and brings the owner-build estimate to **NZ$888.44 including GST and delivery allowances**. **Hold fabrication and powered use.** A high-level signal in SEND can exceed the Seed input rating. The [fault analysis](hardware/models/afx-1000c/c43/README.md#a-more-fault-tolerant-option) compares two fixed alternatives. [Signal drawing](hardware/models/afx-1000c/c43/input.svg) · [Assembly map](hardware/models/afx-1000c/c43/assembly.html)

**[C42 stereo insert with C40 S2 power](hardware/models/afx-1000c/c42/README.md)** remains the active-buffer reference. The new input amplifier tolerates a live reference with power removed. Two resistor changes reduce current from stored charge on the codec connections. **Hold fabrication** pending output injection, thermal, bypass, fit and audio checks. One DIY unit is estimated at **NZ$901.99** including GST and delivery allowances.

[Assembly map](hardware/models/afx-1000c/c42/assembly.html) · [Probe map](hardware/models/afx-1000c/c42/probes.svg) · [Combined order](hardware/models/afx-1000c/c42/orders.csv) · [Earlier C41 reference study](hardware/models/afx-1000c/c41/README.md)

[C42 unpowered assembly guide](hardware/models/afx-1000c/c42/mechanical/README.md) · [Print quantities](hardware/models/afx-1000c/c42/mechanical/print.csv) · [Left alignment sheet](hardware/models/afx-1000c/c42/mechanical/left.svg) · [Right alignment sheet](hardware/models/afx-1000c/c42/mechanical/right.svg)

## C37 reference build

**[C37 / C37D S2 build guide](hardware/models/afx-1000c/c37/README.md)** · [Relay check](hardware/models/afx-1000c/c37/relay-check.html) · [Wiring card](hardware/models/afx-1000c/c37/wiring.html) · [Capacitor fit](hardware/models/afx-1000c/c37/reservoirs.md) · [Charging and rapid restarts](hardware/models/afx-1000c/c37/recharge.md) · [Reverse current](hardware/models/afx-1000c/c37/backflow.md) · [Harness test](hardware/models/afx-1000c/c37/harness.html) · [Controller firmware](hardware/models/afx-1000c/c33/firmware/README.md) · [Assembly map](hardware/models/afx-1000c/c37/assembly.html) · [Parts by reference](hardware/models/afx-1000c/c37/manifest.csv) · [Order list](hardware/models/afx-1000c/c37/orders.csv) · [Shop quote request](hardware/models/afx-1000c/c37/service.md) · [Release record](hardware/models/afx-1000c/c37/TEST.md)

**Hold PCB orders and powered use.** C37 pairs a lower-power H1 bypass relay with a revised overload threshold. Use the corrected **C37D S2 power board and stencil** with the C37 insert and verify the **125 mA** running limit on hardware. S2 leaves all four USB shell slots clear of paste for separate soldering. Three resistors already on the shopping list lower the [trip threshold](hardware/models/afx-1000c/c37/README.md#c37d-trip-screen) to 180.37 mA nominal. All 16 simulated 22 Ω faults at 4.80 V latched, up from eight. The slower filter delayed some trips. At 4.80 V, eight of sixteen 25 Ω cases and all sixteen 27 Ω cases stayed powered. No hardware has passed this screen. Verify local heating, relay release, audio, fit and supplier evidence before fabrication. **SW1 leaves circuitry live. Unplug before service.**

One DIY unit is estimated at **NZ$861.08 including GST and delivery allowances**. NZ$650 is a flexible target. [Sourcing and shunt changes](hardware/models/afx-1000c/c37/README.md#one-diy-unit-delivered-to-new-zealand) include one shunt plus two spares and NZ$59.90 for the two extra parcels. Professional board assembly and hidden-joint inspection are recommended and unpriced. Use the [C37 stereo insert](hardware/models/afx-1000c/c37/audio/insert.kicad_pcb), [C37D S2 power board](hardware/models/afx-1000c/c37/power/power.kicad_pcb), [C21 panel](hardware/models/afx-1000c/c21/README.md), 21 wires and C20 case. The gallery below illustrates C10. [Earlier C36 build](hardware/models/afx-1000c/c36/README.md).

**[C39 gain relay evaluation](hardware/models/afx-1000c/c39/README.md)** keeps the C38 supply entry and all 21 wires. Two lower-current relays and two resistors improve modelled warm restart margin. Check continuous coil drive and fault heating before adoption. One DIY unit is estimated at **NZ$892.11 including GST and delivery allowances**. [C39 relay card](hardware/models/afx-1000c/c39/relays.svg) · [C39 assembly map](hardware/models/afx-1000c/c39/assembly.html)

**[C38 insert evaluation](hardware/models/afx-1000c/c38/README.md)** adds two parts to reduce reverse current without extra wiring. The modelled one-unit estimate is NZ$873.94 including GST and delivery allowances. Turn-off, loaded voltage and [warm relay pickup](hardware/models/afx-1000c/c38/pickup.md) still need bench verification. Keep C37 as the baseline and use the separate [C38 assembly map](hardware/models/afx-1000c/c38/assembly.html) for this candidate.

**[Shared stereo gain and headroom tests](hardware/models/afx-1000c/c36/audio/README.md)** · [Simulation results](hardware/models/afx-1000c/c36/audio/simulation.json) · [Bench readings](hardware/models/afx-1000c/c36/audio/levels.csv)

**[Try the rear RUN switch without a PCB](hardware/models/afx-1000c/c36/mechanical/README.md)** · [Assembly drawing](hardware/models/afx-1000c/c36/mechanical/guide.svg) · [Printable models](hardware/models/afx-1000c/c36/mechanical)

**[C20 rear jack assembly](hardware/models/afx-1000c/c20/README.md)** · [Fit sample](hardware/models/afx-1000c/c20/mechanical/rcaFit.stl) · [Printed key](hardware/models/afx-1000c/c20/mechanical/jackKey.stl) · [Cutaway guide](hardware/models/afx-1000c/c20/mechanical/guide.svg) · [Fit checks](hardware/models/afx-1000c/c20/TEST.md)

### Earlier studies

[C32 stereo insert](hardware/models/afx-1000c/c32/README.md) was paired with C33 power. Keep that order and release record together.

[C31 relay buffer](hardware/models/afx-1000c/c31/README.md) introduced 3.3 V drive. C32 revised the resistor, MOSFET and capacitor list.

[C30 five-volt relay logic](hardware/models/afx-1000c/c30/README.md) is archived. Keep its board, component list and probe positions separate.

[C29 insert current protection](hardware/models/afx-1000c/c29/README.md) introduced the branch cutoff retained in C33.

[C28 startup protection](hardware/models/afx-1000c/c28/README.md) retains arming during short switch taps. C29 adds current limiting and moves the low voltage sense to W.J3.

[C27 independent arming](hardware/models/afx-1000c/c27/README.md) was sensitive to slow startup. C28 adds a fixed-delay supervisor and retains arming through short switch taps.

[C26 insert shutdown](hardware/models/afx-1000c/c26/README.md) left undervoltage detection disarmed if READY never arrived. C27 adds an independent startup timer.

[C25 boost timing](hardware/models/afx-1000c/c25/README.md) introduced a fixed startup interval. C26 adds protection for the separate insert regulator.

[C24 comparator](hardware/models/afx-1000c/c24/README.md) passed sustained faults but missed nine intermittent cases.

[C23 power limits](hardware/models/afx-1000c/c23/README.md) corrected the recovery overload. Eight reduced-power startup cases exceeded its earliest shutdown time.

[Earlier C22 power board](hardware/models/afx-1000c/c22/README.md) introduced the regulated insert supply. C23 changes R5, R10 and R15. Keep the resistor lists separate.

[Earlier C18 assembly](hardware/models/afx-1000c/c18/README.md) · [C17 four-layer electronics](hardware/models/afx-1000c/c17/README.md). C19 keeps the C17 circuit and uses the full 163-placement panel. Keep the earlier 162-placement variants separate.

[Previous C16 insert](hardware/models/afx-1000c/c16/README.md) · [Earlier independent review](hardware/models/afx-1000c/c16/REVIEW.md). C17 adds high reference detection and a timer supply reserve. Keep earlier board sets separate.

[Earlier C15 recovery design](hardware/models/afx-1000c/c15/README.md) · Superseded. Its recovery tests started in bypass and missed the transient while effects were active. Do not order the earlier inserts.

**[C14 power and bypass review](hardware/models/afx-1000c/c14/README.md)** · [Checks](hardware/models/afx-1000c/c14/checks.json) · [Acceptance record](hardware/models/afx-1000c/c14/TEST.md). Use the C14 insert and supply together with the C12 controller and case. The one-unit estimate is NZ$649.63 including GST and delivery with U16 fitted by hand. **Hold fabrication** for sample tests, supplier review and a delivered quote.

**[C13 line supply revision](hardware/models/afx-1000c/c13/README.md)** · [Revised insert](hardware/models/afx-1000c/c13/audio/insert.kicad_pcb) · [Checks](hardware/models/afx-1000c/c13/checks.json) · [Bench plan](hardware/models/afx-1000c/c13/TEST.md). Pair the C13 insert with C12 controls and power. The calculated 22 V margin is 108 mV after allowances. Hold PCB orders until sample, power and supplier checks are complete.

**[C12 fabrication corrections](hardware/models/afx-1000c/c12/README.md)** · [Fit tests and assembly](hardware/models/afx-1000c/c12/ASSEMBLY.md) · [Verification](hardware/models/afx-1000c/c12/checks.json). The three C12 boards are routed. Hold orders pending sample checks, power qualification, supplier review and delivered pricing. Earlier boards share issues documented in the [C11 audit](hardware/models/afx-1000c/c11/audit/README.md).

**[C11 engineering review](hardware/models/afx-1000c/c11/README.md)** · [Fit check and wiring](hardware/models/afx-1000c/c11/ASSEMBLY.md) · [Test plan](hardware/models/afx-1000c/c11/TEST.md). C11 adds a routed power board and revises the case and button fit. Fabrication and powered testing remain on hold.

</details>

## C10 design gallery

[C10 design and cost](hardware/models/afx-1000c/c10/README.md) · [C10 assembly guide](hardware/models/afx-1000c/c10/ASSEMBLY.md) · [Exploded view](#exploded-assembly) · [Mac app and plugins](#run-it) · **[Original AFX-1000 design](AFX-1000.md)**

**C10** is a standalone stereo DJ effects processor with three-band isolation, ten scene effects, an X-Pad sampler and a spring-return release lever. The controls and processor lift out together on one board. Four keyed plugs connect the lid to the base.

**Earlier C10 prototype · 334 × 157 mm · 48 kHz.** The estimated DIY cost for one unit is **NZ$637.62** including GST, delivery and filament, assuming free printer access. Pricing, physical fit and audio performance still need confirmation. Hold fabrication and power-up pending review.

Select any render for full resolution. The finishes, lighting and component bodies are illustrative. [Gallery and rendering instructions](hardware/models/afx-1000c/c10/GALLERY.md) · [Panel PCB](hardware/models/afx-1000c/c10/controller/panel.kicad_pro) · [Print list](hardware/models/afx-1000c/c10/mechanical/print.csv) · [Parts and order quantities](hardware/models/afx-1000c/c10/orders.csv)

**Proprietary — all rights reserved.** Original project code, firmware, PCB and housing designs require a separate written license for reuse, builds, manufacture or redistribution. Public access and build instructions do not grant that permission. Third-party licenses and GitHub's applicable platform permissions remain in effect. See [LICENSE](LICENSE) and [dependency notices](THIRD_PARTY_NOTICES.md).

## Controls and lighting

[![Dim-room view with amber meters, selected effects and a red 128 BPM display](hardware/models/afx-1000c/c10/renders/lights.jpg)](hardware/models/afx-1000c/c10/renders/lights.jpg)

| Isolate FX and X-Pad | Scene and Release FX |
| --- | --- |
| [![Three band controls above the four sampler keys and eight beat divisions](hardware/models/afx-1000c/c10/renders/sampler.jpg)](hardware/models/afx-1000c/c10/renders/sampler.jpg) | [![Scene selectors around the depth dial beside the swing lever and its return loop](hardware/models/afx-1000c/c10/renders/scene.jpg)](hardware/models/afx-1000c/c10/renders/scene.jpg) |

The eight beat divisions sit on a continuous film over the touch electrodes. On the right, select Back Spin, Echo or Vinyl Brake with the slide, then pull the orange lever to vary the effect. The return post partly hides the **SPIN** label from the angle shown in the close-up. The overhead view shows all three labels.

[Panel layout](hardware/models/afx-1000c/c10/mechanical/assembly.svg) · [Full-size overlay](hardware/models/afx-1000c/c10/mechanical/legends.svg) · [Keycap markings](hardware/models/afx-1000c/c10/mechanical/caps.svg)

## Exploded assembly

[![Five layers showing the controls, printed lid, full-width controller, power and audio assemblies, and lower tray](hardware/models/afx-1000c/c10/renders/exploded.jpg)](hardware/models/afx-1000c/c10/renders/exploded.jpg)

The printed lid captures the button and slide caps. The **326 × 149 mm** board underneath spans both lid halves. The stereo insert and power modules stay in the tray when you lift off the lid. Wiring and some small hardware are omitted to show how the parts line up.

## The removable controller

[![Component side of the controller with the pots, keys, display, meters and touch strip in place](hardware/models/afx-1000c/c10/renders/front.jpg)](hardware/models/afx-1000c/c10/renders/front.jpg)

The upper face carries ten pots, 29 push switches, four slides, three digits and 72 indicators. The angle sensor sits directly below the lever pivot.

[![Underside of the lid with the Seed 3 and four white connectors visible](hardware/models/afx-1000c/c10/renders/back.jpg)](hardware/models/afx-1000c/c10/renders/back.jpg)

With the lid turned over and the rear edge at the top, the two-pin bypass header is at the upper left. The other three surround the processor.

[![Detail of the Seed 3 between the six-pin relay, five-pin audio and four-pin power headers](hardware/models/afx-1000c/c10/renders/sockets.jpg)](hardware/models/afx-1000c/c10/renders/sockets.jpg)

| Header | Pins | Connection |
| --- | ---: | --- |
| J2 | 2 | Manual bypass |
| J4 | 4 | Processor and display power |
| J5 | 5 | Stereo audio in and out, with ground |
| J6 | 6 | Relay control and supply |

[Connector locations](hardware/models/afx-1000c/c10/underside.svg) · [Earlier C10 harness, 17 conductors](hardware/models/afx-1000c/c10/loom.csv) · [Assembly sequence](hardware/models/afx-1000c/c10/ASSEMBLY.md)

## Inside the base

[![Open tray with the two power assemblies in the centre and the square stereo insert at the right](hardware/models/afx-1000c/c10/renders/installed.jpg)](hardware/models/afx-1000c/c10/renders/installed.jpg)

The left side is open because the controller now travels with the lid. The two small boards illustrate the space reserved for the protected 5 V supply and 24 V converter. The **100 × 100 mm** stereo insert on the right carries over from C08.

[![Rear panel showing the low-voltage openings, switch and two pairs of RCA jacks](hardware/models/afx-1000c/c10/renders/ports.jpg)](hardware/models/afx-1000c/c10/renders/ports.jpg)

## Circuit boards

[![Unpopulated component side of the routed C10 panel with eight touch electrodes along the lower edge](hardware/models/afx-1000c/c10/renders/copper.jpg)](hardware/models/afx-1000c/c10/renders/copper.jpg)

The eight rectangular electrodes are part of the controller PCB. Solder mask covers them beneath the touch film.

[![Close-up of the C08 stereo insert with the analogue stages, capacitors and relays](hardware/models/afx-1000c/c10/renders/audio.jpg)](hardware/models/afx-1000c/c10/renders/audio.jpg)

[Controller PCB](hardware/models/afx-1000c/c10/controller/panel.kicad_pcb) · [Stereo insert PCB](hardware/models/afx-1000c/c08/audio/insert.kicad_pcb) · [Base connections](hardware/models/afx-1000c/c10/base.csv)

## Other designs

- **[Original AFX-1000](AFX-1000.md)** · Separate signal and power boards, enclosure renders, PCB layouts and engineering checks.
- **[AFX-1000C C09](hardware/models/afx-1000c/c09/GALLERY.md)** · Earlier hand-wired panel with an [interactive lighting preview](hardware/models/afx-1000c/c09/viewer.html) and [DIY build estimate](hardware/models/afx-1000c/c09/README.md).
- [Compare AFX-1000C revisions](hardware/models/afx-1000c/README.md)

## AFX-1000 software

[![Build](https://github.com/AxelMcKenna/afx-1000/actions/workflows/build.yml/badge.svg)](https://github.com/AxelMcKenna/afx-1000/actions/workflows/build.yml)
![macOS 12+](https://img.shields.io/badge/macOS-12%2B-222222?style=flat-square&logo=apple&logoColor=white)
![Standalone / AU / VST3](https://img.shields.io/badge/Standalone-AU_%2F_VST3-222222?style=flat-square)
![C++20](https://img.shields.io/badge/C%2B%2B-20-167d8d?style=flat-square)
![Standalone hardware development](https://img.shields.io/badge/Hardware-Standalone_development-d69a36?style=flat-square)

The shared C++20 audio engine runs as a native Mac app, AU and VST3. Use it with rekordbox through app capture or an audio interface. The effects and factory drums are original implementations. Matching the RMX-1000’s sound and timing remains a work in progress.

The features below describe the software. C10 uses internal drum banks and has no card-based sample or preset import.

### What's in it

- **Scene FX:** BPF Echo, Echo, Noise, Spiral Up, Reverb Up, HPF Echo, LPF Echo, Crush Echo, Spiral Down and Reverb Down.
- **Isolate FX:** three bands, with Isolator, Cut/Add, Trans/Roll and Gate/Drive modes.
- **X-Pad:** four internal drums and four sample banks, 16 bank variants, WAV import, pitch, rolls, hold and overdub.
- **Release FX:** Back Spin, Echo and Vinyl Brake.

Auto BPM, tap tempo, quantized rolls, assignable X-Pad divisions including triplets, MIDI learn, soft takeover and DAW automation are included.

Loop tempo and pitch have separate playback controls. AUTO can follow detected beat phase, and MIDI clock supports Start, Stop, Continue and Song Position Pointer. See [sync](docs/synchronization.md) and [sample stretching](docs/sample-stretching.md) for the implementation limits.

Overdub runs a four-beat pattern. Each bank holds 16 seconds of audio; slot 1 supports BPM-tagged loops. Sample editing includes trim, reverse, normalization and BPM/loop settings. Pad one-shots trigger immediately.

### Latest sound pass

Rebuilt kick, snare, clap and hat voices, with independent gain, decay and envelope choices. Noise now has a resonant filter sweep, shaped modulation and a damped echo return. Faster pitched playback uses a band-limited reader; a linked stereo peak limiter catches output overshoots.

Pitch travel has separate up/down ranges from 1 to 24 semitones. The extra range is a project extension. These changes are implemented, but have not been matched against recordings of an RMX-1000. [DSP notes](docs/dsp-model.md) cover the details and limits.

## Run it

Requires macOS 12+, Xcode Command Line Tools and CMake 3.24+. The default native app needs no third-party SDK. Ableton Link is optional and disabled by default.

```sh
git clone git@github.com:AxelMcKenna/afx-1000.git
cd afx-1000
./build-app.sh
open build/RMX.app
```

**Cmd+,** opens audio setup. Pick an input and output, then start audio.

Audio setup remembers devices, channel pairs and buffer size. A previously active route can resume on launch when its devices are available. **Stop Audio** disables that automatic resume.

**Space** bypasses. **Esc** resets the effects. **T** taps tempo. **1-4** trigger the pads. Hold **Shift** while dragging for fine adjustments.

### With rekordbox

On macOS 14.2+, select **rekordbox - direct app capture** as the RMX input and choose your speakers or headphones as the output. Start audio, approve macOS capture access if prompted, then play a track in rekordbox.

The capture route mutes duplicate dry playback while active. Stopping it restores normal rekordbox playback. The AU/VST3 versions are for plugin hosts; rekordbox integration uses audio routing.

For an FLX4 or FLX6 with an audio interface:

```text
FLX master RCA -> Interface inputs -> RMX -> Interface outputs -> Speakers
rekordbox cue  -> FLX headphones
```

Physical FLX routing and cue separation still need testing. BlackHole and mixer send/return setups are covered in the [routing guide](docs/routing.md).

## Repository layout

| Directory | Purpose |
| --- | --- |
| `src/`, `include/` | Shared audio engine, public headers and native/plugin adapters |
| `firmware/`, `hardware/` | Embedded targets, electronics, mechanics and qualification evidence |
| [`tools/`](tools/README.md) | Audio tools grouped by effect, C++ probes, command-line utilities and packaging |
| [`tests/`](tests/README.md) | Separate core, audio, hardware, packaging and tooling suites |
| `research/` | Investigations, experiment sources and recorded measurements |
| `docs/`, `assets/`, `prototypes/` | Guides and review records, product assets and earlier UI prototypes |

Former source paths are listed in the [migration index](docs/path-migrations.json). Build outputs and large local artifacts remain under ignored `build*/` directories.

## Build

### Python tooling

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run from the repository root:

```sh
uv sync --locked
uv run --locked python -m unittest discover -s tests/tooling
uv run --locked python -m unittest discover -s tests/hardware -p 'a*_integration_tests.py'
```

uv uses Python 3.12 from `.python-version` and creates an ignored `.venv/`. The root `pyproject.toml` declares NumPy, Pillow, SciPy, Shapely and trimesh; `uv.lock` pins the resolved environment. Run Python tools with `uv run --locked python ...`. Use `uv add <package>==<version>` to change a pinned dependency, and commit both project metadata and the lockfile.

Configure CMake through `uv run --locked cmake ...` so its Python tests use this environment. An existing CMake build may retain a previously selected interpreter; use a fresh build directory or explicitly set `-DPython3_EXECUTABLE=/absolute/path/to/.venv/bin/python` when reconfiguring.

The six hardware `requirements.txt` files remain frozen dependency snapshots referenced by historical source hashes. New development and CI use the root uv project. OpenSCAD, KiCad and the ARM toolchain remain separate native dependencies; checks that need KiCad's `pcbnew` module still use KiCad's own Python interpreter.

<details>
<summary>AU, VST3 and JUCE standalone</summary>

```sh
cmake -S . -B build-plugins \
  -DCMAKE_BUILD_TYPE=Release \
  -DRMX_BUILD_PLUGINS=ON
cmake --build build-plugins --parallel 4
```

Fetches JUCE 8.0.6. Use `-DRMX_JUCE_PATH=/path/to/JUCE` for a local checkout. Outputs are in `build-plugins/RMXPlugin_artefacts/Release/`.

For a universal Mac build, use a fresh build directory and add `'-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64'`. Distribution signing and notarization need your Apple credentials. The native build script signs ad hoc for local use.

JUCE's license applies to distribution of the plugin builds.

</details>

<details>
<summary>Core, checks and offline rendering</summary>

The core builds on macOS and Linux, independently of the UI.

```sh
uv run --locked cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 4
ctest --test-dir build --output-on-failure
./build/rmx_benchmark
./build/rmx_render input.wav output.wav "assets/presets/Spiral Build.rmx"
```

The renderer's preset argument is optional. Benchmarks measure DSP time, not physical audio latency.

To render 21 drum/pitch/roll and Noise audition clips without opening an audio device:

```sh
cmake --build build --target rmx_sound_preview --parallel 4
./build/rmx_sound_preview build/sound-audition
```

Choose a new output directory each time. These clips use the current engine; they are not recordings of the original hardware.

</details>

## Status

| Area | Current state |
| --- | --- |
| Native Mac audio | Direct rekordbox capture and speaker output have worked in a live session. The latest saved-route/restart behavior still needs a live check. |
| AU / VST3 | Build locally. Earlier universal artifacts include Apple Silicon and Intel slices; the latest sound review builds are arm64. Full DAW validation and Intel runtime checks remain open. |
| Engine and firmware | F06 records 16 passing host groups and clean ARM builds for onboard and external-converter profiles. The source snapshot also records five focused sanitizer groups. Actual MCU timing and hardware operation remain unverified. |
| Synchronization | AUTO, tap, host transport and MIDI clock are implemented. Optional Link builds and controlled local peer tempo/phase checks pass; live rekordbox and audio-loopback alignment remain unverified. See [sync](docs/synchronization.md). |
| Sound matching | Latest drum/Noise changes are ready for listening. No reference-unit comparison or claim of identical effects. |
| Live use | Physical FLX4/FLX6 routing, cue separation, a live two-hour soak and measured round-trip latency remain open. |

The engine uses stereo floating-point audio and preallocated processing buffers. The core audio callback does no allocation, locking, file I/O or UI work. Signal checks cover 44.1, 48, 88.2 and 96 kHz. Results belong to the revisions and configurations documented in [validation](docs/validation.md); they do not establish MCU deadlines or hardware-equivalent specifications. See [specifications](docs/specifications.md) for the remaining measurements.

## Reference

[Controls](docs/controls.md) / [Routing](docs/routing.md) / [Specifications](docs/specifications.md) / [Validation](docs/validation.md) / [Original hardware](AFX-1000.md) / [Roadmap](docs/clone-roadmap.md)

[Mac packages](docs/release.md) / [Reference captures and runtime checks](docs/reference-validation.md) / [Engineering update](docs/engineering-update-2026-10-22.md)

The historical browser prototype is kept in `prototypes/web/`. Its guide is [here](docs/legacy-prototypes.md). The retired Swift prototype is available in Git history.

## Assets and licensing

Original project material is covered by the [AFX-1000 Proprietary Rights Notice](LICENSE), copyright 2026 Axel McKenna, all rights reserved. It covers the project's original software, firmware, legacy prototypes, PCB and mechanical design files, documentation and assets to the extent the owner holds the relevant rights. Reuse, personal builds, manufacture and redistribution require separate written permission, subject to the exceptions in the notice.

Factory drums and the current panel artwork are made by this project. The native and plugin interfaces use a panel generated from [drawing code](tools/assets/generate_panel.mm), with no manufacturer photograph in current builds. Third-party software, footprints and other supplied material retain their own terms. JUCE and optional Link need a compatible licensing route for distribution; the project notice does not override their copyleft obligations. See [source and dependency notices](THIRD_PARTY_NOTICES.md).
