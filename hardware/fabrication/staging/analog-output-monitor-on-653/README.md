# Analog output monitor on power revision 653

The comparator output at E_U18 pin 14 now reaches E_U39 pin 3. The 39.93 mm route uses two conventional 0.60 mm through vias with 0.30 mm drills and has a minimum included bend angle of 114.0 degrees. [Route geometry](route.json)

The existing 2.5 V supply trace remains 0.40 mm wide. Its length increases from 1.518 mm to 1.900 mm. The longest neighboring parallel run within 0.50 mm is 6.06 mm alongside E28_OUT_ARMED. [Copper lengths](copper-lengths.json) · [Parallel traces](parallelism.json)

Native refill reduces revision 653 from 264 open connections to 263. Every other physical land group is preserved. Cutting one added segment restores the original groups. KiCad reports zero copper or schematic-parity violations and the two existing isolated-reference ERC warnings. [Native refill](native-refill.json) · [Connectivity](connectivity.json) · [Cut test](channel-cut.json) · [DRC](drc.json) · [ERC](erc.json)

The two transfers lie 3.06 mm and 2.90 mm from their nearest ground vias. The refilled copper has 0.000000 mm of uncovered edited centerline outside the new plated terminals and 0.000000 mm of retained centerline loss across adjacent ground layers. The changed reference area under retained signal copper is 0.000000 mm². [Full-board reference comparison](reference-after-fill.json)

The closest measured foreign copper is 0.2044 mm from the edited copper. The new drill edges are at least 0.7845 mm from the measured pad openings. Across the board, all 1,957 through-via drills clear the plotted mask and paste openings. KiCad exported 2,163 drill hits. [Copper clearances](clearance.json) · [Land contacts](lands.json) · [Gerber openings](mask-paste.json) · [Drill export](drill-export.json)

The patch applies to a copy of the revision 653 board. From a copy of the complete 653 project directory, run `patch --batch --fuzz=0 power_protection.kicad_pcb < /path/to/routing.patch`. The resulting board SHA-256 before refill is `e4b47718b397a748942c4e3c1a58c05b0f002d1dcc79076dff25be853dc5a5d2`. The measurements use the strict KiCad project settings with SHA-256 `5838c3003cfcf80e36a1bf6575baa8b24d4654abeaeafe77576af900ddefb10b`. [Routing patch](routing.patch) · [Base design](../two-board-negative-translator-supplies-653/power_protection.kicad_pcb) · [Verified project settings](../two-board-negative-regulator-set-650/power_protection.kicad_pro)
