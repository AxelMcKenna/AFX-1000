# Negative 19 V regulator output and local bypass

The LT3090 output at P_U10 pins 9 and 10 now reaches the downstream negative 19 V supply group, including N_C13 pin 2. Two new through vias join the front and In5 sections. At the 25 mA design load and 85 °C, the new distribution copper contributes a modeled 0.491 mV drop for the reference stack and 0.553 mV under the mixed-process assumptions. The model covers only the added distribution path between taps. [Distribution path and stack assumptions](distribution-resistance.json)

The 10 µF input bypass P_C51 moves from (255.0, 138.6) to (262.4, 118.15) mm on the back. Two external vias connect the raw-input copper near the exposed pad. The digital enable escape shifts to clear the new bypass lands and vias. Both negative regulator SET connections use In2 beside In1 ground. Four local ground outlines extend the reference beneath the new distribution route. Full-board reference coverage, thermal performance and manufacturing verification are pending.

Native KiCad verified the intended output join and preserved every other pad group after the P_C51 move. The board has 215 open connections. The minimum measured spacing between changed copper and unrelated tracks, vias or pads is 0.204 mm. [KiCad project](power_protection.kicad_pro) · [Pad groups](partitions.json) · [Copper clearances](clearance.json)

KiCad refilled 559 zones, saved and reopened the board, and preserved every pad group and all 215 opens. For the −19 V distribution, the longest centerline distance outside the bonded adjacent ground and modeled terminal clearances was 0.0507 mm. [Refill results](native-refill.json) · [Ground coverage by route section](refilled-reference.json)
