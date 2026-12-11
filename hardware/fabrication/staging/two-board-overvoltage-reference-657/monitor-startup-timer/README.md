# Rail monitor startup timer

M_R112, the 100 kΩ startup timing resistor, now sits on the back of the board near M_U7. The route from M_U7 pin 4 to M_R112 pin 2 measures 7.024 mm. A 2.239 mm branch feeds M_R112 pin 1 from V3V3_IO. The 0.40 mm rail at the former resistor site now joins directly across the old land. KiCad reopens with 234 missing connections. Every other physical pad group matches the 235-open parent. [Editable project](power_protection.kicad_pro) · [Copper and connectivity](candidate.json) · [Independent tests on both vias](cuts.json)

The resistor body clears the board outline and holes by 0.740 mm and the nearest back-side courtyard by 3.632 mm. The edited copper clears foreign copper by 0.208880 mm or more. [Assembly placement](placement.json) · [Copper clearance](clearance.json)

All 2,106 via drills clear the surface-mount lands. The four plotted mask and paste layers have a minimum drill-edge clearance of 0.105 mm, and the Excellon export matches all 2,312 native holes. Full zone refill, reference-plane comparison and DRC are pending on this stage. [Via lands](lands.json) · [Film openings](openings.json) · [Drill export](drill-export.json)
