# Digital eFuse E_U33 output to the solder lug

The front and back pours connect E_U33 output pins 6 and 11 to the E_J4 output lug through three 0.30 mm drills. Removing both pours and all three vias restores the previous copper and pad groups. The adjacent copper check found no ground loss under retained traces. All existing ground region counts are preserved. The inlet planes on In2 and In3 and the digital source plane on In4 each remain continuous. The tested copper corridors around the new vias retain their widths. [Supply-plane checks](all-local-widths.json) [Route](layout.json) · [Cut and refill](reverse.json) · [Plane changes](fill-effects.json)

The 0.05 mm mesh estimates 2.96 mΩ from E_U33 to the back of the lug, and 1.28 mΩ on the E_U15 branch. These estimates assume 70 µm outer copper at 85 °C, 25 µm barrel plating and a 1.6 mm board. The model excludes package, solder, wire and source-side drops. Each branch must withstand the full startup load. Bank current sharing, hot resistance and assembled thermal performance remain open. [Resistance model](layered-branch-resistance.json)

KiCad reports 284 opens, zero geometry violations, zero schematic-parity issues and two existing ERC warnings. The independent refill reproduces the saved copper. [DRC](drc.json) · [Connectivity](connectivity.json) · [Mask and paste](openings.json)
