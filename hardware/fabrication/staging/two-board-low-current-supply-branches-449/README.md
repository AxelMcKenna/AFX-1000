# Fan and rail-monitor supply branches

Three 0.60 mm branches join the fan supply bypass capacitors F_C11 and F_C15, the RAW5 receiving circuit at N_R95, and the digital supply divider inputs at E_R132 and M_R88. Each uses two 0.30 mm through drills. Component positions are unchanged.

| Net | Joined pads | Trace length (mm) |
| --- | --- | ---: |
| PWR_5V_DIG_SRC | F_C11:1 to F_C15:1 | 5.70 |
| PWR_NF_RAW5 | N_C97:1 to N_R95:1 | 31.09 |
| PWR_5V_DIG | E_R132:1 to M_R88:1 | 23.64 |

KiCad verified all three pad-group joins, reproduced the zone fills, and reported zero geometry or schematic parity findings. There are 563 remaining power-board opens. The unchanged schematic has two existing ERC warnings. [Connectivity](connectivity.json) · [Placement](component-placement.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
