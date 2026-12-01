# Signal board routing revision 111

LED output 54 now connects driver D_U3003 pin 11 to D_J3005 pin 7. Two reused vias carry LED outputs 54 and 55. The clock uses two existing transitions. KiCad 10.0.8 reproduced the saved zone fill and confirmed the intended join while preserving the other named pad groups. There are 18 open connections, zero geometry violations and zero schematic ERC violations. Missing codec footprint A_U201 remains a schematic parity issue. [Native connectivity](native-review.json) · [KiCad DRC](drc.json)

The layout keeps the parent footprint positions, board outline and mounting holes. On the LED 54 front trace, 0.000131 mm² extends beyond the ground coverage and terminal clearance used in the reference check. None of the retained unrelated copper lost reference overlap. The nearest ground via spanning the reference layers at the new transition is 1.84 mm away. [Ground coverage and transitions](reference-review.json) · [Placement comparison](placement.json)

With each of four headers drawing 96 mA, the largest estimated copper drop on the 0.20 mm mesh increased from 4.93 to 6.09 mV. The 0.15 mm mesh gives 5.75 mV for the revised layout. These estimates assume 18 µm copper and exclude connector and cable impedance. Loaded supply verification and the remaining routing are pending. [Supply comparison](supply-comparison.json)
