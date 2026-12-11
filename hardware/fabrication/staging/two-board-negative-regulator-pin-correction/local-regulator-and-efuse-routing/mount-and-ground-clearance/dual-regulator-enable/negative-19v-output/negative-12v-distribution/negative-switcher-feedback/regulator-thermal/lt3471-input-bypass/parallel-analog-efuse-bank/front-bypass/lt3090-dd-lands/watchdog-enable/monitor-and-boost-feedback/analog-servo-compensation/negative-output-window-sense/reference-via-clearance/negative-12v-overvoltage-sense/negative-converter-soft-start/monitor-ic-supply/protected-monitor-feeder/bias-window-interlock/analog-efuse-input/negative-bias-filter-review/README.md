# Negative-bias filter placement review

On the 197-open eFuse input layout, M_U3 pin 10 joins the filter at M_R67 pin 2 and M_C23 pin 1. Removing the comparator escape via restores every parent pad group. Reinstalling it restores the 196-open candidate. The resistor and capacitor keep their pad UUIDs and schematic nets.

The ledger records the complete KiCad source objects before and after moving the two footprints, changing their traces and adding two local ground regions. The parent and candidate layout hashes appear in the verification record. Full-board refill, return coverage, drill and film checks on this combined layout are pending.

[Connectivity check](native.json) · [Changed routes and placement](delta.json) · [Board object changes](ledger.json)
