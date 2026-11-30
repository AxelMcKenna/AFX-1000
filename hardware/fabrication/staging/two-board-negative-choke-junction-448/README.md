# Negative converter output choke

Two 0.30 mm through drills connect the output pad of P_L8 to the RAW_N17 reservoir group at P_C56. The front copper is 0.60 mm wide. The rear 0.80 mm trace passes through both vias and meets the existing copper at both original endpoints.

KiCad verified the pad-group join and reproduced the copper fills. The power board has 566 remaining opens, zero geometry violations and zero schematic parity issues. The schematic retains two ERC warnings. [Junction geometry](junction.json) · [Native connectivity](connectivity.json) · [Ground coverage](plane-review.json) · [DRC](drc.json)
