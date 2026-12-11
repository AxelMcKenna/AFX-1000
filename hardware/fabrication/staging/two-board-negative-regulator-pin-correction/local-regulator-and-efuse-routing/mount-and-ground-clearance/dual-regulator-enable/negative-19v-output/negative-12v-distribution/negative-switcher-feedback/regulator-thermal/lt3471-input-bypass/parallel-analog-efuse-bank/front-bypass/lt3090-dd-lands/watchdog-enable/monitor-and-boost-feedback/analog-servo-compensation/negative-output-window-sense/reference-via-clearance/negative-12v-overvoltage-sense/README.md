# Negative 12 V overvoltage sense

The −12 V overvoltage divider N_R48 now reaches N_U15 pin 10. Cutting and restoring its sense via reproduces every parent and child pad group. Three local analog-ground areas border the In4 trace. KiCad reports 202 open connections. [Editable project](power_protection.kicad_pro) · [Pad groups](native.json)

Minimum measured changed-to-fixed copper clearance is 0.209 mm. Minimum drill-edge clearance to mask or paste openings is 0.11669 mm on the front and 0.10500 mm on the back. All four films have zero drill intersections. [Copper clearance](clearance.json) · [Four plotted films](openings.json) · [Excellon verification](drill-export.json)

This engineering checkpoint has pending whole-board refill, strict design-rule and return-field verification.

Across the three comparator sense nets, the nearest routed regulator switch node is 17.03 mm away in XY projection. The nearest measured monitor or fan clock is 13.14 mm away. The survey includes native pad, track and via copper on all layers and the full outlines of assigned zones. [Switch-node and clock separation](switch-separation.json)

## Comparator return-field finding

The −12 V overvoltage sense trace on In4 has 0.813 mm of centerline without adjacent ground. Its copper removes 2.874 mm of adjacent reference under the retained N12_ARM_CONDITIONED trace on In3. The adjacent fault-control trace also loses 0.000785 mm² of edge coverage. The region requires a routing or reference-plane correction before layout sign-off. KiCad measured the independent 205-open board. Its pin-10 sense, fault-control and three ground-zone objects are byte-identical to those on this cumulative board. The cumulative field check is still running. [Native field measurements](parallel-return-field-finding.json)
