# Protection logic and undervoltage monitor inputs

All four nets in the table are fully connected. The −12 V undervoltage monitor now joins the divider and filter to comparator M_U2 pin 9. Its 0.24 mm trace passes at least 11.21 mm from the surveyed switch, gate and clock copper. [Connected pads](branch-connectivity.json) · [Switch-node spacing](switch-spacing.json)

| Net | From | To | Length (mm) | Through vias |
| --- | --- | --- | ---: | ---: |
| /N_negative_startup_protection/N12_F_OUTPUT | N_U45:13 | N_U39:11 | 115.13 | 5 |
| /N_negative_startup_protection/N19_ARM_Q | N_U50:1 | N_U28:2 | 81.79 | 5 |
| /N_negative_startup_protection/N19_BIAS_RESET_N | N_U19:3 | N_R66:2 | 72.08 | 4 |
| /M_rail_monitor/N12_UV_SENSE | M_C13:1 | M_R42:2 | 31.81 | 2 |

Adjacent ground covers the new traces outside their terminal clearances. On In1.Cu the refill removes 0.000024 mm² of ground beneath the edge of the existing N19_INTVCC track. Its centerline retains its previous ground coverage. On In5.Cu the N12_F_OUTPUT route removes 0.0102 mm² of auxiliary ground beyond the clearance measurement boundary. The DC input pours are unchanged. [Trace references](trace-reference.json) · [Return widths](return-width.json) · [Refill coordinates](refill-fringe.json) · [Plane connectivity](reference-extension.json)

KiCad reproduced the saved fills and retained all previous pad connections. The power board has 404 opens, zero geometry or schematic parity violations and two inherited isolated-reference ERC warnings. All 1,691 via drills clear the plotted mask and paste openings by at least 0.1200 mm. [DRC](drc.json) · [ERC](erc.json) · [Paired placement](placement.json)
