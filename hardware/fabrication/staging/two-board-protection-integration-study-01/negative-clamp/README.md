# Negative 12 V gate clamp return

The TLP4590AF clamp output at N_U11 pin 6 now connects directly to the source land of N_Q2. The 44.21 mm branch uses 0.215 mm copper and four through-vias with 0.30 mm drills. Its first transfer clears the N19 bias-valid trace on In3. The minimum clearance to other fixed copper across all layers is 0.220 mm. The smallest interior bend is 147.8°. [Copper edit](edit.json)

KiCad counts 256 opens on the combined trial. Independently removing the source escape or last transfer restores the exact parent land groups and 257 open connections from the preceding ramp layout. Each routed section has full-width reference coverage outside terminal and via clearances. Native pad-aperture geometry gives a minimum drill-edge clearance of 0.450 mm at the four new holes. Whole-board refill, design-rule checks and manufacturing verification remain pending. [Measurements](checks.json) · [Parent ramp layout](../negative-ramp/README.md)

N_U11 discharges the MOSFET gate through the 220 Ω N_R13 resistor. At 85 °C, 35 µm trace copper and four full 1.6 mm barrel traversals with 25 µm plating give an estimated 0.133 Ω for the new source branch, or 0.060% of N_R13. Switching transients and process tolerances remain unverified. [Resistance assumptions and results](clamp-resistance.json)
