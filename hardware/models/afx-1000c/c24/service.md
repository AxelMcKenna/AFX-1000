# C24 · Power board assembly quote request

**Quote and design review only. Hold fabrication and procurement.** Please price one inspected 94 × 58 mm C24 board and state the minimum billable quantity, currency, lead time and quote validity. Include all setup, parts minimums, spares, stencil, inspection, packing and freight to New Zealand. Identify GST and any excluded work. Separate the cost of board manufacture if included. Provide an option with customer-supplied parts and one with sourced parts where available.

## Scope

Use the [PCB](power/power.kicad_pcb), [schematic](power/power.kicad_sch), [parts and constraints](power/bom.csv) and [47 front placement records](service.csv). These are quote references. Return a placement preview and exact manufacturer part numbers for approval, including passives. Report any exceptions, supply risks or proposed changes before proceeding.

- Dimensions in mm. Origin at the lower left of the front view, X right, Y up. Rotation in KiCad degrees. Coordinates are footprint origins. Confirm actual pick centres and rotations using the marked pad coordinates, especially J1, U1, Q1, U4 and U5. Confirm board edge, panel rails, tooling and fiducial needs.
- Confirm controlled reflow, stencil thickness and aperture review against TI RPW0010A and DRC0010J including split paste. Quote X-ray or a documented equivalent for hidden joints on U1 and U4. Include inspection records for opens, bridges, voiding and alignment. Review exposed pad 11 at U4 and the high-current lands at U1.
- Fit USB4125-GF-A with six surface contacts and four soldered shell tabs. Review the plated slots, solder process, tongue orientation and edge clearance. Inspect both CC paths, both VBUS paths and insulation to shell.
- Verify the C24 revision and distinguish R5 (54.9 kΩ), R10 (100 kΩ, as R11) and R15 (1.30 kΩ, 0.1%). Confirm total error including drift within 1.5% for R5 and R10, and 0.2% for R15. Preserve R6/R7 high-pulse ratings, R15/R17/R18 precision, the specified inductor and C18 dielectric. State how C11 effective 4.15–5.17 µF through its timing excursion, temperature and ageing will be verified. Price screening separately if needed.
- Fit U5 TLV7011DBVR (1IC2, push-pull), R19 100 kΩ 1% and R20 36.5 kΩ 0.1%, both 0603, plus C19 100 nF X7R 25 V 0805. Check total error including drift within 1.5% on R19 and 0.2% on R20. Confirm U5 pin 1 at X 12.5375 mm, Y 14.35 mm from lower left. Include cleaning and leakage inspection around both inputs. Verify the C24 paste revision.
- Leave A1, C7, C8, J3, J4, J24 and SW1 for owner completion. Keep all holes open. J4 takes wires directly. Supply the assembly unpowered with traceability and inspection records.

## Comparing the offers

In the [quote sheet](quote.csv), use **Board service** for the paid work. Count every minimum lot once. For a bundled price, remove only charges actually displaced from Fabrication, Power and Delivery. Preserve all shared lots still required by the stereo insert. Document bundled or owner-provided work even if the entry is zero.

The DIY estimate is NZ$681.95 including a NZ$32.03 allowance for separate U5 shipping. With a service-supplied stencil, existing loose orders and unchanged board prices, the starting cost is **NZ$675.54 plus service and any additional freight**, including GST. With consolidated U5 freight, that starting cost falls to NZ$643.51. If the shop supplies U5 too, remove its NZ$1.86 component line from loose purchases. Retain the shared audio lots.

No service has been quoted. The stereo insert still requires skilled assembly. Include paid insert work if required.
