# Negative 12 V timing capacitor placement study

The trial moves N_C54 behind the LTC4261 controller N_U23 and connects its timing pin with a 1.40 mm front trace, a single 0.30 mm through via and a 1.93 mm rear trace. KiCad changes from 283 to 282 opens with exactly the intended physical-land groups joined. The source terminal of the capacitor remains bonded to the controller’s source net. The closest body clearance is 0.343 mm and the closest courtyard clearance is 0.352 mm. Across the board the minimum nominal via drill gap is 0.120 mm on front mask and paste and 0.105 mm on rear mask and paste. [Measurements](measurements.json)

A KiCad refill of the two local N12 source planes preserves their sampled terminal pairs through the 1.5 mm inset-width test. At 2 mm, seven pairs on the front and ten on the back lose their previous paths. The back also loses pairs at 3, 4 and 5 mm. In a local DC model the timing capacitor’s return to the controller’s source-strapped PGI pin improves from 7.07 to 1.59 mΩ. The largest increase between retained terminals is 0.171 mΩ. Three modeled straps on internal layers reduce that increase to 0.101 mΩ. These estimates assume 70 µm copper at 85 °C and 25 µm barrel plating in a 1.6 mm stack. [Measured widths and model assumptions](measurements.json) · [Projected strap geometry](projected-straps.json)

To reconstruct the routed trial, use a separate checkout containing the revision 638 power board and run `git apply hardware/fabrication/staging/two-board-n12-timer-capacitor-study-01/timer-capacitor-638.patch` from the repository root. The patch preserves the parent’s saved fills, matching the recorded preflight hash. The two source-plane fills were subsequently evaluated in memory. The routed layout and the internal strap comparison remain under review. [Trial patch](timer-capacitor-638.patch)

## Routed source-return revision

The second trial adds a source stitching via between the timing capacitor’s pads, shifts an existing source via by 0.54 mm and connects existing source vias with copper on In2, In3 and In5. KiCad joins the same two timing-net terminal groups. All vias clear the plotted front and back mask and paste openings by at least 0.120 mm and 0.105 mm respectively. [Native measurements](restored-returns.json)

At a 0.06 mm mesh spacing the modeled N_C54-to-PGI return falls from 6.99 to 1.45 mΩ. The largest increase across 171 retained terminal pairs is 0.00955 mΩ, between the returns of N_C33 and N_C34. The 0.09 mm mesh estimates a 0.01012 mΩ increase for the same pair. The measurements include the residual changes in the front and back width tests and all 190 resistance comparisons at each spacing. [Source copper and terminal results](restored-returns.json)

Apply the source-return patch after the first timing-capacitor patch to reproduce the five native source-zone fills and the copper used by both models. Whole-board refill and circuit operating checks remain open for this trial. [Source-return patch](timer-source-return-638.patch)

## Full source network

The whole-board source model reproduces the same 34 connected KiCad terminals at 0.09 mm and 0.06 mm mesh spacing. Across all ten pairs of plated terminals at connectors N_J4 and P_J2, converter N_U22 and ramp capacitors N_C50 and N_C51, the parent and trial differ by less than 0.000001 mΩ in both meshes. The 0.06 mm estimate for N_J4:1 to P_J2:5 is 18.29 mΩ in both layouts. At this mesh the capacitor-to-PGI return improves from 6.96 to 1.43 mΩ. The largest increase between the 33 other terminals is 0.01002 mΩ between N_C33:2 and N_C34:2. These values describe board copper under a unit DC load. [Load-path results](full-source-network.json) · [All 561 terminal pairs](full-source-network.tsv)

For an independent connector check, run `PYTHONPATH=. python hardware/fabrication/staging/two-board-n12-timer-capacitor-study-01/verify_source_path.py PARENT.kicad_pcb TRIAL.kicad_pcb result.json` from the repository root. Use the saved revision 638 board as the parent and a separate copy with `timer-capacitor-638.patch` and `timer-source-return-638.patch` applied as the trial. The test uses the full plated lands at each connector and reports both 35 µm copper at 20 °C and 70 µm copper at 85 °C. [Verification script](verify_source_path.py)

## Compact source return

One In3 source pour connects the timer’s local returns with 9.66 mm² of added foil. The three-pour study adds 31.62 mm² across three layers. The compact board also removes the short In5 source stub. KiCad still joins only the intended timer terminals. At 0.06 mm mesh spacing, the full-board model puts the capacitor-to-PGI return at 1.43 mΩ. The largest increase between fixed terminals is 0.01085 mΩ between N_C33:2 and N_C34:2. All ten plated-terminal pairs differ by less than 0.000001 mΩ between the original board and the compact trial. [Compact geometry and measurements](compact-return.json)

To reproduce this branch from power revision 638, apply `timer-capacitor-638.patch` followed by `timer-source-return-compact-638.patch`. The saved compact board includes the three local native source fills. [Compact patch](timer-source-return-compact-638.patch)

## Controller VEE return

The LTC4261IGN uses pin 13 as VEE. Pin 1 is PGI and is strapped to the same source net in this circuit. At 0.06 mm mesh spacing, the full-board resistance from the timer capacitor to VEE falls from 8.979 mΩ to 3.252 mΩ with the three-pour layout and to 3.089 mΩ with the compact return. The manufacturer recommends a Kelvin pickup at the shunt and a local VEE plane for the capacitors, dividers, optoisolators and I²C common. The common PWR_N12_SOURCE copper still requires a review of that single-point connection. [VEE and shunt measurements](vee-return.json) · [Manufacturer layout, page 23 and Figure 10](../../../qualification/boards/startup_negative_circuit/compact/sources/ltc4261-mirror1.pdf)

Driving 1 A from the source-side shunt land to either N_J4 pin 1 or P_J2 pin 5 puts VEE 8.836 mV below the shunt on the 0.06 mm mesh. The 0.09 mm parent model gives 8.713 mV. The compact timer layout preserves this pre-existing offset. For the nominal 120 mΩ shunt and an ideal pickup at its opposite land, the 0.06 mm result adds 7.36% to the sensed drop. At the 45 mV minimum limit threshold this gives an estimated 0.349 A, compared with 0.375 A across the shunt alone. These are copper-model estimates. A driven four-wire measurement between the VEE pin and source-side shunt land can validate the offset. [Injected-current cases](vee-return.json)
