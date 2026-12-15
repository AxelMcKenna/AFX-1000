# C25 · Power board assembly quote request

**Quote and design review only. Hold fabrication and procurement.** Please price one inspected 94 × 58 mm C25 board and state the minimum billable quantity, currency, lead time and quote validity. Include all setup, parts minimums, spares, stencil, inspection, packing and freight to New Zealand. Identify GST and any excluded work. Separate the cost of board manufacture if included. Provide an option with customer-supplied parts and one with sourced parts where available.

## Scope

Use the [PCB](power/power.kicad_pcb), [schematic](power/power.kicad_sch), [parts and constraints](power/bom.csv) and [50 front placement records](service.csv). These are quote references. Return a placement preview and exact manufacturer part numbers for approval, including passives. Report any exceptions, supply risks or proposed changes before proceeding.

- Dimensions in mm. Origin at the lower left of the front view, X right, Y up. Rotation in KiCad degrees. Coordinates are footprint origins. Confirm actual pick centres and rotations using the marked pad coordinates, especially J1, U1, Q1, U4, U5, U6 and U7. Confirm board edge, panel rails, tooling and fiducial needs.
- Confirm controlled reflow, stencil thickness and aperture review against TI RPW0010A and DRC0010J including split paste. Quote X-ray or a documented equivalent for hidden joints on U1 and U4. Include inspection records for opens, bridges, voiding and alignment. Review exposed pad 11 at U4 and the high-current lands at U1.
- Fit USB4125-GF-A with six surface contacts and four soldered shell tabs. Review the plated slots, solder process, tongue orientation and edge clearance. Inspect both CC paths, both VBUS paths and insulation to shell.
- Check R5 54.9 kΩ and R10 130 kΩ. Keep total errors including drift within 1.5% for these, R8, R9, R13, R19 and R20. Check R14 93.1 kΩ, R15 1.30 kΩ and R21 10 kΩ within 0.2% total. Preserve R6/R7 pulse ratings, R17/R18 accuracy, L1 and C18 dielectric. C10, C11 and C19 are all 100 nF X7R bypass capacitors.
- Use LTC6994IS6-1#TRMPBF (LTFCV) for U5. Confirm TSOT land pattern and availability. U6 is SN74LVC1G97DBVR with Schmitt inputs. U7 is the adjustable TPS3808G01DBVR. All have six leads. U5 and U6 have pin 1 upper left, U7 lower right in the front view. Verify reel orientation and pin 1 against the placement file. Include cleaning, residue inspection and leakage control at U5 SET, DIV and U7 SENSE. Preserve the C25 solder paste file.
- Leave A1, C7, C8, J3, J4, J24 and SW1 for owner completion. Keep all holes open. J4 takes wires directly. Supply the assembly unpowered with traceability and inspection records.

## Comparing the offers

In the [quote sheet](quote.csv), use **Board service** for the paid work. Count every minimum lot once. For a bundled price, remove only charges actually displaced from Fabrication, Power and Delivery. Preserve all shared lots still required by the stereo insert. Document bundled or owner-provided work even if the entry is zero.

The DIY estimate is NZ$681.95 including a NZ$32.03 allowance for separate U5 shipping. With a service-supplied stencil, existing loose orders and unchanged board prices, the starting cost is **NZ$675.54 plus service and any additional freight**, including GST. With consolidated U5 freight, that starting cost falls to NZ$643.51. If the shop supplies U5 too, remove its NZ$1.86 component line from loose purchases. Retain the shared audio lots.

No service has been quoted. The stereo insert still requires skilled assembly. Include paid insert work if required.
