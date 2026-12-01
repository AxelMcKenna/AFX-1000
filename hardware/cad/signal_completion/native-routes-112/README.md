# Signal board routing revision 112

Five parallel 5 V copper paths link existing supply vias and terminals near the digital input. With each LED header drawing 96 mA, the highest modeled board drop falls from 6.09 to 5.27 mV on the 0.20 mm mesh and from 5.75 to 5.12 mV on the 0.15 mm mesh. The model assumes 18 µm copper at 20 °C and excludes connector and cable impedances. Loaded hardware verification remains open. [Supply comparison](supply-comparison.json) · [Track geometry](layout.json)

The added copper uses the front, In3 and In5 layers. Where the adjacent ground plane has an opening underneath, that opening falls within a same-supply land or its 0.27 mm clearance envelope. All existing ground-reference copper and all named pad groups are preserved. Placement, mounting holes and outline match the previous revision. [Return coverage](rail-reference.json) · [Refill and connectivity](native-review.json) · [Placement](placement.json)

KiCad reports 18 open connections, zero geometry violations and zero schematic ERC violations. The missing ES9292QPRO land pattern at A_U201 remains a schematic parity issue. [DRC](drc.json) · [ERC](erc.json) · [Previous LED routing](../native-routes-111/README.md)
