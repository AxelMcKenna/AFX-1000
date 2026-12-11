# Bias monitor interlock

M_U11 pin 8 now drives the BIAS_OK input at M_U12 pin 4. Both devices are SN74LVC08A gates. A local change to the neighboring ANALOG_WINDOWS_OK escape preserves its original ground-referenced via and makes room at M_U12. KiCad reports 198 opens. Cutting the new signal via restores the exact 199-open parent groups. Reinstalling it restores the new connection. [Editable KiCad project](power_protection.kicad_pro) · [Layout changes](candidate.json) · [Connectivity](design-groups.json)

The changed copper clears other fixed nets by at least 0.211 mm. All 2,407 drilled holes match the Excellon export. The four mask and paste films have at least 0.105 mm of drill-edge clearance. Screening against the preceding ground fill found full-width adjacent reference coverage outside terminating via clearances on all six changed paths. Full-board refill, retained return-path comparison, DRC, remaining routing and operating tests are pending. [Fixed copper](clearance.json) · [Manufacturing films](openings.json) · [Drills](drill-export.json) · [Initial reference check](candidate-review.json)

The inherited protected monitor feeder removes adjacent ground beneath 21 existing trace sections. This layout requires the same feeder correction. [Parent return-path comparison](../refill-fields.json)

The analog eFuse input feeder is connected in a subsequent 197-open working layout. [Input routing and validation](analog-efuse-input/README.md)

KiCad refilled all 600 zones. Saving and reopening preserved the exact 198-open pad groups. Strict DRC reports 0 other rule findings, 0 schematic-parity findings and 0 ignored checks. Comparing the refilled candidate and parent over the bias interlock routing area gives 0.00000 mm uncovered centerline, 0.00000 mm² uncovered route width and 1 retained trace sections with a decrease in adjacent ground area. [Refill](native-refill.json) · [Ground comparison](refill-fields.json) · [Strict DRC](full-drc.json)
