# Local positive feedback routing with retained auxiliary copper

Sixteen relocated support footprints clear the existing tracks and vias in the twelve-part regulator placement. Native component-body, courtyard and transformed-pad checks passed. This removes the need to retire the six auxiliary tracks and three vias affected by the earlier passive sites. The unchanged schematic retains both original feedback networks.

KiCad confirms eighteen analog and reference joins. The restored local +19 V SET capacitor supplies a nineteenth join. The resulting native board has 343 unrefilled opens. On the +12 V side, the feedback sense route from the regulator SET pin to P_R25 measures 46.782 mm including two transfers. The driven route from P_U5 through to P_R28 measures 43.146 mm including two transfers. The +19 V drive to P_R23 measures 42.833 mm and its resistor-to-SET trace measures 2.134 mm without a via.

The full binary patch applies to the twelve-part native placement in the parent directory. Both playback directions reproduced exact native file bytes. The route and placement ledgers record the terminal pairs, package transforms, layers, widths and lengths. The +19 V sense pickup, two +12 V divider connections, reference filter connection, independent Kelvin returns, neighboring module supply path and whole-board checks remain open on this revision.

A fresh KiCad load of the patched file resolves all four capacitor conductors explicitly to P19_SET and places P_C35 pin 1, P_R23 pin 2 and P_U7 pin 4 in the same physical group. [Reloaded native connectivity](reloaded-set-connectivity.json)
