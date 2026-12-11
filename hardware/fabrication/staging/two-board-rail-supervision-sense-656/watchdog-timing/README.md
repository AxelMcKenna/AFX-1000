# Watchdog timing connection on rail-supervision revision 656

N_U9 pin 2 connects to N_C2 pad 1 with a 1.93 mm front trace, one 0.60 mm through via with a 0.30 mm drill, and a 1.20 mm back trace. N_U9 moves from (312.50, 156.00) to (312.58, 154.80) mm and rotates a quarter turn on the front. The 33 nF capacitor remains on the back. N_U43 is the closest component, with 0.16 mm between same-side courtyards and 0.15 mm between modeled bodies. [Placement](mechanical.json) · [Edited copper](clearance.json)

Only the watchdog timing pad groups merge. The capacitor ground terminal shares copper with N_U9 ground pin 4 and exposed pad 9. Removing the timing via restores every original pad group. KiCad refilled 513 zones and reopened the result with 256 open connections, down from 257. Strict DRC reported zero violations and zero schematic parity issues. The edited vias clear all SMD lands. All 2,179 Excellon hits match native holes. Both Gerber mask and paste layers have at least 0.105 mm clearance to via drills. [Pad groups](preflight.json) · [Watchdog terminals](watchdog-pad-groups.json) · [Cut check](cut.json) · [Refill](native-refill.json) · [Full DRC](drc.json) · [Drills](drills.json) · [Lands](lands.json) · [Mask and paste](openings.json)

All edited track widths have continuous adjacent ground copper outside their plated connections and their clearance openings. The nearest ground via bonded to both outer reference planes is 1.64 mm from the timing transfer and within 3.45 mm of both transfers on N19_OUTPUT_QUALIFIED. The only changed filled polygons are on PWR_AGND on In1.Cu, In4.Cu and In6.Cu. [Reference by track](reference-final.json) · [Changed zones](zones.json)

To reproduce the editable board, copy the parent project and apply this patch from the copy. The resulting unfilled KiCad file has SHA-256 `5008da6075f0c301fd2676c5b9407dc48f8ee4522106179febba3bebea51e4c3`.

```sh
patch --fuzz=0 power_protection.kicad_pcb watchdog-timing/routing.patch
```

[Parent project](../README.md) · [Board patch](routing.patch)

The changed ground polygons leave every retained track's reference intact. The number of ground regions stays constant on all three affected layers. The 0.40 mm watchdog auxiliary supply branch grows from 1.19 to 5.70 mm. The N19 output-qualified signal path shortens from 52.80 to 32.79 mm. [Fill effects on existing tracks](fill-effects.json) · [Conductor lengths](conductor-lengths.json)
