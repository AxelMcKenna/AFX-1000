# AFX-1000C C11 · Pre-fabrication audit

**14 December 2026 · HOLD all three PCB orders**

Reviewed [bd704bbb](https://github.com/AxelMcKenna/AFX-1000/commit/bd704bbb9a4c08757aaedefcc9c684492a93dcef) and the matching C11 review archive. P is the C10 panel, A the C08 insert and W the C11 power board. The current files can be used for mechanical trials. They need corrections before a prototype order.

## Five issues to resolve before ordering

| Priority | Evidence | Required change |
| --- | --- | --- |
| 1 · P.S33 release selector | The [Shouhan contact drawing, page 4](https://datasheet.lcsc.com/datasheet/pdf/39fcef34462917ff9922c33e708581d0.pdf) shows the long middle contact as common. Pin 1 goes to ground and 2 to K30 on this PCB. In the right position both pulled-up inputs stay high. | Verify 2–1, 2–3, 2–4 on a loose part. If confirmed, swap nets on 1 and 2, leave 3 open and 4 at K31. Update the schematic, copper and test expectation together. |
| 2 · P.U15 touch IC | [MPR121QR2](https://www.nxp.com/docs/en/data-sheet/MPR121.pdf) uses [case 2059, SOT1675-1](https://www.nxp.com/docs/en/package-information/98ASA00021D.pdf). The drawing has 20 perimeter terminals and no center termination. The layout adds a 1.65 mm square grounded pad 21 and four 0.67 mm paste squares. The exported F.Paste file confirms all four. | Use a 20-terminal package with no center solder deposit. Remove the fictitious terminal from the contract, keep real VSS pin 6 grounded and inspect the new stencil. Solder trapped under the package can lift it. |
| 3 · W.F1 input fuse | The specified [467 series, pages 1 and 3](https://datasheet.lcsc.com/datasheet/pdf/ab30cba552012623c1fb03775c92a8dc.pdf) is 0603. The board has 1206 lands with a 1.55 mm gap. A centered 1.60 mm body overlaps by only 0.025 mm per end. At minimum body length it cannot span the gap. | Select the exact fuse with the protection design. A [466 series 046602.5NRHF](https://datasheet.lcsc.com/datasheet/pdf/f9d1e619648bc30dba3bcfa2e5e44d0c.pdf) fits the area using revised lands. Its trip curve still leaves a fault-protection issue. |
| 4 · A.K1 bypass relay | All eight holes are 0.70 mm. [Omron G5V-2, page 4](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) calls for 1.0 mm. The nominal contact section is 0.5 × 0.3 mm. At 0.62 mm finished bore, the radial margin over that diagonal is only 0.018 mm, before location error. | Use 1.0 mm finished holes and 1.50 mm or larger lands on the correct grid. Verify with the actual part. Do not drill out a plated board. |
| 5 · P switch and pot anchors | Six 0.95 × 1.8 mm unplated slots are below the 1.0 mm minimum. Twenty plated 2.1 × 1.8 mm slots have a 1.17 ratio against the fabricator's recommended 2.0. | Enlarge the six switch slots and confirm routing in the profile preview. Ask about an exception for the short pot slots or qualify a revised anchor on a coupon. [All slot locations](slots.csv). |

The same P and A masters are used in earlier builds. The fuse finding concerns W only. No revised manufacturing plots were issued.

## Why the existing tests passed

KiCad 9.0.2 and the existing C11 verifier passed on the original boards. Their net checks compare against the project schematic and firmware mappings. The original controller test explicitly expects S33 pins 1, 2 and 4 to be GND, K30 and K31. It cannot independently validate the switch's internal contacts. The [scan input check](screen.json) traces K30 and K31 to U5 pins 12 and 11 and their U14 pull-ups.

| Setting | Drawing interpreted as | K30 / K31 now | With pins 1 and 2 exchanged |
| --- | --- | --- | --- |
| SPIN | 2–1 | low / high | low / high |
| ECHO | 2–3 | high / high | high / high |
| VINYL | 2–4 | high / high | high / low |

The firmware reads active-low endpoints on bits 30 and 31. Two identical readings cannot be distinguished by software. Confirm detent order from the actuator side. The drawing is not a physical continuity measurement.

## Scratch layout checks

[Trial results](trials.json) cover local geometry changes only. Each copy was filled and run through KiCad DRC and schematic parity. There were **zero electrical errors, open connections or parity differences**. The only warnings were the 15 deliberately modified footprints differing from the source libraries. The trial did not change the selector, touch circuit, fuse value or power protection.

| Test in disposable copies | Result |
| --- | --- |
| P · 1.10 × 2.00 mm switch slots and 3.60 × 1.80 mm pot slots | Nearest plated hole to unrelated track 0.420 mm. The long pot slot leaves a 0.20 mm end ring and may loosen the snap fit. Prefer a vendor-approved short slot or a tested coupon. |
| A · eight K1 holes at 1.00 mm in 1.50 mm lands | Nearest plated hole to unrelated track 0.450 mm. Preserve NC dry path on 4–6 and 13–11. |
| W · 466 reflow example, 1.14 × 2.03 mm lands at 2.67 mm centers | Fits without rerouting. Retest the fuse under load, inrush and sustained faults after selecting the final circuit. |

## Factory capability check

Compared with JLCPCB's published [PCB rules](https://jlcpcb.com/capabilities/pcb-capabilities) and [assembly rules](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) for FR-4, 1.6 mm nominal, 1 oz external copper. These are planning limits. A factory CAM review and placement preview remain open. No private files were uploaded.

| Measured on the original boards | Panel | Insert | Power |
| --- | ---: | ---: | ---: |
| Board size in mm | 326 × 149 | 100 × 100 | 94 × 58 |
| Layers | 2 | 4 | 2 |
| Narrowest track in mm | 0.160 | 0.200 | 0.210 |
| Minimum via drill / radial ring in mm | 0.30 / 0.15 | 0.30 / 0.15 | 0.30 / 0.175 |
| Minimum plated component ring in mm | 0.275 | 0.350 | 0.225 |
| Minimum plated hole to unrelated trace in mm | 0.490 | 0.565 | 0.634 |
| Plated / unplated slots | 20 / 6 | 0 / 0 | 4 / 0 |

- These track widths clear a conservative 0.10 mm floor. Hole-to-track separation exceeds 0.28 mm. The 0.225 mm PH ring on W exceeds the 0.18 mm absolute two-layer limit but falls below the 0.25 mm recommendation. Keep the USB shield slots at 0.60 × 1.20 mm and confirm the finished tolerances with the factory.
- Quote the controller as **one board per piece**, five bare with two of those populated on top. The outline fits Economy's 470 × 500 mm single-board envelope. A 250 × 250 mm multi-board panel would not fit. Confirm support during reflow, warp, tooling strips, and internal corner radii.
- The 163 top placements and rotations agree with the native board. U1 and U15 sit at the Economy pitch limit of 0.40 mm. Their 60 perimeter lands are 0.20 mm wide. The general fabrication page lists a 0.25 × 0.25 mm minimum SMD pad. Get explicit acceptance of these longer narrow lands and the mask web. Widening them without checking bridging could reduce yield.
- Check actual LED cathodes, IC pin 1, resistor packs and switch orientations in the placement preview. Keep E1–E8 masked with no paste. Check drill, mask, paste and copper overlays again after changes. The previous alignment check still describes the old artwork.

## Power, faults and thermal behavior

**The current design does not establish safe isolation of a sustained fault.** Review the following before committing the board area. Bench verification belongs on a current-limited fixture with dummy loads.

1. The sealed 5.1 V / 3 A source rating is only 120% of a 2.5 A fuse. Both candidate fuse families specify opening within 5 s at 200% and 0.2 s at 300% at 25 °C. Neither establishes a clearing time at 120%. The source rating alone also does not specify short-circuit behavior. [TPS22975](https://www.ti.com/lit/ds/symlink/tps22975.pdf) controls rise and has thermal shutdown. U2 limits the boost branch only. Specify whole-bus current limiting with a defined shutdown or prove adapter, wiring and downstream fault coordination. Include a short at each output pair.
2. At the modeled 1.669 A, the path from 5.1 V nominal to 4.75 V has 0.35 V total margin. That is 0.210 Ω equivalent including cable, connector, fuse, MOSFET, switch, PCB and returns. Verify each loaded branch and the insert after its resettable fuse. The 466 candidate's nominal cold resistance is 23 mΩ. At 25 °C its 75% continuous-current guideline gives 1.875 A before additional temperature derating.
3. With 49.9 kΩ, [TPS2553 DBV](https://www.ti.com/lit/ds/symlink/tps2553.pdf) lists 475–565 mA across temperature at that resistance. Include resistor tolerance in the final design. Estimated normal loss is 3.9 mW at 169 mA and 135 mΩ. A direct short on BOOST5 can initially put 2.88 W in the IC at 5.1 V and 565 mA. TI lists 182.6 °C/W on its test board and thermal restart. A steady short cannot be treated as normal operation. Do not extrapolate steady-state thermal resistance to a transient peak junction temperature.
4. The earlier 840 ms filter estimate omitted the fault output low voltage and input leakage. With 4.75 V, 0.18 V low, 1 µA adverse leakage, +1% R, +10% C, a 20% falling threshold and 11 ms deglitch, the illustrative delay reaches **1.39 s**. [HC132 limits](https://www.ti.com/lit/ds/symlink/sn74hc132.pdf) are specified at particular voltages and test conditions. This sensitivity case is not a guaranteed bound. Test interrupted faults, brownouts and rapid power cycling. Prefer a defined latch-off circuit with startup blanking qualified against the converter.
5. The [Pololu U3V9F24](https://www.pololu.com/product/5588) lacks output short protection. For a short at W.J24 the 220 µF reservoir can initially put about 63 W into R7 at 24.96 V and 9.9 Ω. Its stored energy is up to 82 mJ at +20% capacitance, before continued converter drive. C54 can separately hold up to 18 mJ behind D24. Select exact pulse-rated R6/R7 parts and qualify discharge, repetitive stress and case temperature. A 1 W label is insufficient evidence.
6. At the assumed low converter corner, 20 mA insert load, 0.60 V diode drop and high filter resistances, the line rail screens at 22.011 V. Only 11 mV separates this from the project's 22 V target. An additional 50 mV diode drop would miss it. U26, U32 and U33 estimated release margins are 59, 52 and 223 mV referred to their respective rails or bias nodes. Retain hardware dry bypass and measure loaded ripple, threshold spread, rearm and output transients. The 48 startup simulations omit switching and thermal faults.

## Mechanical integration

The [envelope calculation](screen.py) compares 21 base bodies with 101 opposing lid components and tails, including 18 mm connector envelopes, 4 mm trimmed leads and estimated capacitor heights. It finds at least 5.4 mm separation along one axis for each modeled pair. It also samples 401 lever positions. This check excludes cable bends, solder buildup, board bow, manufacturing variation and some small bodies. It cannot certify a closed assembly.

| Interface | Finding and disposition |
| --- | --- |
| Displays | A maximum 12.85 × 19.25 mm body leaves 0.175 and 0.125 mm per side in a centered 13.2 × 19.5 mm cutout. A 0.15 mm offset can bind. Trial larger openings and check the printed skin and the 15 mm pitch. |
| Buttons and lever | Flange-to-tube and flange-to-boss gaps are 1.325 and 2.045 mm. The keeper has just 0.20 mm to the roof. Check return with real film and adhesive. Verify magnet strength over full travel and confirm the 1.55 mm nominal sensor gap. |
| Service USB | Seed center x 184.62 mm versus window x 162 mm. The 22.62 mm offset requires a routed lead. Mock up a VBUS-blocked plug, strain relief and bend before bonding. Keep power and service USB distinct. |
| Power and RCA | The power board starts 2.7 mm inside the rear datum. Test the actual molded USB-C plug and recessed switch travel. AV-5 barrel diameter 8.4 mm leaves 0.30 mm radial allowance in the 9 mm rear opening. Check all four saddles under plug force and insulate the tails. |
| Fasteners and wire | Verify screw-head clearance from copper and solder joints, M3 engagement, both harness bends, capacitor retention and cable access with the lid lowered. The existing coupon tests keys and lever only. |

## Release sequence

1. Confirm the S33 sample and supplier slot process. Resolve power shutdown and pulse ratings. Freeze exact purchasable parts in the [component review](parts.md).
2. Revise the three affected masters in a new revision. Repeat ERC, DRC, parity, switch truth table, stencil and slot checks, then review the actual factory preview and the revised cost.
3. Obtain a delivered quote for one DIY build. The previous NZ$647.80 estimate includes NZ$356.13 of allowances and only NZ$2.20 margin. It excludes these changes and paid base assembly. No under-NZ$650 price is confirmed.
4. After these items close, order a prototype and follow the [bench plan](../TEST.md). Measured audio, hardware boot, real fault tests and closed-case temperatures remain unknown.

## Reproduction

From hardware/models/afx-1000c with KiCad 9.0.2, project libraries and assertions enabled, run the following. The first script records hashes and the current failure signatures. It intentionally expects this exact revision. The trial uses a temporary directory and outputs data only.

```sh
export PYTHONPATH="$(git rev-parse --show-toplevel)"
python3 verify_c11.py
/usr/bin/python3 c11/audit/screen.py /tmp/c11-check
/usr/bin/python3 c11/audit/trial.py > /tmp/c11-check/trials.json
for file in screen.json slots.csv trials.json
do
    cmp "c11/audit/$file" "/tmp/c11-check/$file" || exit 1
done
```

A separate attempt to apply a blanket 0.28 mm clearance to every hole did not finish on the panel. It also overconstrained unplated mounts on the other boards. The published measurement here uses plated holes against unrelated straight tracks, excluding pours. Native DRC applies the project's rules to copper pours. Factory approval of mask, finished holes and assembly remains open.
