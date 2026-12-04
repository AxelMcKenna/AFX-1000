# Negative 12 V source undervoltage gate

The source monitor at N_U14 pin 7 reaches N_U43 pin 4 on the standalone revision 653 layout. The 51.30 mm route uses 6 conventional 0.60 mm vias with 0.30 mm drills. Three neighboring signals retain their endpoints and widths. Native reload verifies 264 to 263 opens and the expected physical pad groups. The minimum measured spacing to foreign fixed copper is 0.206 mm. The minimum drill-edge clearance to a pad opening is 0.212 mm. [Exact copper edit and connectivity](route.json) · [Clearance measurements](clearance.json)

This route and the negative 19 V output monitor use 4 shared via locations in their separate trials. Integrating both signals requires rerouting through the occupied corridor. The 248-open regulator layout includes the 19 V monitor. [Combined regulator project](../negative-19-output-undervoltage-gate-on-653/regulator/power_protection.kicad_pro)
