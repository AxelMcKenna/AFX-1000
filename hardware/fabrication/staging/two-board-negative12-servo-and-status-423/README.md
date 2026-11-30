# Negative 12 V servo and protection status connections

Each 0.20 mm branch joins two existing pad groups. KiCad verified all 2 joins and reproduced the saved zone fills. The remaining power-board count is 631 open connections. [Connectivity](connectivity.json) · [Route coordinates](layout.json)

| Net | Connected groups | Length in mm | Through vias |
| --- | --- | ---: | ---: |
| N12_DRIVE | P_U6:7 and P_R42:1 | 26.25 | 0 |
| E28_NORMAL_OK | E_U22:8 and E_U27:8 | 32.44 | 3 |

The adjacent ground pours cover the traces outside their terminal and via clearances. The layer changes have ground vias within 2.50 mm. The board has zero geometry or schematic parity findings and two existing isolated-reference ERC warnings. [Ground coverage](plane-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
