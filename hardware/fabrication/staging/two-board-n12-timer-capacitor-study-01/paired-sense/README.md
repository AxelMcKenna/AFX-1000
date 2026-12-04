# Negative 12 V shunt sense routing

LTC4261 pin 14 connects to the element-facing side of N_R86 pin 2 and the existing N_Q2 pin 3 force connection. Its 0.245 mm trace runs 17.77 mm across F.Cu, In5.Cu and B.Cu through three 0.60/0.30 mm vias. Pin 13 has a separate pickup from the other shunt land. Its In2.Cu section measures 25.17 mm. [Pin 14 geometry](geometry.json) · [Pin 13 geometry](vee-geometry.json)

The saved layout reduces 271 opens to 270. Removing the pin 14 escape or any of its three vias individually restores every physical pad group of the pin 13 layout. The smallest measured clearance from the added pin 14 or rerouted control copper to another net’s pads, tracks and vias is 0.210 mm. The closest new pin 14 drill edge is 0.434 mm from an SMD land. [Pad groups](native.json) · [Four independent cuts](cuts.json) · [Local copper measurements](local-clearance.json)

The projected loop area, using straight closures at the route ends, is 39.86 mm² for the three-via pickup and 104.57 mm² for the two-via candidate. These are geometric estimates. [Route comparison](coupled-comparison.json)

The patch targets the power board with SHA-256 `757939f0abecf35e58f661e1b41b04bba5a66068e1e8cfe4de12d3c114c45feb` and reproduces the pre-refill study with SHA-256 `c7114a0dda791ef8150057bde55602fd2fb6617d0ecf4e615bddaebe3e40b35c`. [Board patch](paired.patch)

At 1 A, the 0.06 mm DC mesh gives a pin 14 pickup offset of 0.062 mV above its land and a pin 13 offset of 0.114 mV below its land. Together they add 0.176 mV to the measured differential, or 0.146% of the nominal 120 mV shunt drop. The model assumes 70 µm copper at 85 °C and unloaded pickups. Package, solder, resistor tolerance and switching transients require separate measurement. [Two-mesh DC comparison](differential.json)

After whole-board refill, all six pickup sections have full-width ground coverage outside their own terminal clearances. KiCad reports 270 opens, 0 geometric findings and 0 schematic-parity differences on the revision 649 trial. [Refilled reference geometry](refilled-reference.json) · [Whole-board DRC](refilled-drc.json)

The trial against revision 650 also examines the back-layer controller return around the new pin 14 via. [Full refill and return-width measurements](power-650-review/README.md)
