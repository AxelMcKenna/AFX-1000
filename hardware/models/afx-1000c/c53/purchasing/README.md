# C53 Home 129k · One fewer supplier

**NZ$774.51 estimated for one complete DIY unit delivered in New Zealand, including GST.** Moving seven TI order lines to the existing Mouser shipment saves an estimated NZ$27.01. This option keeps the [C53 Home 129k design](../precision/README.md), audio path, controls, firmware, package sizes and assembly steps. Hold orders, fabrication and powered use pending engineering qualification and stock confirmation.

[Offline price and freight checklist](review.html) · [Complete estimate](estimate.csv) · [Mouser NZ](mouser.csv) · [element14 NZ](element14.csv) · [Supplier evidence](offers.csv)

Download the HTML and open it locally. Replace each delivery allowance with the quoted GST-inclusive amount once. The checklist covers the 30 distributor lines. Use the complete estimate for the other purchases. Changes clear on reload. No order has been submitted or reserved.

## Price comparison

| One unit, NZ$ including GST | Reference | Combined shipping |
| --- | ---: | ---: |
| Seven TI lines, eight ICs | 21.55 | 26.57 |
| All other parts, boards, consumables and services | 600.49 | 600.49 |
| TI parcel | 32.03 | 0.00 |
| Mouser allowance | 30.00 | 30.00 |
| element14 if eligible | 0.00 | 0.00 |
| All remaining freight allowances | 117.45 | 117.45 |
| **Total** | **801.52** | **774.51** |

Five of the 14 Mouser lines use [earlier distributor listings](../../c49/sourcing/listings.csv) that could not be refreshed in this pass. Confirm **W.U9, W.U10, W.U13, W.U16 and W.U17/U18** first. The current assembly needs two TLV9021DCKR comparators. R43 uses the [KOA listing](../precision/README.md) checked during the 129k review. The other eight Mouser lines and all 16 element14 lines were checked against supplier pages on 16 December 2026 NZDT. Stock counts are snapshots. No warehouse allocation, parcel combination, shipping service or final GST amount is guaranteed.

The [Mouser NZ](https://nz.mouser.com/help/) merchandise subtotal is NZ$36.474 before GST. That is below the advertised free shipping threshold for most orders over NZ$66. Keep the NZ$30 allowance. The [element14 NZ](https://nz.element14.com/help/delivery-information) subtotal of NZ$68.580 before GST is only NZ$2.58 above the NZ$66 threshold. If that parcel costs NZ$26 plus GST, the combined estimate reaches **NZ$804.41**. Splits or surcharges can cost more. Both options use the original NZ$117.45 allowance for other suppliers and assume free printer access, purchased filament and owner assembly. Tools, labour, rework and qualification are excluded.

## One ordering-code change

The base [assembly map](../precision/assembly.html) and KiCad project call for **SN74LVC1G97DBVR** at W.U6. Mouser showed that number on order and 4,683 of the [DBVRE4 code](https://nz.mouser.com/en/ProductDetail/Texas-Instruments/SN74LVC1G97DBVRE4?qs=nqigI8dpoHJCSVqhexDljA%3D%3D) in stock. [TI lists SN74LVC1G97DBVRE4 as identical](https://www.ti.com/product/SN74LVC1G97/part-details/SN74LVC1G97DBVR) to the design code. The [package addendum](https://www.ti.com/lit/ds/symlink/sn74lvc1g97.pdf) specifies six-pin DBV, tin finish for E4, and −40 to 125 °C. Verify the bag, finish, pin 1 and moisture label. The Mouser SKU is **595-74LVC1G97DBVRE4**. Keep the leading SN on the manufacturer code.

Use the combined estimate **instead of** the reference order list. Do not order the direct TI lines as well. If stock forces a second shipment, compare the entire [original basket](../precision/estimate.csv) again. C53 already uses the G4 option for W.U13 and the G18 supervisor for W.U14. Earlier alternate supervisor studies do not apply to this purchase.

## Reproduce the estimate

Run `python3 c53/purchasing/check.py` from the model directory with Python 3.10 or later. The offline check verifies the original basket hash, all 449 reference assignments, the single TI alias, purchase multiples, stock snapshots, both supplier subtotals and generated files. The original design budget uses 15% GST, NZ$1.856944 per USD and line rounding to the nearest cent with ties to even. The two distributor CSVs give unit prices before GST and extended prices including GST. In the complete estimate, NZD units already include GST. Invoice-level rounding may differ by a few cents.
