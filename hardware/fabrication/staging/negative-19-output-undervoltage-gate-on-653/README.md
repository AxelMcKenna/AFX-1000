# Negative 19 V output undervoltage gate

The monitored output at N_U15 pin 2 now reaches N_U43 pin 1. The 48.71 mm branch uses 0.21 mm traces and five conventional 0.60 mm vias with 0.30 mm drills. A local reroute preserves the N19_OUTPUT_QUALIFIED connection at its original width. The minimum interior bend across the added copper is 149.6°. On revision 653, native board reload verifies 264 to 263 opens and preserves all other physical pad groups. [Exact copper edit and connectivity](route.json) · [Parent board](../two-board-negative-translator-supplies-653/power_protection.kicad_pcb)

The minimum measured gap to fixed foreign copper is 0.204 mm. Via drill edges clear pad openings by at least 0.150 mm. Final plane refill, return-path measurements and whole-board design-rule checks are pending. [Clearance measurements](clearance.json)

On the regulator trial with the analog output monitor, the same gate connection reduces 249 opens to 248 on native reload. Measuring the combined fixed copper gives 0.204 mm minimum foreign clearance. Via drill edges clear pad openings by at least 0.150 mm. All other physical land groups match the 249-open parent. After all 540 zones were refilled, the saved board reopened with 248 opens and every physical land group preserved. Full DRC on the refilled board is pending. [Combined refill](integrated-refill.json) [Integration checks](integration.json) · [Parent monitor route](../power-fan-voltage-window-watchdog/analog-monitor-connectivity.json)

Open the [editable 248-open regulator project](regulator/power_protection.kicad_pro) to inspect the combined routing before full refill. Its schematic, libraries and design rules match the 253-open parent project.
