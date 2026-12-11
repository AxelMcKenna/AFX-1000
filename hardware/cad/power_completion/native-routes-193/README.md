# AFX-1000 power and protection board

**193 open connections.** This editable KiCad project includes the board, matching schematics, design rules, symbols and footprints. The corrected digital undervoltage trace clears the neighboring 5 V bypass via. KiCad preserved 193 open connections across a complete refill and reload, with zero other DRC violations, zero schematic-parity findings and zero ignored checks. Manufacturing verification remains pending. The layout remains under engineering review.

The regulated 5 V load-side bulk capacitor E_C20 pin 1 now feeds the existing M_R73 and M_R80 window-monitor divider inputs. The 0.26 mm sense trace terminates at the bulk capacitor and carries the divider current. Completing the high-current output bus remains a separate routing task. This connection uses 59.95 mm of copper and five through vias. The minimum measured fixed copper clearance is 0.207 mm and the new drills clear component mask and paste openings by at least 0.397 mm. Cutting a new via restores every parent pad group and reinstalling it gives the same 193-open set. [Pad groups](design-groups.json) · [Route](candidate.json) · [Clearance](clearance.json)

This board includes the TDK 0402 comparator bypass and local amplifier bypass, analog eFuse input stud, revised negative-bias filter, 2.5 V reference divider, digital undervoltage output and P_R47 thermal-interface clearance. Seven other component courtyards intersect the translated thermal-interface area. Return coverage along the earlier monitor supply feeder and regulator thermal margins remain open. [Integration checks](integration) · [KiCad project](power_protection.kicad_pro)

[Full-board refill](native-refill.json) · [DRC](drc.json) · [Sense-route return coverage](refill-fields.json)

[Corrected board refill](clearance-refill.json) · [Revised trace](clearance-repair.json)
