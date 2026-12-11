# Comparison with the selected revision 656 power board

KiCad matched all 3,481 electrically assigned physical lands. Every previously connected group remains connected. The watchdog timing layout joins 21 additional groups and has 236 open connections, compared with 257 on revision 656.

The [placement check](placement.json) covers all 26 footprints whose position, orientation or mounting face changed. Their transformed lands match the native PCB positions to within 0.000001 mm. The moved courtyards clear other components on the same face. Their captured bodies clear the board edges, holes and modeled material at overlapping heights. The [paired mechanical capture](capture.json) records the revised receiving envelopes alongside signal revision 135. Component heights, harness fit and operational thermal qualification remain provisional.

[Board identities and joined pad groups](comparison.json) · [Editable board](../power_protection.kicad_pro)
