# Left adc buffer trial 01

Engineering trial based on [native-routes-109](../native-routes-109/). Fabrication selection remains with the parent revision.

The left ADC buffer now connects A_U103 pin 1 to A_R101 pin 1. A_R101 and A_R103 exchange positions and share the same feedback node on pin 2. The buffer uses an existing via and approximately 68.8 mm of new trace. The two resistor bodies exchange identical envelopes, preserving their 0.31 mm body gap. The adjacent ground planes cover all seven changed trace sections outside terminal via clearances. The new antipads reduce ground overlap under two existing same-net copper features by 0.101 mm² and 0.050 mm². Return paths at layer changes and analog coupling still need review. The remaining 19 opens cover the serial link and LED outputs. Schematic parity still flags the missing A_U201 footprint.

KiCad found zero board-rule violations. Native named-pad connectivity and a fresh zone refill confirm the intended connection. Mask and paste measurements are recorded in openings.json.
