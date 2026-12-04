# LT3471 positive boost rectifier

P_D1 pin 2 connects to P_L1 pin 2 and P_U1 pin 10 through two parallel 0.64 mm traces and two 0.60/0.30 mm vias. The front branches are 2.75 mm long. Back branches run 1.36 mm and 1.81 mm into the rectifier. Removing both switch vias restores the direct parent’s physical land groups. [Route dimensions](layout.json) · [Cut test](route-cut.json)

KiCad reproduced the saved copper after a whole-board refill. The power board has 274 open connections, zero design-rule violations, zero schematic-parity differences and the previous two ERC warnings. All 2,150 drilled holes matched the Excellon export, and both mask and paste layers clear the via drills. [Physical connectivity](connectivity.json) · [DRC](drc.json) · [Openings](openings.json) · [Drill export](drill-export.json)

The front traces cross a gap in the existing In1 ground. The back traces run above In6 ground outside the via clearances. The 0.05 mm mesh through the copper gives a 30.26 mm commutation-loop path and a signed area vector of 9.72 mm². This geometry estimate omits package parasitics, current spreading and ringing. The reservoir-capacitor paths measure 37.79 mm through P_C6 and 40.72 mm through P_C5 on the 0.075 mm mesh. [Reference changes](boost-local-projections.json) · [Bypass loop model](commutation-loop.json) · [Reservoir capacitor loops](bulk-capacitor-loops.json) · [Trial, placement alternatives and data sheet](../lt3471-boost-rectifier-trial-01/README.md)

The 24 supply-plane width comparisons retained their direct parent’s connections. Both native placements match the mechanical capture. [Supply widths](all-supply-widths.json) · [Placement](placement.json) · [Previous revision](../two-board-auxiliary-threshold-645/README.md)
