# Negative output comparator window

The −19 V undervoltage divider now reaches N_U15 pin 5. The receiver via on the adjacent overvoltage input also moves. Cutting and restoring the new via reproduces every parent and child pad group. KiCad reports 203 open connections. [Editable project](power_protection.kicad_pro) · [Pad groups](native.json)

Minimum measured changed-to-fixed copper clearance is 0.207 mm. Minimum drill-edge clearance to mask or paste openings is 0.11669 mm on the front and -0.02500 mm on the back. The rear result includes a 0.025 mm P_C11 overlap. The following reference-via revision corrects it. [Copper clearance](clearance.json) · [Four plotted films](openings.json) · [Excellon verification](drill-export.json)

This engineering checkpoint has pending whole-board refill, strict design-rule and return-field verification.

[Boost reference via clearance](reference-via-clearance/README.md) records the next checked engineering checkpoint.

Across the three comparator sense nets, the nearest routed regulator switch node is 17.03 mm away in XY projection. The nearest measured monitor or fan clock is 15.95 mm away. The survey includes native pad, track and via copper on all layers and the full outlines of assigned zones. [Switch-node and clock separation](switch-separation.json)
