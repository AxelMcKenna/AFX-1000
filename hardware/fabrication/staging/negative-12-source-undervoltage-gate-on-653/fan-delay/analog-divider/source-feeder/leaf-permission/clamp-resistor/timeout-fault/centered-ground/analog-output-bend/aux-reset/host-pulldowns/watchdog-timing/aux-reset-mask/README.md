# Auxiliary supervisor reset solder-mask margin

The reset via beside E_U19 pin 6 moved 0.078 mm, bringing the three attached traces to the new via center. The smallest drill-edge clearance on either face’s plotted mask and paste increased from 0.071419 mm to 0.105000 mm. The revised copper clears adjacent foreign copper by at least 0.203075 mm. [Editable project](power_protection.kicad_pro) · [Copper clearance](clearance.json) · [Mask and paste plots measured](openings.json)

KiCad found identical physical pad groups on the 236-open watchdog-timing parent and after the change. All 2,105 through vias clear the surface-mount lands. The Excellon output reproduces all 2,311 holes. Whole-board copper refill and DRC are pending for this stage. [Exact copper change and native comparison](delta.json) · [Via lands](lands.json) · [Drill export](drill-export.json) · [Watchdog-timing parent](../README.md)
