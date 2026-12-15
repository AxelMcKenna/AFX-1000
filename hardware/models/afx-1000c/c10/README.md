# AFX-1000C · C10 removable controller

**[Render gallery](GALLERY.md)** · [Assembly guide](ASSEMBLY.md) · [KiCad panel](controller/panel.kicad_pro) · [Insert](../c08/audio/insert.kicad_pro) · [Four plugs](loom.csv) · [Order lots](orders.csv) · [Cost sensitivity](cost-check.json)

![C10 layout with the continuous swing release](mechanical/assembly.svg)

**Prototype for fit and quote review.** The controller is routed. Neither a physical trial nor a delivered quote exists yet. Hold fabrication, flashing and power-up pending review. C09 and the original AFX-1000 remain separate.

## What gets easier

The [C09 cut list](../c09/cuts.csv) had 264 connections and 25.893 m of point wiring. C10 puts the switches, meter lamps, touch electrodes, Hall sensor, scanner, display driver, pot filters and processor socket on one 326 × 149 mm two-layer PCB. It also aligns the two lid halves. The only electrical connections to lift off the lid are **four differently sized XH plugs with 17 conductors**. The free ends are terminated once in the base. Disconnect the optional service cable first.

The assembly house fits the fine-pitch chips, passives, 72 lamps and 29 push switches. The builder fits 10 pots, four slides, three digits, two socket rows and four headers. There are 153 through-hole joints on the panel and another 40 on the Seed if supplied without headers. Flanges retain the button caps and switch extensions. There is no individual cap gluing, LED mounting, hand-cut foil or separate angle sensor bridge. A damaged surface switch now needs board repair.

The [C08 insert](../c08/README.md) and [protected power wiring](base.csv) still require electronics assembly skills. A tested base supplied as a module would be easier for a beginner. That service is outside this DIY cost.

![Socket side and cable guide](underside.svg)

## One complete unit in New Zealand

| Full paid lots | NZ$ incl. GST |
| --- | ---: |
| Seed3 and C08 insert parts | 147.90 |
| Protected supply and filtering | 53.64 |
| Two PCB lots, five of each | 87.56 |
| Top-side components for two panels | 40.26 |
| Factory assembly, inspection and loading allowance | 70.06 |
| Controls, magnet, case, hardware and full spool | 62.98 |
| Interconnects, sockets and consumables | 57.77 |
| Combined freight allowance | 117.45 |
| **Estimated delivered cost** | **637.62** |

This leaves **NZ$12.38**. C09 included NZ$85.42 of general contingency. C10 spends that headroom on assembly and has no equivalent reserve. Restoring it brings the estimate to NZ$723.04. There is a US$2 allowance for part attrition and loading. No credit is taken for unused boards. Printer access is free. With supplied filament the estimate is NZ$613.63. Labour, tools, failed boards and respins are excluded.

The [order model](../c10_costs.py) carries over the applicable [C09 purchases](../c09/orders.csv). USD items including delivery use NZ$1.856944 per US dollar and 15% GST. NZD inputs already include GST. NZ$352.28 is based on allowances. A 10% increase in those costs puts the build at NZ$672.85. A 10% currency move alone puts it at NZ$681.50.

**Quote the panel first.** The target assumes US$25 for five bare panels and US$55 combined freight for all suppliers. Holding all other rows fixed, the five-board lot must stay below about US$30.80, or combined freight below NZ$129.83. These limits share the same margin. Replace the affected rows together if the vendor bundles parts, shipping or taxes. Check split-order fees, minimum quantities, GST collection and available stock before buying.

The [sourcing snapshot](controller/sourcing.csv) uses the 13 December 2026 [JLC parts catalogue mirror](https://yaqwsx.github.io/jlcparts/) with catalogue identifiers, quantities available at capture and first-tier USD prices. Only ten LP5866 drivers appeared in this snapshot. Reconfirm all four extended parts, the preferred shift register, handling charges and rotation preview. The estimate uses the [economy capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) and [fee schedule](https://jlcpcb.com/help/article/pcb-assembly-price) for one design, two top-side assemblies, 1,130 joints, four feeder charges and four QFN inspections. The PCB area is about 486 cm² before notches. Any process change needs a new price.

## Controls and sound

C10 keeps the 334 × 157 mm classic outline, all C09 controls, ten scene effects, 96 light channels, continuous spring return, cardless banks and the same 48 kHz signal path. Use the [C09 firmware profile](../c09/README.md) and [control behaviour](../c09/QUALITY.md). Do not use C09 wiring or case files. As on C09, there is no card-based sample or preset import. No new firmware feature cuts or converter substitutions were made.

The processor analogue and digital ground pins share panel ground. The display and Seed have distinct 5 V feeds and return wires at J4. Grounds are common on the panel. The insert, watchdog and independent bypass pole stay in the circuit. The four [J5 audio routes](controller/layout.json) measure 6.88–20.08 mm on the panel, excluding the cable. SCLK totals 368.32 mm across all branches with 20 vias. The new two-layer board also carries long multiplexed display and logic traces. Unchanged DSP and insert designs cannot establish equal noise or latency on a new layout.

### Before ordering

- Review the [factory BOM](controller/assembly-bom.csv), [positions](controller/positions.csv) and [full parts list](controller/bom.csv) against real drawings. The CPL uses the lower-left bounding corner (4, 153 mm in KiCad). Plot with the same auxiliary origin and confirm U1, U15, U16, LED cathodes and resistor packs in the manufacturer's preview. Check minimum 0.16 mm clearance, 0.16 mm signal traces, 0.30 mm drills, slots, board edge handling and 1.6 mm FR4. Keep the eight electrodes free of paste, mask openings and conductive artwork.
- Check the Seed3 socket orientation, pot shaft and mounting tabs, all three slide patterns and the digit pin order. The local RK09K footprint derives from the [KiCad 9 Alps footprint](https://gitlab.com/kicad/libraries/kicad-footprints/-/tree/9.0/Potentiometer_THT.pretty) with separately numbered mechanical tabs under the [KiCad library licence](https://www.kicad.org/libraries/license/). Check the [MPR121](https://www.nxp.com/docs/en/data-sheet/MPR121.pdf) package and [AS5600](https://ams-osram.com/products/sensors/position-sensors/ams-as5600-position-sensor) magnet alignment against the parts supplied.
- Print the [coupon](mechanical/fit.svg). Board top is 31 mm, underside 29.4 mm, lid underside 38.6 mm and deck 41 mm. Nominal key flange clearance is just 0.25 mm. Check warp, print shrinkage, movement, available stroke and cap retention. A flush magnet at 34.3 mm above the floor over a 1.75 mm sensor gives about 1.55 mm gap before tolerances. Check both stops and the keeper bond. Check the touch recess for finger access and the lamp tunnels off-axis. Dry-fit all jack bodies, low-voltage modules, posts, solder tails and cable bends with real parts.
- Review decoupling and return paths around the driver and touch IC, supply drop and current limits. Check the [power design](../c08/README.md) and hardware fault path independently. The supply protection and filter assembly remain a build specification, without a validated plug-in carrier.

### Prototype acceptance

After review and safe bring-up, compare matched-gain loopback against the same insert with the display off, then all lights switching and the boost loaded. Check both input ranges for clipping, frequency response, noise, THD+N, channel separation, level match and latency. Scope SPI timing at the last register and the I²C rise times. Check every key and chord, sentinel 0x5A, all lamps, eight touch zones and the AS5600 status and endpoint calibration. Test dry bypass, watchdog timeout, loss of power and restart with speakers disconnected before listening. Any new whine, clicks, false touches, sticking keys or missed samples is a failed trial.

## Reproduce

The KiCad PCB is the layout master. Run from `hardware/models/afx-1000c` with the repository root on PYTHONPATH. Use KiCad 9 with standard libraries, a C++20 compiler and OpenSCAD. Re-export after editing the board.

```sh
python3 c10_controller.py
python3 c10_costs.py
/usr/bin/python3 c10_export.py
python3 c10_face.py
python3 c10_guide.py
python3 verify_c10.py
mkdir -p /tmp/c10-print
for part in baseL baseR lidL lidR splice keycap knob dial lever keeper slide dry fit
do
    openscad -D "part=\"$part\"" -o "/tmp/c10-print/$part.stl" c10/mechanical/chassis.scad
done
python3 c10/mechanical/measure.py /tmp/c10-print
# Optional print sheet with Inkscape and PyMuPDF
python3 c10/mechanical/sheet.py /tmp/c10-print/C10-A3.pdf
```

The verifier runs native ERC, DRC and schematic parity for both boards. It compares the exported electrical nets to the controller and insert contracts, checks the firmware matrix, physical positions, loom and order totals. All 18 existing full-engine host tests passed. The 13 printable mesh types closed and totalled 547.8 g at solid PLA density including the optional coupon. No physical fit or acoustic results are implied.
