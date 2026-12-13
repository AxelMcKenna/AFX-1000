# AFX-1000C C03   /   One complete DIY unit in New Zealand

**Fabrication and purchasing on hold.** The [estimate](cost-check.json) is NZ$1,692.89 including GST and a delivery allowance. No supplier has quoted the complete build. A strict NZ$900 limit allows at most US$421.44 in whole cents before GST at NZ$1.856944 per US dollar. There is no allocation to future units and no credit for unused stock, equipment on hand or panel area saved.

## What to price

1. Use [purchase.csv](purchase.csv) for 77 IC positions across S06 and C02, two identical Bourns inductors and 29 Omron switches. This comparison consolidates OPA4192IDR and TPS3808G33DBVR across boards. It includes the 19 candidate catalog lines in the estimate. The remaining 26 lines keep C02 assumptions and need quotes. A blank paid quantity means the order conditions are unknown.
2. Use [kitting.csv](kitting.csv) as the reference index for those same positions and the remaining hardware. It groups 477 S06, 433 supply and 145 control positions into 276 rows. It includes mounting features, test points, incomplete specifications and non-purchasable positions. Cross-check against the [power BOM](power/bom.csv), S06 and the [control manifest](../../cad/two_board_controls_04/panel_electrical/assembly-manifest.json) before placing any line. Ten matching resistor and capacitor groups span 178 positions across boards. Request a single cut of each where the voltage, tolerance, temperature coefficient, power, bias derating, dielectric, drift, noise and land requirements all match. Keep the original grades and every local bypass capacitor. No discount assumed.
3. Request separate delivered quotes for the full-memory Seed3, remaining electronics including the ESS, certified adapter, protection and startup, all PCBs, controls, sensors, housing, active cooling, connectors, harnesses and consumables. Record seven non-overlapping NZD totals including GST in [quotes.csv](quotes.csv). Charge the entire minimum for every order, including any unused boards. Count each shipment, payment fee, import charge and reserve once. Use zero only for a cost already included elsewhere. Run `python3 costs.py` then `python3 verify.py` as in the [README](README.md). A price pass requires all seven populated and a total strictly below NZ$900. This cannot authorize fabrication.

## How to read the catalog

The [LCSC snapshot](catalog.csv) records public USD listings accessed on 13 December 2026 NZ time. Each tier is minimum units = USD each. Stock and offers may be cached or change. The 19 selected lines cover 68 fitted parts and 71 purchased parts, US$70.1343 before GST and freight. For example, 29 B3F-1000s require 30 and three SN74HCS08DRs require five. Ordering five SN74LVC8T245PWRs for one position would exceed the C02 estimate, so that estimate remains provisional. Parts with insufficient stock, different manufacturers or unapproved suffixes earn no savings. Confirm pricing, origin, traceability, authorized supply, stock, cut-tape fees, packing and delivery before use.

| Same TI order code | Fitted | C02 USD total | Catalog USD total | Saving NZD with GST |
|---|---:|---:|---:|---:|
| [OPA1612AIDR](https://www.lcsc.com/product-detail/C94590.html) | 5 | 33.790 | 6.1470 | 59.03 |
| [OPA4192IDR](https://www.lcsc.com/product-detail/C2057908.html) | 2 | 14.896 | 5.9960 | 19.01 |
| [OPA2192IDR](https://www.lcsc.com/product-detail/C110074.html) | 2 | 10.900 | 2.1998 | 18.58 |
| [OPA1656IDR](https://www.lcsc.com/product-detail/C1849431.html) | 3 | 8.793 | 3.8385 | 10.58 |

TI's ordering tables support two tape-size alternatives and two proposed order-code corrections. Verify the exact package, pinout, temperature range and electrical grade against the design before accepting either correction. The estimate charges the higher listed cost of both corrections. There are no component changes in the CAD.

| CAD label | Price candidate | Review basis |
|---|---|---|
| TPS389033DSET | TPS389033DSER | [DSE WSON-6](https://www.ti.com/lit/ds/symlink/tps3890.pdf), 250 to 3,000 per reel |
| TPS7A1601DGNR | TPS7A1601DGNT | [DGN HVSSOP-8](https://www.ti.com/lit/ds/symlink/tps7a16.pdf), 2,500 to 250 per reel |
| OPA2992D | OPA2992IDR | [D SOIC-8](https://www.ti.com/lit/ds/symlink/opa2992.pdf), incomplete label |
| TLV1824IDR | TLV1824DR | [D SOIC-14](https://www.ti.com/lit/ds/symlink/tlv1824.pdf), confirm extra I in CAD label |

The model retains US$55 for shipping and US$40 for remaining minimums and spares. Freight and most passives lack firm prices. For example, [element14 NZ](https://nz.element14.com/tdk/c3225x7r1h226m250ac/cap-mlcc-22uf-50v-x7r-1210/dp/5173706) listed TDK C3225X7R1H226M250AC at NZ$2.668 including GST at quantity 20, delivery subject to confirmation. That would cost NZ$53.36 against NZ$11.53 allowed, adding NZ$41.83 before any freight change. The comparison keeps this sensitivity separate. The [cost exclusions](README.md#one-unit-cost-decision) also remain open.

## Control panel fabrication request

Quote five identical copies of each KiCad panel below. Declare **six different designs on each**. Retain the source stack, holes, copper, plating, mask, finish and component registration. Request the full mixed-design fee, tooling, minimum order, inspection and shipping. Compare with individually profiled carriers where available. No price reduction credited.

| File | Stock per copy | Carriers per copy | Paid | Installed | Spare |
|---|---|---:|---:|---:|---:|
| [Thin](panels/lot-06.kicad_pcb) | 68 × 69 × 0.6 mm | 8 | 40 | 25 | 15 |
| [Thick](panels/lot-16.kicad_pcb) | 100 × 100 × 1.6 mm | 6 | 30 | 9 | 21 |

Five sets of the original arrays would produce 170 carriers. C03 produces 70. Keep spares bare. Each layout has 16 routed profile openings, nominal 1.25 mm offset and 2.2 mm solid tabs. The ring retains its centre hole. Check cutter access, remaining webs, rails, internal radii, support for 0.6 mm stock, edge clearance, tolerances and clamp access with the shop. Require a fit check against the original profile after trimming. Avoid flexing the LED boards during separation.

Use [placement](panels/lot-placement.csv) to identify the template positions. Label copies 1–5. Select only the matching copy and position in [lot-pick.csv](panels/lot-pick.csv), then label each carrier with its installed location before separation. The panel reference repeats between copies. Wire using the installed reference and external net. A blank wire field has no external assignment. Check the [96-channel map](panels/lot-channels.csv) including the three direct displays. The sensor board is separate.

The [design checks](verification.json) cover layout rules, identity, mapping and monitor thresholds. They cannot establish audio equivalence, thermal behaviour, startup safety, supplier authenticity or mechanical fit. Keep the [bench acceptance tests](README.md#audio-and-controls) and all fabrication holds.
