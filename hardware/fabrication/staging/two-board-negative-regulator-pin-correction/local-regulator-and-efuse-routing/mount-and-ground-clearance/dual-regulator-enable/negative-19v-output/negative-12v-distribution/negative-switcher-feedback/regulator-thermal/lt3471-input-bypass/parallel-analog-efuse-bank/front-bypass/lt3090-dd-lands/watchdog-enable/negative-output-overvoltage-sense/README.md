# Negative-output overvoltage sense

The −19 V overvoltage sense resistor N_R32 now reaches N_U15 pin 6. Moving N_R48 to the end of its existing inverter branch provides escape space on the underside of the comparator. Its input remains physically joined to N_U13 pin 7, N_R41 and N_R45. The 0.20 mm signal path runs 1.593 mm on the front, 9.927 mm on In3 and 1.027 mm on the back. Removing the comparator-end via restores every original pad group and 208 open connections. Reinserting it reproduces the 207-connection board. [Editable project](power_protection.kicad_pro) · [Physical pad groups and cut](native.json) · [Exact native geometry](ledger.json)

This board uses the as-routed 208 parent from a9287b03. The adjacent project contains its regional refill from d8451434. Both parents retain 208 open connections. The lineage records both board hashes. [Source lineage](lineage.json) · [Parent as-routed connectivity](../as-routed-partitions.json) · [Parent refilled connectivity](../local-partitions.json)

The In4 guard connects to two existing through ground vias, 1.245 mm and 2.100 mm from the signal transitions. Each contacts In1, In4 and In6. The selective refill covers all three signal centerlines. A 0.000194 mm² edge of the In3 signal and 0.002043 mm² of each of two existing watchdog conductors lack adjacent ground compared with the intended coverage. The receiver-end via is under refinement. [Filled copper and measured differences](selective-reference.json) · [Ground outline and contacts](guard.json)

The minimum changed fixed-copper clearance is 0.2088 mm. The nearest new drill edge clears a pad or stencil opening by 0.165 mm. The full-board plotted minima are 0.120 mm on the front and 0.105 mm on the back. N_R48 clears the nearest captured body by 0.925 mm and the neighboring courtyard by 0.935 mm. [Copper clearance](clearance.json) · [Chassis fit](mechanical.json) · [Mask and paste](openings.json) · [Drill export](drill-export.json)

[Receiver via and watchdog return](receiver-via-reference/README.md) records the next verified comparator geometry.

## Complete native refill

KiCad reopened the fully refilled board with 207 remaining connections and the same physical pad groups. DRC records 0 geometry findings and zero schematic-parity mismatches. The parent comparison found no new geometry findings. The previously measured narrow reference edges remain documented in the field comparison. [Refill identity](refill.json) · [Refilled copper](native-refill.patch.gz) · [Full DRC](full-drc.json) · [Refilled references](full-reference.json)
