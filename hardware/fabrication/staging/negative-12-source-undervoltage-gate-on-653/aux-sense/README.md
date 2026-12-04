# Negative source monitor with auxiliary sense routed

The regulator study now includes the auxiliary sense input and both negative-rail undervoltage monitors. KiCad reopened the combined board with 246 opens. N_U14 pin 7 and N_U43 pin 4 now share copper. All other physical pad groups match the 247-open auxiliary-sense layout. The new copper measures at least 0.209 mm from other fixed copper. The minimum spacing from a new drill edge to a pad opening is 0.212 mm. 

Apply the [auxiliary-sense edit](../../negative-19-output-undervoltage-gate-on-653/aux-sense/README.md) to the [248-open regulator project](../../negative-19-output-undervoltage-gate-on-653/regulator/power_protection.kicad_pro) before applying [the negative source monitor patch](source-uv.patch) with <code>patch -p1</code> from the board directory. The connectivity report records the parent and result hashes. [Connectivity](connectivity.json) · [Clearance](clearance.json)

KiCad refilled all 540 copper zones and reopened the saved board with 246 opens. Every physical pad group matched the board before refill. [Independent refill report](native-refill.json)

The full-board design-rule check on the refilled board found 246 opens, zero other violations, zero schematic differences and zero ignored checks. [Native DRC](full-drc.json)
