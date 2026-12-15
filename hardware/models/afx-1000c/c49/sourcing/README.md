# Can C49 avoid the TI parcel?

**Keep the purchase and fabrication hold.** The lowest one-unit estimate with all original part numbers is **NZ$769.90 if Mouser restocks three items**. At the inventory levels seen on 16 December 2026 NZDT, the two suppliers together lacked W.U13 and W.U14 under their original ordering codes. No board files, assembly list or order sheet have changed.

[Component prices and sources](listings.csv) · [Allocations including GST](summary.json) · [Offline comparison](compare.py) · [C49 reference estimate](../README.md#delivered-cost)

## One complete unit delivered in New Zealand

| Purchasing scenario | NZD incl GST | What limits it |
| --- | ---: | --- |
| Recorded C49 basket | 792.03 | Historical comparison in the workbook |
| Refresh 11 original TI prices only | 796.33 | TI flagged four as out of stock |
| All 11 original codes through Mouser | 769.90 | Requires stock of W.U6, W.U13 and W.U14 |
| Move all 11 with U6 E4 and U13 G4 | 770.92 | Requires W.U14 to arrive and acceptance of both ordering codes |
| Split the order with U13 G4 and U14 A26 | 798.42 | Reject as a direct replacement following the interruption test |
| Split the order with U13 G4 and U14 A30 | 798.24 | Candidate for qualification only |

Three prices explain the NZ$4.30 revision. A.U38 rises from NZ$0.25 to $0.73, W.U16 from $2.14 to $4.32 and W.U17 from $1.32 to $2.96. At the refreshed prices the eleven ICs cost NZ$27.51 from TI. Moving all eleven original codes to Mouser costs NZ$33.11 for parts and saves a NZ$32.03 shipping allowance. **The net saving against the refreshed figure is NZ$26.43.** Adding the three existing Mouser items gives about NZ$33.12 before GST, below the NZ$66 free shipping level. Keep the NZ$30 Mouser freight allowance.

The calculation keeps the remaining purchases and freight unchanged, assumes qualifying element14 delivery and includes paid minimums and filament. Add NZ$29.90 if that delivery is charged. It assumes owner assembly, free printer access and no rework. For USD rows use NZ$1.856944 per US dollar. Apply 15% GST to the pre-tax lot cost and round each line to cents. Do not add the separate regulator study to these totals without repricing and restoring TI freight if required.

## Sourcing decisions

- The [listings](listings.csv) use the TI 1–99 price and product page availability flag, and Mouser NZ one-piece cut tape prices and stock. No eligibility, location or basket has been confirmed at checkout. TI flagged A.U35, W.U7, W.U13 and W.U14 as unavailable. Mouser listed the first two in stock. The [U14 listing](https://nz.mouser.com/c/?q=TLV803EA29DCKR) showed zero with an expected shipment on 4 February 2027. Treat this date as an estimate. Check inventory and [shipping](https://nz.mouser.com/help/) again, including any split parcel charge. [TI charges each order separately](https://www.ti.com/en-us/support/faqs/shipping-tracking/combined-shipment).
- [TI lists U6 E4 as identical](https://www.ti.com/product/SN74LVC1G97/part-details/SN74LVC1G97DBVR) to the base ordering number. The [U13 package addendum](https://www.ti.com/lit/ds/symlink/sn74lvc2g14.pdf) lists [G4](https://www.ti.com/product/SN74LVC2G14/part-details/SN74LVC2G14DCKRG4) as the SC70 DCK six-pin dual inverter with NiPdAu finish and CF5 marking. Confirm the lot, label, pinout, finish and process before revising the assembly list. The listing model never silently accepts a similar part number.
- U14 is the filtered RUN supervisor that times undervoltage protection. [A26](https://www.ti.com/product/TLV803E/part-details/TLV803EA26DCKR) and [A30](https://www.ti.com/product/TLV803E/part-details/TLV803EA30DCKR) use the same DCK footprint and active-low open-drain output as [A29](https://www.ti.com/product/TLV803E/part-details/TLV803EA29DCKR). The [data sheet](https://www.ti.com/lit/ds/symlink/tlv803e.pdf) places ground, RESET and VDD on 1, 2 and 3. The substitutes have **different thresholds** and moisture sensitivity level 2 instead of 1. Verify dry packing, exposure and reflow limits. Do not substitute a DBZ part.

## Why the threshold matters

The [interruption fixture](tap.cir) starts RUN at 5 V, takes it low once and restores it at 250 ms, while U14 is still timing. A 6.81 kΩ and 68.1 kΩ network with 10 µF can preserve enough voltage for the timer to continue. Here is the time from the return of RUN to DEADLINE reaching 2 V. The [full results](interruptions.json) include the 3.45 V crossing as well.

| Time off | A26, 2.64 V | A29, 2.93 V original | A30, 3.08 V |
| --- | ---: | ---: | ---: |
| 20 ms | 5.275 ms | 15.894 ms | 22.198 ms |
| 25 ms | 5.275 ms | 15.894 ms | 207.172 ms |
| 30 ms | 5.275 ms | 209.418 ms | 215.722 ms |
| 34 ms | 204.469 ms | 215.093 ms | 221.392 ms |

At 30 ms the filter reaches 2.708 V. A26 keeps about 195 ms of elapsed time. A29 and A30 reset. **All three can retain time through a shorter interruption.** The nominal fixture uses a 200 ms delay, 1.2% hysteresis, a 2 µA load and ideal timer cancellation. It excludes the main latch, rail decay and actual Schmitt switching. An early transition could interrupt a valid restart. The waveform alone cannot establish whether the main circuit would restart.

Across 64 RUN filter corners per option the late arming estimates are 427.048, 438.789 and 448.837 ms respectively. At a 10 ms tap after settling the calculated margins are 553, 257 and 104 mV. A30 resets sooner during a dip but extends possible fault exposure. For each alternate, 64 normal starts and 64 full-load cases avoided shutdown, and all 64 cold 15 Ω fault cases latched. The latest simulated shutdown was 353.379 ms for [A26](a26/trip.csv) and 383.525 ms for [A30](a30/trip.csv) from simulation start. RUN rises at 1 ms. The [A26](a26/fine.csv) and [A30](a30/fine.csv) finer runs agreed on latch state in all 24 comparisons per part. These reduced sweeps do not replace the full C49 fault matrix.

Prefer the original A29 pending physical qualification. Before changing thresholds, capture RUN, FILTERED_RUN, DEADLINE, ARM_N, UV_ARM, RESET_N, READY, KILL, STAR5 and INSERT5 through repeated interruptions and full resets. Check switch bounce, slow ramps, a retained latch and a discharged supply independently. Reject an unintended restart, missed shutdown, excess fault energy or nuisance trip. Confirm cold and hot component temperatures and actual supply response.

Run `python3 c49/sourcing/compare.py` from the model or extracted review root with Python 3.10+ and ngspice. In the repository, `python3 c49_alt.py` reruns the two reduced fault sweeps with the existing C49 fixtures. In these subdirectories the revision field identifies the parent C49 circuit. The directory name selects the changed threshold.
