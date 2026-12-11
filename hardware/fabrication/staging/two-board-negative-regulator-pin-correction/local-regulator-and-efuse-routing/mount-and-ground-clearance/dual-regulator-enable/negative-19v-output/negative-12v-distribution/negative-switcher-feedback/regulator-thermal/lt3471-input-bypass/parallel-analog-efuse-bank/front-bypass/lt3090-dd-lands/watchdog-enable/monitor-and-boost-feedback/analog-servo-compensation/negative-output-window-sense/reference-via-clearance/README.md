# Boost reference via clearance

The reference via at P_C11 moves 0.15 mm. KiCad reconnects the same physical pad groups. The move clears both rear openings. KiCad reports 203 open connections. [Editable project](power_protection.kicad_pro) · [Pad groups](groups.json)

Minimum measured changed-to-fixed copper clearance is 0.216 mm. Minimum drill-edge clearance to mask or paste openings is 0.11669 mm on the front and 0.10500 mm on the back. All four films have zero drill intersections. [Copper clearance](clearance.json) · [Four plotted films](openings.json) · [Excellon verification](drill-export.json)

This engineering checkpoint has pending whole-board refill, strict design-rule and return-field verification.

[Negative 12 V overvoltage sense](negative-12v-overvoltage-sense/README.md) records the next checked engineering checkpoint.

## Complete native refill

KiCad reopened the fully refilled board with 203 remaining connections and the same physical pad groups. DRC records 0 geometry findings and zero schematic-parity mismatches. The parent comparison found no new geometry findings. [Refill identity](native-refill.json) · [Refilled copper](native-refill.patch.gz) · [Full DRC](full-drc.json) · [Refilled references](field.json)
