# Power reference and monitor connections

Each 0.20 mm branch joins two existing pad groups. KiCad verified all 5 joins and reproduced the saved zone fills. The remaining power-board count is 633 open connections. [Connectivity](connectivity.json) · [Route coordinates](layout.json)

| Net | Connected groups | Length in mm | Through vias |
| --- | --- | ---: | ---: |
| N12_OUT_UV_SENSE | N_U15:9 and N_R45:2 | 12.04 | 1 |
| E28_DIG_OUT_SENSE | E_R133:1 and E_R132:2 | 21.67 | 1 |
| PWR_N19_OV_SENSE | E_C27:1 and E_R52:2 | 36.38 | 1 |
| P03_REF5 | P_U21:6 and P_R240:1 | 40.06 | 2 |
| N19_OUT_OV_RMID | N_R30:1 and N_R29:2 | 48.26 | 2 |

The adjacent ground pours cover the traces outside their terminal and via clearances. The layer changes have ground vias within 2.50 mm. The board has zero geometry or schematic parity findings and two existing isolated-reference ERC warnings. [Ground coverage](plane-review.json) · [DRC](drc.json) · [ERC](erc.json) · [Placement](placement.json)
