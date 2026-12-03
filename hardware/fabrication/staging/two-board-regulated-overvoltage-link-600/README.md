# Regulated-rail overvoltage status

The regulated 5 V overvoltage status signal now connects the groups containing E_R76 pin 1 and E_U37 pin 3. The added copper measures 116.52 mm. The five through-via transitions have bonded ground connections within 2.52 mm. Each section has ground coverage outside its terminal antipads. [Route](layout.json) · [Ground returns](ground-corridor-0.json)

Opening one trace restores the preceding pad groups. KiCad reports 321 remaining open connections, zero geometry or schematic-parity violations, and two existing ERC warnings. [Cut test](monitor-cut-0.json) · [DRC](drc.json) · [Connectivity and refill](connectivity.json)
