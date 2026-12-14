# AFX-1000C · C12 fabrication corrections

**Ready for unpowered fit tests. Hold all PCB orders.** KiCad passes on all three boards. The physical switch, tab fit, power behaviour, supplier acceptance and delivered price still need verification. No unit has been built or measured.

[Assembly](ASSEMBLY.md) · [Bench plan](TEST.md) · [Checks](checks.json) · [Order lots](orders.csv) · [Cost](cost-check.json) · [Harness](harness.csv) · [Earlier audit](../c11/audit/README.md)

![C12 control layout with the swing release and three display windows](mechanical/assembly.svg)

The front remains 334 × 157 mm. The controls, [48 kHz firmware profile](../c09/firmware/build-check.json), analogue signal path, passive dry bypass and four removable lid connections carry over. The checks compare the original panel and insert pad locations and nets, with exceptions for the two selector pins and the removed touch pad. They do not establish audio performance.

## Boards to review together

| Board | KiCad files | Changes since the audit |
| --- | --- | --- |
| P · panel | [Project](controller/panel.kicad_pro) · [Schematic](controller/panel.kicad_sch) · [PCB](controller/panel.kicad_pcb) · [BOM](controller/bom.csv) | S33 pin 2 is common ground. Pin 1 feeds K30, 3 floats, 4 feeds K31. With the [specified contact sequence](https://datasheet.lcsc.com/datasheet/pdf/39fcef34462917ff9922c33e708581d0.pdf), SPIN, ECHO and VINYL read 01, 11 and 10 in K30/K31 order. U15 uses [20 perimeter contacts](https://www.nxp.com/docs/en/package-information/98ASA00021D.pdf) with VSS at 6. The central copper pad and four central stencil openings are gone. |
| A · insert | [Project](audio/insert.kicad_pro) · [Schematic](audio/insert.kicad_sch) · [PCB](audio/insert.kicad_pcb) · [BOM](audio/bom.csv) | [Omron K1](https://components.omron.com/sites/default/files/datasheet_pdf/K046-E1.pdf) now has eight 1.00 mm holes and 1.50 mm lands. Dry contacts stay on 4–6 and 13–11. The J_BP2 value now identifies D14 for SEND. |
| W · power | [Project](power/power.kicad_pro) · [Schematic](power/power.kicad_sch) · [PCB](power/power.kicad_pcb) · [BOM](power/bom.csv) | New main circuit breaker, clamp, 466 fuse footprint and revised boost fault timing. Connector locations and pinout remain fixed. |

The panel has six 1.10 × 2.00 mm unplated slots and twenty 3.60 × 1.80 mm plated slots. The pot lands are 4.10 × 3.00 mm. Confirm that actual tabs stay centred before soldering. A longer slot can loosen the snap fit. Test a loose S33 first and verify its detent order before approving copper.

Ask the fabricator to confirm finished dimensions, router radii, plated slot end rings, USB shield holes, mask webs, panel support and rotation previews. Get explicit acceptance of **60 lands 0.20 mm wide** on P.U1 and P.U15 against the supplier's [general limits](https://jlcpcb.com/capabilities/pcb-capabilities). Both ICs use 0.40 mm pitch. Review the [assembly limits](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) for a single 326 × 149 mm board per piece. Verify the paste and pin 1 overlays.

## One complete DIY unit

| Assembly option | Factory work per controller | Owner work on the lever sensor | NZD incl. GST and estimated delivery |
| --- | --- | --- | ---: |
| [Owner fit](controller/assembly-bom-owner.csv) · [placement](controller/positions-owner.csv) | 162 parts | Solder one loose SOIC-8 U16 to the panel used | **648.78** |
| [Full panel SMT](controller/assembly-bom.csv) · [placement](controller/positions.csv) | 163 parts | Inspect installed U16 | 657.44 |

Both include PCB minima, two assembled panel tops, one set of loose base parts, sealed adapter, consumables, a whole 1 kg spool and NZ$117.45 delivery allowance. The 162 option avoids one extended feeder and installing a second sensor on the spare panel. Use the matching review folder for the BOM, positions and paste. The native PCB has full paste. The owner variant omits just the eight U16 apertures. U16 is required for the swing lever in both versions.

The owner estimate leaves **NZ$1.22** below target. NZ$369.49 is allowances, including the revised protection parts and loose sensor. A 10% increase in allowances gives NZ$685.73. Free printer access is assumed. If filament is also supplied free, the estimate falls to NZ$624.79. Tools, skilled owner labour including base reflow, failed builds and any extra coupon orders are excluded. Fill a copy of [quote.csv](quote.csv) with supplier evidence and run `python3 quote.py path/to/copy.csv` from this folder. A passing worksheet still requires checking the actual carts.

## Power review

Use only the designated sealed 5.1 V / 3 A adapter. No PD negotiation or overvoltage lockout is configured. Use a verified VBUS-blocked lead for service. The input up to U1 remains live with SW1 off.

- [Littelfuse 046602.5NRHF](https://datasheet.lcsc.com/datasheet/pdf/f9d1e619648bc30dba3bcfa2e5e44d0c.pdf) uses 1.14 × 2.03 mm lands at 2.67 mm centres. The 2.5 A fuse has no guaranteed opening time at 3 A. Check the source and wiring ahead of U1 separately.
- [TPS259474LRPWR](https://www.ti.com/lit/ds/symlink/tps25947.pdf) replaces the main load switch. Use the latch-off L variant. A 1.43 kΩ resistor sets approximately 2.33 A. ITIMER is open for fastest response. Startup uses current limiting. In steady operation an overload should disconnect STAR5. The 8.2 nF DVDT capacitor sets about 21 ms nominal rise. D1 is a B340A-13-F output clamp. Validate startup, trip spread, input ringing, output undershoot, thermal behaviour and reset with the real adapter. A supply collapse may reset the latch. A branch fault below the common threshold may persist.
- The two long lands under U1 are **IN and OUT**. Review the ten-terminal RPW0010A pattern, four corner shapes, split paste on 5 and 6 and 0.10 mm stencil against TI drawing 4225183/A. Use controlled reflow and hidden joint inspection.
- At 1.669 A modelled demand, assuming 45 mΩ for U1, the rest of the 5.1 V path has about 165 mΩ available before the 4.75 V floor. The low-corner line calculation leaves only 11 mV above 22 V. Measure full-load rail voltages and switching noise. The earlier ideal startup simulation does not model this breaker.
- U2 limits the boost input. R10 and C11 now use 150 kΩ and 2.2 µF. The example slow latch delay falls from 1.39 s to 0.733 s including leakage and fault deglitch. At the fast corner, 127 ms is close to the ideal 98 ms reservoir charge time. Check effective capacitance, slow starts, repeated faults and thermal retries. Neither time is a guaranteed limit.
- [CRCW251210R0FKEGHP](https://www.vishay.com/docs/20043/crcwhpe3.pdf) is specified at R6 and R7. The C8 reservoir alone may put 63 W initially and 82 mJ into R7. Verify repetitive pulses, continued converter contribution, actual pad temperature and output fault behaviour. The converter lacks independent output short protection. Review with an electronics engineer before powered testing.

## Fit and verification

Use the [fit instructions](ASSEMBLY.md) first. The [17 printable models](mechanical/print.csv) include five fit pieces. Three 13.6 × 20 mm windows now allow 0.375 mm per side for maximum-size display bodies. Check with the actual skin. The keeper still has just 0.20 mm nominal clearance. The enclosure calculation excludes cable routing and print variation. The [case source](mechanical/chassis.scad) uses the shared C10 locations.

From the repository root with KiCad 9.0.2, its libraries, system pcbnew and Python available, run the following. The routed PCBs are editable masters. Regenerating the schematics does not route them.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
python3 c12_design.py
python3 c12_costs.py
python3 verify_c12.py --review /tmp/c12-review
cmp c12/checks.json /tmp/c12-review/checks.json
python3 c12/bench.py --test
```

Use an empty review directory. The verifier runs ERC, DRC, schematic parity, XML pin comparisons, connector and footprint checks, then checks drill and orientation alignment against exported copper and the paste variants. The bench self-test uses synthetic signals. Record actual results using [TEST.md](TEST.md).
