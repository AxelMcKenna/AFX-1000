# C18 · Acceptance record

**Every physical check is open.** Record operator, date, board serial, lots, test equipment, temperature, photos, waveforms and quote evidence. Use the [C17 electronic tests](../c17/TEST.md) and [C12 control tests](../c12/TEST.md) with the C18 panel option and C15 timing. Replace the earlier panel placement and quote instructions with the checks below.

## Before a prototype order

- [ ] Confirm front-side U16 on both factory assemblies and no U15 paste or placement. Review actual factory positions and pin 1 for all devices. Confirm mechanical and mask tolerances including the 0.20 mm lands.
- [ ] Obtain approval for a single 0.10 mm custom two-pattern foil. Check the 100 × 98.48 mm perimeter, tip flatness, 0.605 mm minimum opening-to-edge distance, web and the four joined corner openings. Reject automatic recentering, added paste or a frame. Review the final factory CAM image.
- [ ] Confirm QFN placement, local heating and inspection equipment are available. Verify the temperature limits and moisture handling of the actual lots. Prove the process on a representative sample before relying on a single purchased touch IC.
- [ ] Confirm both AS5600 and LP5866 factory allocations, loose U15 origin, relay coil and pinout, the 36.5 kΩ lot, output capacitor screening yield and exact C17 precision parts. Price spare lots, shipping, GST, any handling and inspection actually required. Recheck against [the complete quote](quote.csv). Require less than NZ$650.
- [ ] Complete all remaining pre-order checks from C17, including power protection and genuine component sample checks. Do not close these from simulations.

## Trial and first article

- [ ] Check the tab on the actual panel and an equal-height bare support. Verify clearance to C13, R11, C12 and the skin electrodes. Confirm no rocking or pressure on neighbouring components. Confirm all twenty deposits are separate and the centre stays clean. Record measured coverage and registration.
- [ ] Check power paste under magnification, especially the four L-shaped corners and two split paste lands. Check the assembly profile and hidden joints. Stop on bridging, incomplete wetting or uncertain contacts.
- [ ] After local reflow, inspect U15 and neighbouring parts. Confirm no shorts between supply and ground before powering. Keep the audio system disconnected. Follow the controlled C17 power-up sequence.
- [ ] Confirm U15 answers at 0x5A and U16 at 0x36. Verify all eight channels through the final overlay, slow and fast glides in both directions, adjacent finger positions, long holds, releases and idle false triggers. Repeat with the LEDs dark, fully loaded and animating. Confirm correct bypass behaviour on invalid sensor data.
- [ ] Test both lever stops, reliable return, magnet detection, calibration and gap. Run all C17 and C12 bench tests with C15 firmware including 12.5 s boot, 550 ms rearm, faulted rail transfer and stereo noise and distortion. Keep first article qualification separate from any production decision.
