# Fan watchdog and health gate

The HEALTH_AND_WD output at F_U12 pin 4 reaches F_U13 pin 1 through 35.37 mm of 0.21 mm copper on the front and In5 layers. Each end has one conventional 0.60 mm via with a 0.30 mm drill. Three front-layer segments on MCU_HEALTH and HW_NOFAULT were replaced to open the two exits. The replacements retain their original widths of 0.22 mm and 0.20 mm. The smallest interior bend is 141.8°. [Exact route changes](route.json)

On power revision 653, KiCad verifies 264 to 263 open connections, with exactly the intended change to the physical pad groups. The minimum measured fixed-copper spacing for the added tracks and vias is 0.202 mm. The closest drill edge is 1.238 mm from a pad opening. The full copper refill, return-path review and full design-rule check remain pending. [Copper and drill measurements](clearance.json) · [Parent layout](../two-board-negative-translator-supplies-653/power_protection.kicad_pcb)

To reproduce the board from the parent, remove each recorded segment verbatim, trim the final board-closing parenthesis and append a newline, the added objects joined by newlines, and a final newline and closing parenthesis followed by a newline. The route record includes SHA-256 hashes for both boards.
