# C48B · Revised pushbutton lands and controller capacitor

**Unpowered engineering review. Hold orders, fabrication, flashing and powered use.** Use **C48B** on both faces of the controller. It replaces the earlier C48 switch footprint and stencil. Keep the C48B plot ZIP, assembly BOM and placements together. The four-way power cable has no wire taps. The same Rubycon 470 µF, 16 V part now solders directly into the back of the controller as P.C26. This makes the entire cable accessible for continuity and insulation tests before fitting it. Keep all four crimps untouched.

[Assembly map](assembly.html) · [Controller PCB](controller/panel.kicad_pcb) · [Schematic](controller/panel.kicad_sch) · [Part list](controller/bom.csv) · [One-unit order](orders.csv) · [Wiring card](wiring.html) · [Adapter and startup](SUPPLY.md) · [Dry bypass test](LOSS.md) · [Checks](checks.json)

![Socket-side C26 orientation and the dry-fit template](polarity.svg)

| Board | Matched design | What changes |
| --- | --- | --- |
| P | C48B controller | The [163 top placements](controller/positions.csv) match C21. The [factory BOM](controller/assembly-bom.csv) specifies the new [switch lands](KEYS.md#switch-lands-and-assembly). C26 adds two holes and five copper segments. |
| A | C47B stereo insert | Same PCB, gain relay network and audio routing. Use the [paired schematic](insert.kicad_sch) with the C48B caption. |
| W | C45B S2 power | Same board. Keep the W.J4 header absent and solder the four tails directly. Keep both PH connectors on W. |
| Firmware and case | C44 profile, C20 tray, C36 slider | Flat-backed keys and revised rotary sockets. Same grip, DSP, panel layout and release lever. No firmware image is included. |

**Do not combine C21 and C48B instructions.** The [previous review](../c47/README.md) uses an inline part. It remains available for comparison. The C48B review ZIP contains one matched set of three projects. Its paired insert schematic sits under `c47/audio/` and the power schematic under `c46/power/` beside the corresponding boards. Use `review/factory-163/` for the C48B plot review. Exclude all owner-installed parts from the factory placement file.

The [estimate](orders.csv) remains **NZ$873.85** for one DIY unit including minimum orders, 15% GST, delivery allowances and a paid spool with free printer use. The existing five-piece capacitor purchase covers C26. The panel outline, fabrication allowance and factory placement count are unchanged. No labour saving is credited. Refresh supplier prices, shipping and assembly charges before committing. Loose switch samples, tools, labour, professional inspection and rework are extra.

**Optional indoor build.** The [C48B home option](../c48h/README.md) saves NZ$53.71 with a 0–70 °C timer at W.U5. Its NZ$820.14 estimate retains all delivery allowances. The [combined NZ order](../c48h/nz/README.md) comes to NZ$792.11 if eligible for free standard delivery at element14. Use its own matched kit and confirm U5 temperatures. This page covers the industrial build.

## Cost since C10

The [C10 basket](../c10/orders.csv) was NZ$637.62. The [current basket](orders.csv) is **NZ$873.85**. Power and freight account for NZ$218.92 of the NZ$236.23 increase. The estimate has held at NZ$873.85 since C46. The C48B switch correction uses the same parts and board area.

| One DIY unit, NZD including GST | C10 | C48B | Change |
| --- | ---: | ---: | ---: |
| Power | 53.64 | 180.63 | +126.99 |
| Delivery allowances | 117.45 | 209.38 | +91.93 |
| Audio and bypass | 73.18 | 103.30 | +30.12 |
| PCB lots and stencil | 87.56 | 74.75 | −12.81 |
| Processor, controls, case, panel assembly and supplies | 305.79 | 305.79 | 0.00 |
| **Total** | **637.62** | **873.85** | **+236.23** |

- **Power.** C10 allowed NZ$24 for the USB input, switch, current limiting, filtering and protection. Those purchases now total NZ$150.99, including monitoring, connectors and minimum lots. The power adapter and boost module still total NZ$29.64. The largest individual addition is [W.U5](https://www.lcsc.com/product-detail/C7451343.html) at NZ$66.27. It sets the startup delay before the power board latches a fault. An earlier NZ$14.20 industrial timer option was unavailable at the recorded price. Recheck its exact grade, stock and delivered cost before considering a substitution.
- **Delivery.** The original NZ$117.45 base allowance remains for other suppliers. Later orders add TI NZ$32.03, Mouser NZ$30 and element14 NZ$29.90. The three Mouser items total NZ$4.97 before freight. If all three additional parcels could be absorbed into the original allowance at unchanged part prices, the total would be NZ$781.92. This is a sensitivity calculation. Replace the four allowances with actual freight and GST once per shipment.
- **Audio and fabrication.** The protected insert and dry bypass now use itemised purchases for relays, power isolation and monitoring. The two-layer insert saves NZ$23.49 against the old four-layer lot. Five power boards and a power stencil add NZ$10.68.

The [cost check](cost-change.csv) recalculates the GST-inclusive extended price of each order row and checks for repeated placements. It uses NZ$1.856944 per US dollar and 15% GST on USD rows. NZD prices already include GST. NZ$363.10 of the new total consists of allowances. NZ$650 is a flexible target. No checkout or stock reservation has been made.

## First prototype

**Ready for a manufacturing quotation and unpowered fit trial.** The remaining checks fall at different stages. No production order has been issued.

| When | What to resolve |
| --- | --- |
| Before ordering the first prototype | Check the sealed adapter on a [separate USB load fixture](SUPPLY.md#before-pcb-orders) and confirm 4.845–5.355 V including ripple and uncertainty. Use the [quotation brief](service.md) and [stencil drawing](foil.svg) with the matched files. Obtain a delivered quote, check the supplier’s actual footprints, substitutions, rotation overlay and CAM review, especially the 326 mm panel, plated slots and W stencil. Use the [small switch fixture](SELECTORS.md) to check travel and contact order on samples, especially S32 and S33. Test [two neighbouring pushbuttons](KEYS.md) for return and contact operation. Check [both rotary caps](ROTARY.md) on a loose potentiometer. Try the printed substitutes below before committing to the enclosure and harness. |
| On receipt, before power | Reconcile all three board markings, dimensions, mask, joints and polarity. Inspect hidden joints. Cross-check the [47 manual references](non-smt.csv), including 23 on P. W.J1 also needs four shell tabs soldered. Test the loose cables, check actual clearances and verify unpowered dry continuity. Resolve any assembly or protection concerns before energising a fixture. |
| On a separately cleared bench prototype | Verify startup, current limiting, heating, hot restart, bypass, both audio channels, noise and the actual mixer limits. Keep the first unit off a live sound system until it passes. These measurements require hardware and cannot be supplied by the plot review. |

The 388 SMT positions cover one set of three boards. The estimate allows two factory-populated controllers. It assumes owner assembly on A and W, including competent reflow and inspection. The extra controller and the four unused bare boards of each smaller design do not make a second complete unit. If outsourcing, replace duplicated allowances with the actual quoted charges. Use the current brief for C48B. Earlier service sheets refer to different board revisions.

## First trial with no electronics

Disconnect both USB leads and confirm discharge. RUN does not isolate the unit. Work with the unpowered printed substitutes. In the ZIP use `review/trial/stl/`, `review/polarity.pdf` and `review/bundle.pdf`. Print A4 at actual size. Check both rulers on the cord card and the 100 mm bar on the polarity card.

1. Use the trial column in [print.csv](print.csv). Reuse C47B trial pieces **except the keycaps, knobs and dials**. Retire earlier C48B versions of these three prints too. Print **keyPlate**, **keyDeck** and two [flat-backed keycaps](KEYS.md) for the 13 mm trial. Print one of each [revised rotary cap](ROTARY.md) for a separate loose-part trial. Add **switchPlate** and **switchDeck** for the [unpowered slide trial](SELECTORS.md) with the three slide caps and one dry cap. Also print **capFit**, a disposable Ø9.52 × 13.5 mm cylinder. Print it flat on one end, check the actual diameter and height, and remove any brim. The complete plan uses approximately 743 g solid PLA or 891 g with a 20% allowance. Check the slicer including supports and purge.
2. For the common chassis use [sections 1 and 2 of the previous fit guide](../c47/mechanical/README.md#1--try-the-small-parts) with the C48B print list. Use `review/trial/trial.svg` and `registration.pdf` to locate the four dummy boards. Use [the four rear RCA paths](../c47/mechanical/leads.svg) unchanged. Ignore all older J4 routing, capacitor pocket and splice instructions.
3. Put trialPL **socket side up**, rear away. Match the four J4 holes to the lower view on the polarity card. Temporarily tape capFit to the plate. Its centre is 13.09 mm right and 5.36 mm rearward from the middle of the J4 row in this view. Fit plugPJ4 flush with the wider pin 1 mouth on the left and facing out. Measure the gap between the two gauges. The view reverses when you put the lid on the tray.
4. Use the plug gauges under the lid for P.J2, J4, J5 and J6 and on top of W for J3 and J24. Match each wider mouth to the plate's pin 1 recess. Keep W.J24 cavity 2 empty. Route all six cables with dummy cord. Keep power away from the audio bundle. Remove all gauges before any real assembly.

![Top view of the C48B cable trial at two lid heights](bundle.svg)

The [wire schedule](../c33/wires.csv) still specifies four 170 mm 22 AWG J4 leads. **Use staggered marks on soft cord only. Leave real wire uncut.** The marks below allow for 10 mm at the plug and 4.1 mm at the board and solder tail. Mark the free spans between the plug exit and upper face of W. Leave extra cord beyond the marks. Do not let it slip into the measured length.

| J4 pin | Function | Free cord span | Trial length including ends |
| --- | --- | ---: | ---: |
| 1 | Seed supply | 155.9 mm | 170 mm |
| 2 | Seed return | 146.9 mm | 161 mm |
| 3 | Display supply | 137.9 mm | 152 mm |
| 4 | Display return | 128.9 mm | 143 mm |

Look down through the closed lid with the rear away. Start toward you, 30° right at W and 30° left at P. Allow 5 mm straight up from W, 2 mm down from the plug and a 6 mm centreline radius. Hold the lid parallel and support it independently. Raise it slowly to **at most 30 mm** and stop at any tension. Reject the route if you cannot unplug J4 by its housing at that height. Check closure without screws, reopen and inspect for witness marks. Repeat with the actual insulation diameter, crimp stiffness and restraints before approving any harness change.

In this routing pattern equal lengths cross. The 9 mm step passes the [31 sampled positions](bundle.csv) with at least 0.239 mm between 1.9 mm insulation surfaces after arc approximation error. At every height the model checks each pair at nine combinations of −0.5, 0 and +0.5 mm length offsets. The CSV reports virtual corner positions before rounding. The calculation excludes wire stiffness, continuous motion, complete routing of the other five cables and real finger access.

## Assembly checks for a separately cleared prototype

- Identify the C48B silk on both faces. Inspect the SMT work and masked touch electrodes before adding owner parts. Confirm C26 is **16ZLH470MEFC8X11.5** with 3.5 mm lead pitch. Check actual leads, 0.8 mm finished holes, body ≤Ø8.5 × 13 mm and total fitted projection ≤13.5 mm. No drilling or forcing. Check capacitance at 120 Hz under the manufacturer's conditions, 376–564 µF, and leakage on an approved fixture.
- Dry-fit C26 with J4 and the display tails. From the socket side, the marked positive lead enters the rounded square pad. The negative stripe faces the round pad. Verify positive to J4.3 and negative to J4.4 by pad number. Inspect polarity before soldering from the control side. Leave the vent clear and check the display tail clearance and the mated latch. Keep the capacitor off the harness.
- Use [the loose-wire record](harness.html) and [wiring card](wiring.html) before attaching the tails to W. Test all four conductors independently, including both returns. Keep each J4 conductor at or below 34.2 mΩ including uncertainty through a matching header. The loose isolation tests apply only to a disconnected cable. Inspect connections and repeat the fit trial with the actual harness.
- Use [manual operations](non-smt.csv) and the [C47B relay probe map](../c47/probes.svg) for the unchanged stereo and power work. Preserve the [C47B bench requirements](../c47/README.md) for bank resistance, pickup, fault response, temperature, mixer limits, noise, ripple and audio. The offline checks cover records only. Use the [insert loss guide](LOSS.md) and [pad map](loss.svg) for the paired contact and audio traces. The ZIP includes both checkers and the A4 map in `review/loss.pdf`.

## What the calculations establish

KiCad 9 reports zero ERC, DRC, unconnected or schematic parity findings. The comparison checks all 9,023 existing tracks and vias and all inherited pads. Only the 116 pushbutton lands change. The verifier also compares the copper, mask, paste and placement geometry with the Kinghelm drawing. The two 1.2 mm wide branches connect C26 directly to J4.3 and J4.4 with no new vias. Ground fills were regenerated. The [inspection](../c48_inspect.py) leaves 1.73 mm to the modelled plug and 2.45 mm to the nearest other rear land at DS1 after allowing 0.5 mm radial offset of the largest capacitor body. The C48B schematic sheet also includes the previously clipped DS3.

The [two-grid copper model](copper.json) estimates 9.85–9.86 mΩ around the J4 to C26 copper loop. It excludes capacitor ESR, inductance and contact impedance. With C26 open at steady state and the four specified 170 mm leads, [4,608 supply cases](current.csv) and [60 relay trials](hot.csv) pass the existing DC checks. Lowest calculated K1 and K3 pickup margins are 140.7 and 222.6 mV. The largest [display-related ground shift](display.csv) is 1.663 mV versus 1.682 mV previously. The difference is too small to establish an audible improvement.

A second [4,608-case run](staggered/current.csv) and [60 pickup trials](staggered/hot.csv) use the four proposed trial lengths separately. At 20 mΩ per mated contact, the conductor budgets are 34.20, 33.66, 33.12 and 32.58 mΩ. With both relays engaged the largest calculated J5 return changes from 148.7 to 145.1 mA. The largest [display shift](staggered/display.csv) changes from 1.663 to 1.631 mV. K1 and K3 retain 140.9 and 222.7 mV minimum pickup margins. Neither run verifies the crimp resistances, audio noise or real relay travel.

The [adapter review](SUPPLY.md) checks 1,120 supply cases and 24 ramp combinations. At 4.845 V the model predicts 1.892 A for recovery with the display lit. If both converter branches reach their current limits together with the display lit, demand can reach 2.413 A against an estimated 2.252 A breaker floor. Verify sequencing through partial power loss, including shutdown and restart, before release.

The [display power review](POWER.md) compares J4 contact current and LED rail ripple, then estimates charging and decay times. At 71 BPM the reference model reduces the first harmonic through J4 from 73.46 to 36.22 mA RMS. In some other cases the supply lead carries more ripple. Use the [comparison sheet](power.svg) or `review/power.pdf` in the ZIP. Confirm inrush, rail decay after unplugging, connector current, display transitions and silent-input noise on both channels. Recalculate with measured cable resistances if the staggered trial is adopted. Confirm dry bypass within 5 ms under faults, the 5 mV silent-output limit, relay temperatures, mixer headroom and stereo transfer before release. No hardware measurements are claimed.

## Rebuild

Use the repository checkout with the [C47B toolchain](../c47/README.md#rebuild-the-review) and KiCad 9 standard capacitor footprints. From the model directory with the repository root on PYTHONPATH, choose new output paths.

```sh
python3 verify_c48.py --review /tmp/afx-c48 --mesh --archive /tmp/AFX-1000C-C48B-REVIEW.zip
```

The verifier rebuilds the panel in a temporary directory and compares the source, coordinates, plots, paste, drills, trial models and calculated results. Run `sha256sum -c SHA256SUMS` inside the extracted review ZIP before copying blank records.
