# Negative source monitor with auxiliary sense routed

On this regulator layout, E_U19 senses the auxiliary supply, N_U15 senses negative 19 V output undervoltage, and N_U14 pin 7 reaches N_U43 pin 4 for negative 12 V source undervoltage. Native board reload reports 246 open connections, down from 247, and confirms the intended N_U14 connection while preserving every other physical pad group. The exact edit reproduces the candidate byte for byte. Local clearance, copper refill and full-board DRC are pending for this combined layout.

Apply the [auxiliary-sense edit](../../negative-19-output-undervoltage-gate-on-653/aux-sense/README.md) to the [248-open regulator project](../../negative-19-output-undervoltage-gate-on-653/regulator/power_protection.kicad_pro), then apply [the source monitor patch](source-uv.patch) using `patch -p1` in the board directory. [Pad groups](connectivity.json) · [Replay hashes](replay.json)
