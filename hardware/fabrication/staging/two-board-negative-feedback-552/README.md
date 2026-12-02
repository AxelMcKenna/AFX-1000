# Negative 19 V regulator feedback resistor

P_R35 moved to the back of the power board alongside controller P_U6. A 10.38 mm long, 0.20 mm wide trace joins pad 2 to the feedback network at P_C49. It stays on B.Cu with an adjacent In6.Cu ground reference. P_R35 pad 1 still needs its connection to P_R34. [Route](layout.json) · [Ground coverage](trace-reference.json)

Cutting the new trace at the resistor in a board copy disconnects P_R35 from the feedback input at P_U6 pin 2. The minimum projected gap to the checked switching copper is 8.71 mm. [Cut test and switching nets](feedback-cut.json)

The closest modeled body is P_C54, 0.26 mm away. The underside height envelope includes both the mirrored front-side allowance for P_R35 and the allowance for an identical back-mounted footprint. Installed housing fit and regulator performance still require verification. [Component placement](component-placement.json) · [Paired placement](placement.json)

KiCad reproduced the saved copper fills. The power board has 377 open connections, zero geometry or schematic-parity violations, and two inherited ERC warnings. [Connectivity](connectivity.json) · [DRC](drc.json) · [ERC](erc.json) · [Mask and paste](openings.json)
