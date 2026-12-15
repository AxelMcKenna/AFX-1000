# C26 · Power board assembly quote request

**Quote and design review only. Hold fabrication and procurement.** Please price one inspected 94 × 58 mm C26 board and state the minimum billable quantity, currency, lead time and quote validity. Include all setup, parts minimums, spares, stencil, inspection, packing and freight to New Zealand. Identify GST and any excluded work. Separate the cost of board manufacture if included. Provide an option with customer-supplied parts and one with sourced parts where available.

## Scope

Use the [PCB](power/power.kicad_pcb), [schematic](power/power.kicad_sch), [parts and constraints](power/bom.csv) and [82 front placement records](service.csv). These are quote references. Return a placement preview and exact manufacturer part numbers for approval, including passives. Report any exceptions, supply risks or proposed changes before proceeding.

- Dimensions in mm. Origin at the lower left of the front view, X right, Y up. Rotation in KiCad degrees. Coordinates are footprint origins. Confirm actual pick centres and rotations using the marked pad coordinates, especially J1, U1, Q1, U4 through U13. Confirm board edge, panel rails, tooling and fiducial needs.
- Confirm controlled reflow, stencil thickness and aperture review against TI RPW0010A and DRC0010J including split paste. Quote X-ray or a documented equivalent for hidden joints on U1 and U4. Include inspection records for opens, bridges, voiding and alignment. Review exposed pad 11 at U4 and the high-current lands at U1.
- Fit USB4125-GF-A with six surface contacts and four soldered shell tabs. Review the plated slots, solder process, tongue orientation and edge clearance. Inspect both CC paths, both VBUS paths and insulation to shell.
- Check R3 60.4 kΩ, R8 12 kΩ, R5 54.9 kΩ and R10 130 kΩ. Keep total errors including drift within 1.5% for these, R9, R13, R19 and R20. Check R14 93.1 kΩ, R15 1.30 kΩ and R21 10 kΩ within 0.2% total. Preserve R6/R7 pulse ratings, R17/R18 accuracy, L1 and C18 dielectric. C10, C11 and C19 are all 100 nF X7R bypass capacitors.
- Use LTC6994IS6-1#TRMPBF (LTFCV) for U5. Confirm TSOT land pattern and availability. U6 is SN74LVC1G97DBVR with Schmitt inputs. U7 is the adjustable TPS3808G01DBVR. All have six leads. U5 and U6 have pin 1 upper left, U7 lower right in the front view. Verify reel orientation and pin 1 against the placement file. Include cleaning, residue inspection and leakage control at U5 SET, DIV and U7 SENSE. Preserve the C26 solder paste file.
- Confirm the changed R16 location, isolated U4 pin 6 and separate pin 7. Use the C26 stencil and origin. Inspect U8 SN74HCS74PWR and U9 TLV9022PWR open drain. A push-pull comparator would short the shared outputs. U10 is REF3425IDBVR with both sense pins. U11 and U12 are open-drain SN74LVC1G06DCKR. U13 is SN74LVC1G14DCKR. Separate these reels and inspect markings on all three DCK packages.
- Confirm R22 10 kΩ and R23 8.96 kΩ at 0.1% initial and 0.2% total. Keep R24–R33 within 1.5% total. Confirm pulse capability at R31. Provide effective-capacitance curves and part codes for C1, C14–16, C23–30. Keep C14–16 and C25–30 identical. Protect U9 and U10 sense nodes from contamination.
- Leave A1, C7, C8, J3, J4, J24 and SW1 for owner completion. Keep all holes open. J4 takes wires directly. Supply the assembly unpowered with traceability and inspection records.

## Comparing the offers

In the [quote sheet](quote.csv), use **Board service** for the paid work. Count every minimum lot once. For a bundled price, remove only charges actually displaced from Fabrication, Power and Delivery. Preserve all shared lots still required by the stereo insert. Document bundled or owner-provided work even if the entry is zero.

The DIY estimate is NZ$749.67 including GST and delivery allowances. With a service-supplied stencil and otherwise unchanged purchases, start at **NZ$743.26 plus service and any extra freight**. Remove the NZ$23.00 timer parcel or NZ$32.03 TI parcel only when fully displaced. Retain shared lots for other boards. Service work remains unpriced. The stereo insert also requires skilled assembly. Include paid insert work if required.
