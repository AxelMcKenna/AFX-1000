# AFX-1000C · C21 controller and wiring

**Hold PCB orders.** The next useful checks are the sealed supply under load, the [unpowered rear jack trial](../c20/README.md) and actual delivered pricing. The [release record](TEST.md) is open. No hardware measurements have been made.

[Printable wiring card](wiring.html) · [21 wire ends](wires.csv) · [Offline part finder](assembly.html) · [Order list](orders.csv) · [Quote form](quote.csv) · [Calculation results](checks.json)

C21 keeps the lid, spring lever, all four removable lid plugs, both factory-fitted sensors, full display drive and C19 stereo circuit. The changes are on the two 5 V routes and the harness. There are no changes to gain, DSP, audio sampling, control mapping or fault thresholds. Audio performance still needs a built unit.

## Matched hardware

| Module | Use for C21 | Assembly details |
| --- | --- | --- |
| P · controller | [C21 PCB](controller/panel.kicad_pcb) · [Schematic](controller/panel.kicad_sch) · [Factory BOM](controller/assembly-bom.csv) · [Positions](controller/positions.csv) | Two of five 326 × 149 mm boards receive all 163 top placements. Check U15, U16 and the eight masked electrodes. Use the [complete list](controller/bom.csv) for owner parts. Fit all four XH headers on the back. |
| W · power | [C14 copper](../c14/power/power.kicad_pcb) · [C21 fitting list](power-parts.csv) | Separate power stencil. **Omit the W.J4 header** shown in the reusable C14 schematic and footprint. Solder four wires in its holes. Keep both PH headers. |
| A · stereo | [C19 PCB](../c19/audio/insert.kicad_pcb) · [Parts](../c19/audio/bom.csv) | 100 × 100 mm two-layer insert. A.F1 is the 750 mA resettable fuse. W.F1 is a different 2.5 A fuse. |
| Case | [C20 rear tray and keys](../c20/README.md) · [Print counts](../c20/mechanical/print.csv) · [Lid instructions](../c12/ASSEMBLY.md) | Use C20 for the right tray and jack fit. Use the 163-placement lid sequence. The wiring below replaces the older harness lengths and W.J4 instructions. |
| Processor | [C15 timing](../c15/firmware/Timing.h) · [Build record](../c15/firmware/build-check.json) | Seed3 65 MB, 12.5 s cold hold and 550 ms rearm. Check the exact bootloader, memory permissions, library warnings and recovery on hardware. |

## Wiring at the bench

1. Leave both USB cables disconnected. Dry fit the three boards and route loose string first. The [card](wiring.html) gives target finished lengths, conductor sizes and pin numbers. Check lid opening, post clearance and bend radii. Longer leads change the voltage budget. Verify the real wire, crimp and housing combination with the vendor.
2. Buy preterminated sets. Meter and label the free wires **before** soldering. The duplicate 5 V and return pads are common on W, so an incorrect pair can pass a continuity check after soldering. Use the [part finder](assembly.html) to locate pad 1 on the correct face.
3. Fit the four-way header on P.J4. Feed the four flexible 22 AWG tails into W.J4 in matching order. The nominal holes are 0.95 mm on 2.50 mm centres. Reject a wire that requires cutting strands or opening the hole. Solder without wicking into the flexing length. Insulate the ends and anchor the jacket to the tray with a short service loop. Keep 1 and 2 together for the Seed and 3 and 4 together for the display. Secure the insulated 470 µF 10 V reservoir at P.J4 between 3 (+) and 4 (−).
4. Anchor and insulate the insert tails. W.J3 carries 5 V and return. **W.J24 uses cavities 1 and 3 only** for 24 V and return to A.J24 pins 1 and 2. Keep both PH plugs in the tray. Separate the power pairs from the shielded P.J5 bundle. Join the audio return at P.J5.5 and A.J_AUD1.5 with at least a 24 AWG equivalent conductor. Keep shield terminations within that return path and avoid extra case or RCA bonds. Check the four RCA pairs separately using the C20 guide.
5. To remove the lid, disconnect power, wait for discharge and unplug P.J2, P.J4, P.J5 and P.J6 by their housings. Servicing W now lifts the short J4 cable with the board. Inspect the strain relief after repeated openings.

### Preterminated lead specification

| Housing family | Contact to specify on assembled leads | Accepted insulation diameter | Published current rating |
| --- | --- | --- | --- |
| [XH](https://datasheet.lcsc.com/datasheet/pdf/51bbcb0476af7caf7f697437212da775.pdf) | SXH-001T-P0.6, 28–22 AWG | 0.9–1.9 mm | 3 A with 22 AWG |
| [PH](https://datasheet.lcsc.com/datasheet/pdf/6324c8615b21464c92f0a46fe6f6545c.pdf) | SPH-002T-P0.5S, 30–24 AWG | 0.9–1.5 mm | 2 A with 24 AWG |

Both families specify 10 mΩ maximum initially and 20 mΩ after environmental tests. Check the finished assembly including the solder end. The design allowances per conductor at 20 mΩ contact resistance are 34.2 mΩ for J4, 38.4 mΩ for J5 return, 43.2 mΩ for J6 and 48 mΩ for J3 and J24. Measure with a four-wire method through a matching header and account for the fixture. A lead with the right colour and pitch can still have the wrong wire size.

## What the wider routes buy

23 tracks widened on the LED and Seed feeds. Five segments shorter than 0.08 mm were removed. All 8,999 other tracks and vias, component pads, drills and factory placements match the prior design. The ground fills were recalculated. The fine grid estimates 202 → 119 mΩ on the LED feed and 24 → 18 mΩ on the Seed feed. At 350 mA the LED feed loses about 42 mV instead of 71 mV.

The comparison below uses **5.100 V at W.J1** and the 1.715 A design load. Each mated contact is assigned 20 mΩ. Margin is the smallest surplus above the local voltage targets. The two right columns show the DC offset between the Seed analogue ground and the insert audio connector, and current through the audio return.

| Controller and harness | Margin | Ground difference | J5 return |
| --- | ---: | ---: | ---: |
| C12, assumed old leads | 19 mV | 9.42 mV | 147 mA |
| C21, same leads | 30 mV | 9.44 mV | 147 mA |
| C21, heavier leads and both J4 headers | 39 mV | 8.11 mV | 171 mA |
| C21, heavier leads and direct W.J4 | **42 mV** | **5.18 mV** | **106 mA** |

The heavier wiring alone increases current on the audio return. Removing one contact per power conductor reduces it. The remaining shared current is significant. A 240 mA LED load change alone gives a 1.65 mV DC shift. The model cannot predict audible noise, PWM pickup, distortion or clicks. Measure with the display active, DSP loaded, relays switching and actual RCA cables connected to test equipment.

**The limiting point is A.F1 output.** The model needs 5.058 V at W.J1 with 200 mΩ at A.F1. At 5.000 V it misses the target by 58 mV. Raising the fuse assumption to 290 mΩ leaves just 15 mV at 5.100 V. A smaller 1.08 A example at 5.000 V has 57 mV to spare. Measure the actual supply and loads before relying on either case.

The [NZ supply listing](https://www.pishop.nz/RPI-PSU-4W/) shows NZ$19.50 including GST. Confirm the delivered unit is the Type I white SC0523, KSA-15E-051300HA. The [Raspberry Pi 15 W product brief, pp. 3–4](https://datasheets.raspberrypi.com/power-supply/usb-c-power-supply-product-brief.pdf) lists ±5% load regulation, ±2% line regulation, 120 mV peak-to-peak ripple and noise, and a captive 1.5 m 18 AWG lead. A sensitivity case at 4.845 V on W.J1 (5.1 V minus 5%) gives **4.557 V at A.F1.2**, 213 mV short. This is an illustrative fixed-current case outside normal operation. The regulation figures alone do not specify a loaded voltage at these pads. Do not add the tolerances together or subtract a second cable drop. Check both the trough and the crest with the actual supply. A unit that works with a selected supply does not establish interchangeability.

### Assumptions and reproduction

The [terminal matrices](copper.json) include both panels, the insert and power PCB. Two square grids use 8 and 10 cells/mm for ground and 20 and 22 cells/mm for feeds. Copper is 30 µm at 0.0193 mΩ·mm, barrels 20 µm over 1.6 mm. Four-times supersampling, idealised lands, point contacts and equal currents on parallel pins approximate the layout. The coarser grid gives 40 mV margin. Agreement between grids does not cover uncertain device resistance, temperature, surge or inductance.

All six returns are solved together. The Seed ground link is assumed 15 mΩ with 1 and 100 mΩ sensitivity runs. Allow 60/96/154 mΩ per metre for 22/24/26 AWG, 4 mΩ per wire for terminations and 10 or 20 mΩ per mate. The reference assumes 200 mm 24 AWG J4, 200 mm 26 AWG J5/J6 and 250 mm 26 AWG PH leads. These gauges are comparison assumptions. W.F1, Q1, U1 and U2 are modelled at 23, 12, 45 and 135 mΩ. Measure each drop warm.

The [C17 input allowance](../c17/checks.json) is split into 851 mA Seed and peripherals, 350 mA LEDs, 300 mA insert and 214 mA boost input including the 26 mA line load. The insert is represented by 100/42 mA at the relay switches and 158 mA at U28. LED current enters U1.16 and returns at the exposed pad. U1.40 is sensed unloaded. The partial example uses 500/240/160/180 mA and 20 mA on the line rail. F1.2 is screened at 4.77 V and other modelled nodes at 4.75 V. These engineering targets include reserve and do not replace individual component specifications. Downstream insert losses, service USB, RCA ground loops and dynamic behaviour need separate checks.

## One unit delivered to New Zealand

**NZ$643.05 estimated including GST and delivery**, leaving NZ$6.95 to the limit. This includes all board minimums, two factory-loaded panels, one spool, consumables and NZ$117.45 freight. It assumes free printer access, existing tools and skilled unpaid assembly of the insert and power board. Include any extra tools or assembly services in the actual total.

The [supplier snapshot](sourcing.csv) prices six header lots and Littelfuse 1206L075/16WR at NZ$9.06 combined using NZ$1.856944/USD and 15% GST. Confirm the **GF** mark, 16 V rating, 0.75 A hold, 1.5 A trip and 0.29 Ω maximum R1 against the [manufacturer table](https://datasheet.lcsc.com/datasheet/pdf/90ef739ee6437e77b882388979caaf02.pdf). R1 does not guarantee the 0.20 Ω warm screen. Do not infer the same rating for the unsuffixed part.

Only NZ$5.36 remains for preterminated XH sets and NZ$5.34 for PH leads and four screws. The NZ$9 wire and strain relief allowance is separate. Rows marked “alternative only” are loose connector parts for comparison and require crimps and tooling. Those eight minimum lots alone total NZ$13.47 including GST, before wire, tooling or screws. No credit is taken for unused pieces. **NZ$295.13 remains allowances.** A 10% increase there raises the total to NZ$672.56. Obtain the complete [quote](quote.csv) and run the [checker](quote.py) on a filled copy. The result must be strictly below NZ$650 with evidence for every group.

Use the [C19 toolchain](../c19/README.md) and NumPy in both interpreters. From the repository root, use a fresh output directory. Without optional flags the verifier checks archived simulation data and board hashes. The PCB file is the editable routing master.

```sh
export PYTHONPATH="$PWD"
cd hardware/models/afx-1000c
OPENBLAS_NUM_THREADS=1 python3 verify_c21.py --review /tmp/c21-review --mesh --spice
cmp c21/checks.json /tmp/c21-review/checks.json
python3 c21/quote.py /path/to/completed-quote.csv
```
