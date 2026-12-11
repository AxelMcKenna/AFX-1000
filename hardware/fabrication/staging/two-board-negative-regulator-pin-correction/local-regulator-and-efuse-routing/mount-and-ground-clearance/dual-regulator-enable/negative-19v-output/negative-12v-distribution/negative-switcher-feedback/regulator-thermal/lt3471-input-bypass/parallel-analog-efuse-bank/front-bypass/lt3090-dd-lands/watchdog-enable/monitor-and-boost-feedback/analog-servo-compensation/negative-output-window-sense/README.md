# Negative output comparator window

The −19 V undervoltage sense resistor N_R28 connects to N_U15 pin 5. The sense path uses 0.20 mm copper and In5 between its two plated transitions. The nearby GLOBAL_VALID branch retains its 0.20 mm width through a short backside detour. Cutting the sense via restores every parent pad group. The adjacent negative overvoltage input remains connected to N_R32. This replay includes the receiver via adjustment, both corrected regulator footprints, the positive-boost feedback network, and the analog servo compensation networks. The closest regulator switch-node copper is 17.03 mm away in projection. [Switch and clock separation](switch-separation.json) KiCad reopens the new board with 203 connections remaining. [Editable project](power_protection.kicad_pro) · [Pad groups and cut](native.json) · [Native geometry](ledger.json)

Local changed fixed copper clears foreign copper by at least 0.207 mm. The closest changed drill edge is 0.361 mm from a component mask or stencil opening. The inherited P_C11 opening overlaps the existing SW_REF_1V drill by 0.025 mm on the back. The four global film measurements reproduce the parent values. This stage requires the separate reference-via correction.  The selective fill found no loss of reference coverage on the retained conductors in the measured window. Each new signal centerline and its complete width have a ground reference outside the signal-terminal antipads. [Reference fields](selective-reference.json) · [Fixed copper](clearance.json) · [Plotted openings](openings.json) · [Excellon comparison](drill-export.json)

[Boost reference via clearance](reference-via-clearance/README.md) records the next checked engineering checkpoint.

## Complete native refill

KiCad reopened the fully refilled board with 203 remaining connections and the same physical pad groups. DRC records 0 geometry findings and zero schematic-parity mismatches. The parent comparison found no new geometry findings. [Refill identity](refill.json) · [Refilled copper](native-refill.patch.gz) · [Full DRC](full-drc.json) · [Refilled references](full-reference.json)
