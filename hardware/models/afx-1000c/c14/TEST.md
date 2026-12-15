# C14 · Acceptance record

**Every physical result remains open.** Use this sheet with the [controller and bench checklist](../c12/TEST.md) and the [C14 assembly values](README.md). Apply the stricter C14 limits below. Keep serial numbers, date, lot numbers, instrument settings, ambient, loads, firmware hash and traces with each record. A simulation cannot close a physical check.

## Before a prototype order

- [ ] Verify a loose S33 with pin 2 common and contacts 2–1, 2–3 and 2–4. Check pot anchor fit in plated samples, K1 hole sizes, plug keying, display polarity, touch package, switch throw, USB retention and printed coupons using the [fit guide](../c12/ASSEMBLY.md). Include the maximum C54 envelope.
- [ ] Obtain D24 STPS2L40AF samples and verify F2L4 marking, polarity and ≤0.44 V steady forward drop at 26 mA across the use temperature range. Confirm the module's loaded DC output and ripple. Check C11 differential capacitance throughout its timing swing with DC bias, temperature and ageing allowances. Reject any lot outside 3.80–5.17 µF. Verify the R6/R7 part suffixes, pulse limits, repetitive energy, temperature derating and copper thermal path. Verify the effective total U33 divider errors including drift are within ±0.2%.
- [ ] Review the input breaker, sustained-fault latch and converter behaviour on a protected fixture with qualified lab support. Confirm that the converter, switches, resistors, connectors and conductors tolerate both stored and continuing energy under faults.
- [ ] Obtain fabricator review of the 0.20 mm touch lands, solder mask, slots, carrier exposed pad, stackups and placement preview. Confirm that 162 placements omit U16 paste and placement or that 163 include both. Check each board against its own orientation file. Obtain evidence for every lot and a GST-inclusive delivered quote for the complete unit using [quote.csv](quote.csv).

## Controlled first article

Keep mains equipment sealed. Use isolated measurement equipment, a current-limited low-voltage fixture and dummy loads. Leave the mixer, speakers and headphones disconnected. Use a controlled electronic disconnect for supply-loss tests after bench review. Do not short live rails or hot-plug the harness. Verify discharged reservoirs before handling. R12 cannot guarantee discharge of C54 through D24.

| Capture | Acceptance | Result |
| --- | --- | --- |
| A24 at C54, both stereo channels into 10 kΩ, MAIN and SEND, warm case and changing lights | ≥22.10 V operating trough, additional sag and ripple ≤50 mV, steady insert current ≤26 mA, harness ≤0.50 Ω round trip and RAW24 ≥23.04 V DC | Open |
| D24 forward and reverse peaks, reservoir discharge and rapid restart | Verify margin to 40 V reverse rating and acceptable leakage, surge and no backfeed | Open |
| STAR5, BOOST5, FAULT_N, HOLD, CLEAR_N, BOOST_EN, LINE24 and current | No nuisance trip, sustained fault latches off, no repetitive cycling or excessive temperature. Confirm actual timing at low and high supply and capacitor corners. | Open |
| Supply loss with logic powered, nominal MAIN and SEND, 10 kΩ per output | Record A24, VMID, V24_SENSE, EXT_RAILS_OK, K1 drive, both actual contacts and both outputs. Target ≤5 ms from threshold crossing to stable dry contacts and positive measured headroom throughout wet operation. Check clipping and bounce on both channels. | Open |
| Slow droop, rapid power cycling, midpoint-only fault and full-level signal | Characterise the combined threshold at high and low A24. Hold on unsafe offset, missed transfer, repeated switching or damaging transients. Check loss of each rail separately and together. | Open |
| Zero input at power-up, rearm, bypass, brownout and range change | ≤5 mV absolute transient on each output across the entire event. Verify 7.5 s cold hold, 550 ms rearm and dry state without heartbeat. | Open |
| Audio, controls and thermal soak | Run every C12 test including paired lights-on and lights-off stereo recordings, headroom and switching noise. Compare the spectrum to the earlier filter. Verify watchdog and callback deadlines on the actual target. | Open |

D28 reports the permission latch. It cannot establish when the contacts have moved. If the relay is late or a midpoint fault passes wet audio outside the safe operating range, hold the design for separate direct rail and midpoint detection.
