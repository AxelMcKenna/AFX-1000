# Negative feedback via clearance at the input bus

The feedback via, 1 V reference via and ground stitching via now clear the 4.400 mm shared `PWR_MODULE_FEED_IN` bus on In2.Cu. KiCad reproduced the parent’s filled input copper across a 4.0 × 6.0 mm area around the three vias. All 401 transverse measurements at 0.010 mm intervals retain the full 4.400 mm width. [Filled input-bus comparison](input-bus.json) · [Editable project](power_protection.kicad_pro) · [Exact copper changes](bus-delta.json)

The LT3471 channel 2 feedback path is 8.95 mm long, with one 0.30 mm through drill. A ground via connected to FB2N sits 0.931 mm from the feedback via. A targeted fill backs the complete widths of both feedback segments, the 1 V trace and both inductor input traces outside their terminal clearances. The front feedback trace clears the conservative inductor body by 0.475 mm. On the reverse side, 2.736 mm passes behind the body with continuous adjacent In6 ground. The changed feedback/reference copper is at least 1.700 mm from same-layer switching copper. The minimum clearance to other fixed copper is 0.227114 mm. [Electrical topology](topology.json) · [Loop geometry](loop-geometry.json) · [Local ground fill](fast-reference.json) · [Clearance](clearance.json)

KiCad retains 220 missing connections. Removing the feedback via reproduces the original 221-connection pad groups. Every exported via drill clears both mask and paste faces by at least 0.105 mm. The three moved vias have a minimum individual clearance of 0.203 mm to the plotted openings. All 2,353 Excellon hits match the native board. [Pad groups](native.json) · [Cut and reinsert](cut.json) · [All openings](openings.json) · [Moved via apertures](moved-via-openings.json) · [Drill export](drill-export.json)

Native design-rule checking on a downstream replay found two intersecting same-priority In1 ground-zone pairs here. This intermediate layout is retained for reproducing the input-bus correction. [Parent layout](../README.md) · [Independent 224-to-223 replay](independent-replay/README.md)

[Feedback ground-zone correction](feedback-ground-zones/README.md) resolves the two intersecting In1 zone pairs and verifies the regulator return copper.

The complete native refill preserves 220 missing connections. DRC found the two feedback-region In1 zone intersections and the inherited N_C2/H_NEW8 courtyard overlap, with zero schematic-parity findings. [Native refill](refill.json) · [Complete DRC](full-drc.json) · [Filled reference and supply review](filled-reference.json)
