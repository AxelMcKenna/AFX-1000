# Negative 12 V distribution

A 0.68 mm supply trace connects the P_U11 output group to power connector P_J2 pin 5. A separate 0.24 mm trace from P_R43 pin 1 feeds the voltage monitor divider at P_R315 pin 2. The added supply copper has a modeled drop of 5.33 mV at 156 mA and 85 °C on the reference stack and 5.81 mV under the mixed-process assumptions. [Copper model](distribution-resistance.json)

KiCad verified both joins and preserved all other pad groups. The editable layout has 213 opens. The minimum measured clearance between newly routed copper and unrelated fixed copper is 0.205 mm. Seven local ground outlines extend the reference copper beside the supply and sense routes. Full-board refill, reference coverage, design-rule checks and regulator thermal verification are pending. [Editable project](power_protection.kicad_pro) · [Connectivity](partitions.json) · [Clearance measurements](clearance.json)

KiCad refilled 566 zones, saved and reopened the board, and preserved every pad group and all 213 opens. For the −12 V distribution and monitor feed, the longest centerline distance outside the bonded adjacent ground and modeled terminal clearances was 0.0061 mm. [Refill results](native-refill.json) · [Ground coverage by route section](refilled-reference.json)
