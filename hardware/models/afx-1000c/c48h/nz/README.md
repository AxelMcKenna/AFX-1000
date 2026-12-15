# AFX-1000C · C48B Home delivered in New Zealand

**NZ$792.11 estimated for one DIY unit including GST, if the combined order qualifies for free standard delivery.** This is a sourcing option for the [home timer build](../README.md). Hold ordering, fabrication, flashing and power. Confirm the enclosed timer temperature and all prototype tests before release.

[Whole-unit orders](orders.csv) · [element14 lines only](element14.csv) · [Insert BOM](insert-bom.csv) · [Power BOM](power-bom.csv) · [Listing snapshot](offers.csv)

Use the whole-unit orders once. The element14 list is an extract, and the two board BOMs show fitted quantities. The controller still uses the C48B assembly BOM. Keep the original firmware, audio path, power circuit and cable lengths. The home build requires LTC6994CS6-1#TRMPBF at W.U5 with guaranteed timing from 0 to 70 °C. The industrial kit uses a different timer and would lose the qualifying spend at element14.

## What changed

| One DIY unit, NZD incl GST | Home, separate purchases | Home, combined |
| --- | ---: | ---: |
| Five existing element14 lines | 40.27 | 40.27 |
| Official Pi USB-C supply | 19.50 | 16.56 |
| Nine lots previously from LCSC | 15.42 | 20.23 |
| element14 delivery | 29.90 | 0.00 |
| All other parts and services | 535.57 | 535.57 |
| Other delivery allowances | 179.48 | 179.48 |
| **Total** | **820.14** | **792.11** |

Parts cost NZ$1.87 more. The conditional NZ$29.90 freight saving reduces the total by **NZ$28.03**. The retained freight allowances are NZ$117.45 for other sources, NZ$32.03 for TI and NZ$30 for Mouser. No saving is assumed for one fewer local supplier. Free printer use, paid filament and owner labour are assumed. Tools, professional inspection, trial samples, rework and split shipments are extra.

Compared with the NZ$637.62 C10 estimate, power adds NZ$71.27, freight NZ$62.03 and audio NZ$34.00. PCB lots and stencil save NZ$12.81. The **NZ$154.49 increase** leaves the build NZ$142.11 above the flexible NZ$650 target.

## Checks before a quote

1. Use the [NZ delivery schedule](https://nz.element14.com/help/delivery-information). It lists free delivery from NZ$66 and NZ$26 excluding GST below. Allow for bulky goods, origin surcharges and any changed rules. Check all 15 lines together. The snapshot on 16 December 2026 NZDT showed UK stock for the required quantities. Availability and price can change.
2. The selected order totals **NZ$67.01 before GST** at listed unit prices. The 15 GST-inclusive line totals sum to NZ$77.06. The invoice may round differently. Confirm a single eligible shipment, the address, tax and zero freight. Replace provisional amounts with actual quotes. No checkout was submitted.
3. Specify **SC0523**, the white official Raspberry Pi 5.1 V, 3 A supply with a captive 1.5 m USB-C lead and AU/NZ plug. Check the local compliance marking, cable gauge and loaded voltage at W.J1. The [official supply specification](https://www.farnell.com/datasheets/2875936.pdf), pages 3–4, gives an 18 AWG lead, a Type I plug for New Zealand and **0–40 °C ambient** at the adapter. Check the actual label and approvals. Verify rise time, loaded voltage and ripple at startup and under full load. The nominal rating alone does not validate the power model. The supplier's order code is [3106943](https://nz.element14.com/raspberry-pi/sc0523/rpi-power-supply-usb-c-5-1v-3a/dp/3106943). Do not substitute a different plug or a generic USB charger.
4. Order the listed pieces or cut tape. Keep full suffixes and minimum packs. Check the Nexperia gates at A.U22–U24, three Yageo resistor values, two Samsung capacitors and W.D1 against the BOMs. Only A.C34 and A.C35 move for CL21B103KBANNNC. The controller still needs the factory lot of that same part. Keep spares bagged by board and reference. The schematic links for A.C34, A.C35 and A.R501 retain the original supplier as a technical reference. Follow the order sheet for purchasing.
5. If delivery costs NZ$29.90, this combination costs **NZ$822.01**. At the snapshot prices the cheaper fallback costs **NZ$816.70**. Keep SC0523 and A.U24 at element14, move the other eight transferred lots back to the previous sources and quantities in the element14 extract, and include NZ$29.90 freight. Do not use the combined BOMs for that fallback.

## Reproduce the comparison

From the model directory in the repository, run `python3 nz_c48.py`. The comparison holds the five existing lines fixed and evaluates both suppliers for each of ten purchases, giving 1,024 combinations. It uses whole packs, checks placements against the insert and power BOMs and tests the delivery threshold before tax. The calculation reserves NZ$1 above the threshold for small price movements. Omitting that reserve would save five cents and leave NZ$0.34 headroom. Other suppliers have not been exhaustively compared.

To rebuild the matched review after verifying C48B with KiCad 9, use `python3 nz_c48.py --review /path/to/output --archive /tmp/AFX-1000C-C48B-HOME-NZ.zip` with the verified output directory and a new ZIP name.
