# C37 build · C37D S2 power board assembly quote request

**Quote and design review only. Hold fabrication and procurement.** Please price one inspected 94 × 58 mm C37D S2 board and state the minimum billable quantity, currency, lead time and quote validity. Include all setup, parts minimums, spares, stencil, inspection, packing and freight to New Zealand. Identify GST and any excluded work. Separate the cost of board manufacture if included. Provide an option with customer-supplied parts and one with sourced parts where available.

## Supply review

Refer to the [reference list](manifest.csv) and [LCSC lots](sourcing.csv) and [Mouser and element14 parts](distributor.csv) for candidates. Quote W.R6 as CRCW25128R20FKEGHP and W.R14 as RT0805BRD0793K1L 93.1 kΩ 0805 ±0.1% with ≤25 ppm/°C drift. Identify a traceable source and exact part for each. Include spares and part loss. Quote W.U5 separately and identify the ADI suffix. Keep W.U15 separate from W.U2 during receiving, setup and inspection. For the audio option confirm A.D24 as STPS2L40AF in the correct package and document the capacitor screens in the [release record](TEST.md).

## Shop files

| Job | Top side | Native front view in mm, X right and Y up |
| --- | --- | --- |
| W · C37D POWER S2 | [BOM](shop/power-bom.csv) · [100 origins](shop/power-positions.csv) · 310 paste openings | Lower left (0, 0), upper right (94, 58) |
| A · C37 insert option | [BOM](shop/insert-bom.csv) · [118 origins](shop/insert-positions.csv) · 324 paste openings | Upper left (0, 0), lower right (100, −100) |

Keep these origins aligned to the Gerbers. If normalising A to the lower left, translate **all** layers, drills, origins and markers by +100 mm in Y. Require an overlay with board edges, pad markers, rotations and actual pick centres. The marker is a pad identifier, including A5 on W.J1. Use each grouped BOM for installed quantities per board. Count the [eleven shared lots](shop/shared-lots.csv) once across A and W, including loss allowances agreed separately. The [non-SMT list](shop/non-smt.csv) assigns the remaining 29 references. Exclude the P panel from this job.

## USB-C inspection

Use GCT **USB4125-GF-A-0190** only at W.J1. Check the [manufacturer drawing](https://gct.co/files/drawings/usb4125.pdf). On a nominal 1.60 mm board, 1.90 ±0.25 mm stakes project about 0.30 mm nominally. The old 1.00 mm stakes end inside the board. Measure actual board and stake dimensions and verify seating, wetting and tray clearance including solder. Confirm the 3 A connector rating for the complete contact set.

- Reflow six contacts only. Leave the four 0.60 × 1.20 mm plated slots clear of paste. Solder the four S1 tabs separately to ground. Inspect fillets and barrel fill. Check insertion, retention and cable clearance on the first article.
- Verify shell continuity to ground. Inspect both VBUS and CC paths for bridges to shell and to each other. Allow for the intentional CC pull-downs and common VBUS connection. Photograph the two sides.
- The [S2 footprint](power/RMX_C12.pretty/USB4125_GF_A_0190_HandShell.kicad_mod) adapts the KiCad 9 GCT USB4125 0190 library part by KiCad Libraries contributors. Name and description changed and S1 paste removed. The footprint retains [CC BY-SA 4.0 with the KiCad library exception](https://www.kicad.org/libraries/license/).

## Scope

Use the [PCB](power/power.kicad_pcb), [schematic](power/power.kicad_sch), [parts and constraints](power/bom.csv) and [100 front placement records](service.csv). These are quote references. Return a placement preview and exact manufacturer part numbers for approval, including passives. Report any exceptions, supply risks or proposed changes before proceeding.

- Dimensions in mm. Origin at the lower left of the front view, X right, Y up. Rotation in KiCad degrees. Coordinates are footprint origins. Confirm actual pick centres and rotations using the marked pad coordinates, especially J1, U1, Q1, U4 through U15. Confirm board edge, panel rails, tooling and fiducial needs.
- Confirm controlled reflow, stencil thickness and aperture review against TI RPW0010A and DRC0010J including split paste. Quote X-ray or a documented equivalent for hidden joints on U1 and U4. Include inspection records for opens, bridges, voiding and alignment. Review exposed pad 11 at U4 and the high-current lands at U1.
- Check R3 60.4 kΩ, R8 12 kΩ, R5 54.9 kΩ and R10 130 kΩ. Keep total errors including drift within 1.5% for these, R9, R13, R19 and R20. Check R14 93.1 kΩ, R15 1.30 kΩ and R21 10 kΩ within 0.2% total. Preserve R6/R7 pulse ratings, R17/R18 accuracy, L1 and C18 dielectric. C10, C11 and C19 are all 100 nF X7R bypass capacitors.
- Use LTC6994IS6-1#WTRMPBF (LTFCV) for U5. Confirm TSOT land pattern and availability. U6 is SN74LVC1G97DBVR with Schmitt inputs. U7 is the adjustable TPS3808G01DBVR. All have six leads. U5 and U6 have pin 1 upper left, U7 lower right in the front view. Verify reel orientation and pin 1 against the placement file. Include cleaning, residue inspection and leakage control at U5 SET, DIV and U7 SENSE. Preserve the C37D S2 solder paste file.
- Confirm the changed R16 location, isolated U4 pin 6 and separate pin 7. Use the C37D S2 stencil and origin. Inspect U8 SN74HCS74PWR and U9 TLV9022PWR open drain. A push-pull comparator would short the shared outputs. U10 is REF3425IDBVR with both sense pins. U11 and U12 are open-drain SN74LVC1G06DCKR. U13 is the six-pin [SN74LVC2G14DCKR](https://www.ti.com/lit/ds/symlink/sn74lvc2g14.pdf). Segregate it from both five-pin parts. Check the reel, placement and part marking. In SCES200P the descriptions in Table 4-1 for pins 2 and 3 disagree with the pin names and Figure 4-1. The [TI DCK IBIS map](https://www.ti.com/lit/zip/scem252) also confirms pin 2 ground and pin 3 input 2A. Verify the delivered package against that map. Reject the previous five-pin U13 and stencil.
- Confirm R22 12.6 kΩ and R23 11.3 kΩ at 0.1% initial and 0.2% total. Keep R4 and R24–R37 within 1.5% total. R4 is 150 kΩ, R34 6.81 kΩ, R35 68.1 kΩ, R36 365 kΩ and R37 33 kΩ. Confirm pulse capability at R31. Provide effective-capacitance curves and part codes for C1, C14–16, C23–30 and C34. Keep C14–16, C25–30 and C34 identical. Verify effective 5–12 µF for C34 over its charge curve. Protect U9 and U10 sense nodes from contamination.
- Check [U14 TLV803EA29DCKR](https://www.ti.com/lit/ds/symlink/tlv803e.pdf), marking 39A, DCK pin 1 ground, pin 2 open-drain reset and pin 3 supply. Use the A delay and 29 threshold, with no pinout suffix. Include assembly inspection of R36, U1 pin 1 and the U14 timing network. Clean residues on MAIN_EN, DEADLINE and ARM_KEEP. Check the C37D S2 routing and stencil.
- Segregate the two SOT-23-6 parts. Fit TPS2553DBVR at U2 and **TPS2553DBVR-1** at U15. Require reel and marking checks for the latch-off suffix before placement. U15 pin 1 is upper right in the front view. Inspect R38 64.9 kΩ 0.1% 0805 with 0.2% total including drift and C35 100 nF X7R 25 V 0805. Verify U15.6 goes to R39.1 and J3.1 goes to R39.2. Reject a bypass around R39. Keep U15.4 open.
- Price W.R39 as Vishay WSL0805R0400FEA, 40 mΩ 1%. Use the [inspection card](shunt-check.html). Verify Vishay 30100 page 2, two 1.02 × 1.27 mm lands and 0.50 mm gap. Reject older W stencil and fabrication files. Allow three parts including two spares. Quote a four-wire incoming check at 25 °C on a validated fixture targeting 39.60–40.40 mΩ including uncertainty. Quote measured installed transfer resistance of 39.40–40.90 mΩ from U16.4 to U16.5, rising trip within 172–188 mA including uncertainty and drift, screening yield and rejected boards. Do not energise the assembly or start production under this request.
- Check W.U16 INA190A4IDCKR (1DS, gain 200) and U17 TLV9021DCKR (1OT, open drain) separately. Verify both pin 1 locations. Confirm R40 309 kΩ, R41 6.19 kΩ and R42 8.45 kΩ at 0.1% initial and 0.2% total. Reject older C37C values. R41 now takes the former R42 value. Check C36 0603 and C37/C38 0805. Confirm 80–120 nF effective for C38. Include cleaning and leakage inspection. Confirm 24.67–37.16 ms including uncertainty.
- Leave A1, C7, C8, J3, J4, J24 and SW1 for owner completion. Keep all holes open. J4 takes wires directly. Supply the assembly unpowered with traceability and inspection records.

## Optional harness work

Quote four 170 mm, 22 AWG conductors with XHP-4 at P.J4 and bare W.J4 ends. Record the loose paths and isolation before fitting the Rubycon 16ZLH470MEFC8X11.5 to conductors 3 (+) and 4 (−). Use separate insulated taps on intact wires, keep one wire per terminal and provide mechanical support. Return the [post-fit record](fit-record.html) for section 01 and a polarity photo. Leave section 02 for the owner. Include price and freight separately.

## Separate insert offer

Quote A.K1 as Omron **G5V-2-H1 DC5**, nominal winding 166.7 Ω at 23 °C. Reject the 50 Ω version. Include incoming resistance checks and identification photos. W.R40 shares C861311 with A.R53. W.R41 shares C861530 with A.R63. W.R42 shares C861590 with A.R51.

Quote 118 surface parts and separately price the 12 radial capacitors and K1. Leave all nine tail locations open. Include the required leakage screens before fitting selected capacitors.

The [C37 insert](audio/bom.csv) also requires skilled assembly. Specify TI SN74LVC1G17DBVR at A.U35 and SN74AUP1G17DBVR at A.U38, verify DBV SOT-23-5, correct reel and isolated upper left pin 1. Check C33 on 3.3 V, R29 10 kΩ, R30 3.9 kΩ, R31 and R56 34 kΩ, R55 1.5 kΩ. Verify AO3400A at Q1 and Q2, 10 nF at C34 and C35, and reconcile all 140 references. Retain the TI parcel allowance when this part is ordered separately. Check A.C36 100 nF X7R 0603 at U38 and A.R73 1.5 kΩ 0.1% 0603 in series with D28. Check 22.1 kΩ ±0.1% at A.R74 to ground. Separate H17 and C17 markings. Review the insert origin separately from W and confirm all rotations.

## Comparing the offers

In the [quote sheet](quote.csv), use **Board service** for the paid work. Count every minimum lot once. For a bundled price, remove only charges actually displaced from Fabrication, Power and Delivery. Preserve all shared lots still required by the stereo insert. Document bundled or owner-provided work even if the entry is zero.

The DIY estimate is NZ$861.08 including GST and delivery allowances. With a service-supplied stencil and otherwise unchanged purchases, start at **NZ$854.67 plus service and any extra freight**. Remove the NZ$32.03 TI, NZ$29.90 element14 or NZ$30 Mouser parcel only when fully displaced. A.D24 also uses Mouser. Retain shared lots for other boards. Service work remains unpriced.
