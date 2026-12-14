# C11 · Component drawing review

**14 December 2026 · Prototype order on hold**

[Decision and trial results](README.md) · [Original order lots](../orders.csv) · [Wiring](../harness.csv)

These are drawing and connectivity checks. The actual parts, manufacturer-approved placement rotations and substitutions still require confirmation. A family drawing covers the listed functions and dimensions only. Pin numbers are board pad numbers unless indicated. All dimensions are in mm.

## Controller P

| Part and reference | Engineering check |
| --- | --- |
| [Seed3](https://daisy.nyc3.cdn.digitaloceanspaces.com/products/seed3/Daisy_Seed3_datasheet.pdf) A1 | 2 × 20 on 2.54 pitch, row separation 15.24 and end span 48.26. Mirrored underneath. Pin 39 receives VIN, 40 and 20 ground, D9 on 10 reads Q0, D14 on 15 controls SEND. Check headers and physical USB orientation on the exact 65 MB module. |
| [LP5866RKPR](https://www.ti.com/lit/ds/symlink/lp5866.pdf) U1 | VQFN40, pitch 0.4, center ground 3.5 square and AGND 31. SW0–5 on 10–15, VLED 16, VCAP 32, VIO 39, VCC 40. Actual 0.85 × 0.20 perimeter lands differ from TI's 0.60 × 0.20 example. Four 1.41 square paste windows yield about 65% center coverage versus TI's 74% example. Confirm paste and thermal return. The VCAP and VIO capacitors are 4.84 and 9.37 mm away even in a straight line. Move them closer and review current loops. |
| [MPR121QR2](https://www.nxp.com/docs/en/package-information/98ASA00021D.pdf) U15 | **Change footprint.** 3 × 3 QFN, 0.4 pitch, 20 contacts. No solderable pad 21 is shown. Retain pins 2/3 for SCL/SDA, 6 for VSS, 7 for 75 kΩ REXT and 8–15 for E0–E7. Confirm exact available package and touch response under the film. |
| [AS5600](https://www.lcsc.com/product-detail/C499458.html) U16 | SOIC8, pins 1 and 2 tied to 3.3 V, pin 4 and DIR 8 grounded, SDA/SCL 6/7. PGO has internal pull-up. Check magnet centering and AGC with the real lever. |
| [74HC165D](https://www.lcsc.com/product-detail/C5613.html) U2–6, [4D03](https://www.lcsc.com/product-detail/C1980.html) U7–14 | SO16 shift register pitch 1.27, Q7 on 9, serial input 10. Packs use opposite pairs at 0.8 pitch. Verify chain order and the idle signature on the end device. Scope the long shared clock and select lines under full LED traffic. |
| [Kinghelm switches](https://www.lcsc.com/product-detail/C2837531.html) S1–29, [KT-0805Y](https://www.lcsc.com/product-detail/C2296.html) indicators | Common horizontal switch pairs, centers 8 × 4.5. PCB uses wider 2 × 1 lands than the manufacturer's 1 × 1 example. Check paste and the exact 5 mm height. LED pad 1 is on the sink side. Confirm the supplier cathode mark on all 72 placements. |
| [SS12D07VG4](https://www.lcsc.com/product-detail/C2939726.html) S30–31, [MSS22D18G2](https://www.lcsc.com/product-detail/C431542.html) S32, [SS13D07VG4](https://www.lcsc.com/product-detail/C2681578.html) S33 | S30/31 terminals 2 pitch and anchors 8.3 apart. S32 two rows at 3.4 and pins at 2.5, common terminals 2 and 5. Test both isolated poles and the 3.3 V manual loop. S33 has successive spacings 4, 2, 2 and anchors 12.4 apart. Correct common contact and confirm both endpoints. |
| [RK09K1130AAU](https://www.lcsc.com/product-detail/C202373.html) P1–10 | Pins spaced 2.5, wiper 2, anchor line offset 7. Drawing shows rectangular 1.8 × 2.1 openings. Rounded slots remove corners. Check snap retention, D-flat depth and knob index at electrical midpoint before choosing a cutter. |
| [SM410561N](https://www.lcsc.com/product-detail/C141368.html) DS1–3 | Common anodes 3/8, DP 5, A–G on 7, 6, 4, 2, 1, 9, 10. Pitch 2.54 with 15.24 between rows. Confirm 8 mm body height and maximum outline under final skin. |

## Stereo insert A

| Part and reference | Engineering check |
| --- | --- |
| [G5V-2](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) K1, [G6K-2F-Y](https://components.omron.com/sites/default/files/datasheet_pdf/K106-E1.pdf) K2/3 | **Correct K1 drill.** Bottom-view diagram, unpolarized coil 1/16. K2/3 use the Y top-view layout, rows 7 apart, 3.2 / 2.2 / 2.2 intervals. Coil positive 1 and negative 8. Verify physical orientation marks and dry continuity before wiring. |
| [TPS3435AFACADDFRQ1](https://www.ti.com/lit/ds/symlink/tps3435-q1.pdf) U21, [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) U25–27, U32–33 | U21 configuration A uses DDF8 at 0.65 pitch, MR 1, CWD 2, CRST 3, SET0 5 low, WDI 6 and open-drain WDO 7. Preserve exact suffix. Supervisors use DBV6 with RESET 1, MR 3, CT 4 and SENSE 5. Verify G01/G25/G33 ordering and loaded timing. |
| [74LVC2G08DP](https://www.lcsc.com/product-detail/C406037.html) U22, [74LVC1G08GV](https://www.lcsc.com/product-detail/C282347.html) U23, [74LVC74APW](https://www.lcsc.com/product-detail/C6100.html) U24, [74HCT14D](https://www.lcsc.com/product-detail/C5967.html) U35 | Respectively TSSOP8, SOT23-5, TSSOP14 and SO14. U22 outputs 7/3, U23 output 4, U24 clocks 3/11 and clears 1/13, U35 gates 1–2 then 3–4. Keep HCT thresholds at 5 V for 3.3 V logic. Verify partial-power behavior. |
| [TLV9062](https://www.ti.com/lit/ds/symlink/tlv9062.pdf) U28, [OPA1656](https://www.ti.com/lit/ds/symlink/opa1656.pdf) U29 | Dual SO8, outputs 1/7, positive supply 8, return 4. Check U28 is on 5 V and U29 on A24. Preserve input/output electrolytic orientation and 0.1% ratio parts. |
| [DMN3023L](https://www.diodes.com/assets/Datasheets/DMN3023L.pdf) Q1/2, [BAT54WS](https://www.diodes.com/assets/Datasheets/BAT54WS.pdf) D410–413, [SS16 example](https://www.vishay.com/docs/88746/ss12.pdf) D2/24 | SOT23 G/S/D on 1/2/3. Check SOD323 and SMA cathode stripes against pad 1. D24 cathode faces A24. Freeze exact SS16, A.F1 resettable fuse and D1 clamp characteristics. Confirm coil kick at Q1 and dropout under power loss. |
| [47 µF](https://www.lcsc.com/product-detail/C88836.html), [100 µF](https://www.lcsc.com/product-detail/C112509.html), [10 µF](https://www.lcsc.com/product-detail/C216293.html) | Check 6.3 mm / 2.5 pitch and 5 mm / 2 pitch can families. Resolve C500's generic Panasonic source versus the Aishi order, and specify C502 leakage and height. C11's export corrects the legacy J_BP2 text to D14. Verify against the cable map. |

## Power W and external connections

| Part and reference | Engineering check |
| --- | --- |
| [USB4125-GF-A](https://gct.co/files/drawings/usb4125.pdf) J1, [JS202011AQN](https://www.ckswitches.com/media/1422/js.pdf) SW1 | GCT CC centers 1.00 apart, VBUS 3.04, GND 5.50, shield rows 8.64 × 3.80. Default 1.0 mm stakes do not protrude through 1.6 mm laminate. Qualify solder fill or check the 1.9 mm option. SW1 matches the 2.5 × 3.3 grid, 0.9 holes and 2 mm travel. It only controls enable. Verify both detents and plug reach. |
| [467](https://www.lcsc.com/product-detail/C187609.html) F1, [AO4409](https://www.aosmd.com/sites/default/files/res/datasheets/AO4409.pdf) Q1 | **Resolve fuse mismatch and clearing behavior.** The [466 candidate](https://www.lcsc.com/product-detail/C187599.html) needs different lands. SO8 source 1–3 goes to PROTECTED, gate 4 to ground, drains 5–8 to FUSED. Verify reverse polarity and service VBUS isolation separately. |
| [TPS22975DSGR](https://www.ti.com/lit/ds/symlink/tps22975.pdf) U1 | 2 × 2 WSON, pitch 0.50, exposed pad 0.9 × 1.6 grounded. Layout lands 0.725 × 0.25 versus TI 0.5 × 0.25 example. Check stencil coverage, hidden joint inspection, BIAS 4 and CT 6 voltage rating. |
| [TPS2553DBVR](https://www.ti.com/lit/ds/symlink/tps2553.pdf) U2, [SN74HC132DR](https://www.ti.com/lit/ds/symlink/sn74hc132.pdf) U3 | SOT23-6 active-high enable 3, FAULT 4, ILIM 5. SO14 NAND outputs 3/6/8/11. Recheck the full fault sequence including power-off, threshold leakage and retries. A different TPS2553 suffix can change behavior. |
| [Pololu 5588](https://www.pololu.com/product/5588) W.A1 | Component face up, body projects left. Top to bottom VIN, GND, VOUT at 2.54 spacing. Choose exact 47 µF and 220 µF cans to meet the W board diameters, pitches and height limits. Specify R6/R7 pulse curves. |
| [JST XH](https://www.jst.com/wp-content/uploads/2021/01/eXH.pdf), [JST PH](https://www.lcsc.com/product-detail/C131337.html), [AV-5](https://www.lcsc.com/product-detail/C18080.html) | Verify XH 2.5 pitch and PH 2.0. XH two-way recommendation 1.00 ±0.05, three or more 0.90 +0.10/−0.00, PH 0.70 +0.10/−0.00. Nominal 0.95 and 0.75 holes need finished-bore control. Confirm wire gauge, crimp ratings, keyed housing views and shield isolation. W.J24 uses cavities 1 and 3. |

## Limits of this review

The exact manufacturer codes for generic passives, protection parts, mating hardware and several consumables remain open. Vendor substitution, feeder zero, lead finish, solder wetting, current capacity and loaded fit require further evidence. The trial scripts inspect the most consequential geometry and nets. They do not compare every pad to a supplier CAD model.
