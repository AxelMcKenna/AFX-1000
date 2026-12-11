# Boost reference via clearance

This revision moves the 0.65 mm reference via at P_C11 by 0.15 mm and adjusts the ends of its two 0.20 mm traces. The plated drill stays at 0.30 mm. On the parent board the drill overlapped the P_C11 pin 1 backside mask and paste openings by 0.025 mm. The new plots show zero drill intersections on all four mask and paste films. The smallest drill-edge gap across the board is 0.105 mm. Minimum changed-to-fixed copper clearance is 0.216 mm. [Editable board](power_protection.kicad_pcb) · [Copper clearance](clearance.json) · [Plotted openings](openings.json) · [Excellon verification](drill-export.json)

Native KiCad connectivity retains 204 opens and all physical pad groups. Board-wide DRC, remaining routes and thermal verification are pending. [Connectivity](groups.json) · [Changed coordinates](candidate.json)

Full-board KiCad refill preserved all pad groups across 586 zone and rule-area objects. The reloaded layout has 204 open connections. Strict DRC recorded 0 other rule findings, 0 schematic-parity differences and 0 ignored checks. [Full-board DRC](full-drc.json) · [Refill and board hashes](native-refill.json)
