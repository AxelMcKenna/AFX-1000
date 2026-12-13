# S06 and P06 · Fabricator and assembly questions

Engineering inquiry only. The current [board identities](pair.json) are for review. The codec, mechanical integration and thermal solution are incomplete. Do not order from this revision.

| Item | Signal S06 | Power P06 |
|---|---|---|
| Copper layers | 8 | 10 |
| Board size, mm | 268 × 63 | 320 × 181.1, C profile |
| Nominal thickness, mm | 1.60 | 1.60, check fan connector maximum including tolerance |
| Through vias | 1,327 | 3,252 |
| Total drill hits | [1,673](signal/drill-export.json) | [3,458](power/drill-export.json) |
| Local 0.15 mm pad exceptions | A_U101, A_U102, A_U105, A_U106 | P_U20, P_U23 |
| Thermal pad drills requiring process review | [21](signal/lands.json) | [0](power/lands.json) |

## Construction and drill review

- Return the proposed layer drawing with guaranteed minimum finished copper by layer, minimum barrel plating, finished bore, dielectric thicknesses, tolerances, layer depths, material data, registration, allowable warpage and finished board thickness range. Confirm the maximum mating PCB thickness for the actual fan connector.
- For power, report In4 and In5 depths from F.Cu. The [local resistance sweep](power/analog-stack.json) assumes 0.70 and 0.90 mm. Its wall thicknesses are sensitivity cases. Specify whether 0.30 mm in the drill file represents the tool or finished bore in the proposed process. Recalculate from the guaranteed finished dimensions.
- Confirm achievable spacing on each copper weight. The general clearance is 0.20 mm. Check the local pad exceptions above separately, including finished etch tolerances. Review annular ring, drill wander, drill web, mask dams, tenting limits and paste registration against the actual files.
- For signal, provide impedance estimates for the 0.20 mm clock geometry including dielectric and finished copper variation. Recheck with the selected driver and receiver models before setting impedance targets.

## Four LED driver exposed pads

| Front reference | Pad | 0.30 mm drills intersecting the thermal land |
|---|---:|---:|
| D_U3001 | 33 | 6 |
| D_U3002 | 33 | 4 |
| D_U3003 | 33 | 7 |
| D_U3004 | 33 | 4 |

Use the [via center list](signal/lands.json) in board XY coordinates and the [mask and stencil check](signal/openings.json). The holes clear the plotted apertures but sit on thermal copper. Have the board shop and assembler agree on via treatment, paste transfer, X-ray inspection and permitted voiding. Recheck with the approved ESS package and stencil pattern before release.

## Prototype acceptance

1. Check startup, sequencing, isolation voltages, protection and partial-power states with appropriate isolated instrumentation. Pin 4 of each ISO7721 is a local negative-domain reference.
2. Measure P_U22.10 to P_J24.1 and P_L20.2 to P_J23.1 with four-wire connections. Check each local path against 1 mΩ and each installed link including both joints against 2 mΩ. Include warm operation, simultaneous loads and return losses. Verify transient response and regulator stability.
3. Measure clock and data at their receivers with the intended module, headers and harnesses installed. Evaluate receiver margins and simultaneous LED, SD and audio activity.
4. Confirm washer clearance, connector access, cable bend allowance, rear insulation, interface compression, thermal performance and junction temperatures in the final assembly.

## Audio clock comparison on a qualified prototype

Keep the 33 Ω design value for A_R214 until measurements are available. The [sensitivity study](signal/clock-load.json) identifies 47 Ω as the next value to evaluate. Obtain the ESS output characteristics, module input thresholds, absolute limits, setup and hold requirements and board stack before interpreting waveforms.

1. Start with no external cable at the inline headers. Record supply voltage, sample rate, driver setting, temperature, module version, scope bandwidth and probe loading. Use a low capacitance probe with a short local ground return. Check the source at A_R214.2 and the receiving end at D_U1001.35. Account for the socket and module path to the actual input.
2. Capture both edges at 3.072 MHz for stereo 48 kHz with 32-bit slots, and repeat at each supported operating mode. Compare the receiver clock with word select and the corresponding data. Record the largest excursions, repeated input threshold crossings, rise and fall times, jitter, setup and hold margins. Check the component limits over the intended supply and temperature range.
3. Repeat with the intended header loading and cables, including concurrent LED updates and SD traffic. Change only A_R214 to 47 Ω with power removed, then repeat the same runs. Use matching probe positions. Save the traces and document the worst margin for each candidate. Accept a value only after confirming input limits, timing and error-free operation across configurations. The model's 10% and 50% markers serve only to compare cases.

## Copper artwork review

Open the [etch review](review.html) and select **Etch review** on each board. Use the [coordinate register](etch-review.csv) to locate the tips of the remaining narrow gaps. Coordinates are board XY in mm looking from the front, including on back copper. Distinguish the nearby pads, via annuli and pours from the changed routing. Compare the approved stack, copper weights, etch compensation and registration with the final plotted artwork. Ask the board shop to flag residual copper slivers, narrow channels, isolated fragments and inadequate clearance after compensation. Record any artwork changes and rerun DRC and netlist comparison before approval.
