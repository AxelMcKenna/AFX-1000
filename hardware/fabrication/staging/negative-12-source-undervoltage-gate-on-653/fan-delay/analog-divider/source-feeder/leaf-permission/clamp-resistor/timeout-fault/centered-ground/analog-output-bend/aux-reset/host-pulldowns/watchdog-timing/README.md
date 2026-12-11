# Negative 12 V watchdog timing capacitor

The TPS3431 watchdog N_U9 sits 1.20 mm closer along the board Y axis to its 33 nF C0G timing capacitor N_C2. The timing connection uses 1.93 mm of front copper, a 0.60 mm via with a 0.30 mm drill, and 1.20 mm of back copper. The N19 output-qualified signal shifts to In5.Cu locally to clear the watchdog routing.

KiCad reopened this board with 236 open connections. N_U9 pin 2 and N_C2 pad 1 joined, and all other physical pad groups matched the 237-open parent. Minimum foreign copper clearance across the edited conductors and watchdog lands is 0.20424 mm. The smallest measured distance from the edited drill edges to pad openings is 0.430 mm. KiCad refilled all 540 zones and preserved all physical pad groups after reopening. Full board DRC reported 236 unconnected items, zero schematic parity issues and one inherited dangling ground via at (148.75, 175.60) mm. The 237-open parent reports the same via UUID. [Full DRC](drc.json)

[Editable project](power_protection.kicad_pro) · [Parent revision](../README.md) · [Native connectivity](connectivity.json) · [Edited copper clearances](clearance.json)

The capacitor ground terminal, N_U9 ground pin 4 and the exposed pad share copper. Removing the timing via restores all original pad groups. N_U43 is the closest same-side courtyard, with a 0.16 mm gap. Its modeled body clears the watchdog by 0.15 mm against the revision 656 enclosure capture. [Ground and control pins](watchdog-pad-groups.json) · [Cut check](cut.json) · [Placement](mechanical.json)

Outside their own via antipads, all edited track widths have continuous adjacent ground reference. The timing via is 1.64 mm from a ground via bonded to the main reference planes. The two N19 output-qualified transfers are 1.66 mm and 3.45 mm from such vias. Only three PWR_AGND filled polygons changed relative to the independently refilled 237-open board. [Native refill](native-refill.json) · [Trace reference](reference-final.json) · [Changed zones](zones-versus-refilled-parent.json) · [Conductor lengths](conductor-lengths.json)

All 2,311 plated and unplated Excellon hits match the native board. None of its 2,105 through vias intersects a surface-mount land. The changed ground polygons retain all adjacent track references and preserve the number of ground regions on each changed layer. [Drills](drills.json) · [Via lands](lands.json) · [Ground fill effects](fill-effects.json)

The exported front and back solder-mask and paste films have zero drill intersections. Minimum via drill clearance to paste is 0.105 mm. The board-wide back-mask minimum on this revision is 0.071419 mm at the inherited auxiliary-reset via. The next revision moves that via to increase this clearance. [Mask and paste](openings.json) · [Auxiliary-reset mask change](aux-reset-mask/README.md)
