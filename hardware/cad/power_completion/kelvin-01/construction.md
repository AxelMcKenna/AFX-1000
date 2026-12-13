# AFX-1000 · supplier feasibility and qualification

**Engineering inquiry only. No production authorization.** The two KiCad 10 boards are identified by the hashes in [pair.json](pair.json). All dimensions are in millimetres unless specified. The signal board will change when its codec is added.

| Review item | Power and protection | Signal main |
|---|---|---|
| Board | 10 layers, C profile, 320 × 181.1 | 8 layers, 268 × 63 |
| Nominal thickness | 1.60, confirm fan PH connector maximum of 1.60 including positive tolerance | 1.60, verify socket and housing stack |
| Through vias | 3,252 | 1,320 |
| Current drill hits | 3,458 | 1,666 |
| 0.15 clearance exception within individual footprints | P_U20, P_U23 | A_U101, A_U102, A_U105, A_U106 |
| Via drills intersecting SMD lands | 0 | 21, see [individual locations](../../signal_completion/codec-support-01/lands.json) |

## Supplier responses needed

1. Provide stack drawings with finished copper minima, layer positions and tolerances, dielectric materials and thicknesses, copper balance, registration, warpage and final thickness range. Power estimates use 85 µm outer copper, 70 µm on each inner layer and 50 µm plated walls. Copper alone totals 0.73 mm leaving 0.87 mm nominal for the rest. State feasible alternatives if those figures conflict with etching, pressing or plating. Include controlled impedance options and material data for the serial links on signal.
2. Assess 0.20 track and general spacing, the listed pad exceptions, 0.30 via drills, lands of 0.60 and 0.65, and minimum nominal annulus of 0.15. Specify tool sizes, finished holes, permitted breakout, drill web, solder mask registration, minimum dams and tenting limits. Check plated holes and nonplated features separately.
3. Propose via treatment for the 21 signal thermal land contacts including plugging, filling or capping as needed. Confirm paste transfer, solder loss and voiding limits with the assembler. No current via drill intersects a plotted mask or paste aperture. Repeat with the approved ESS pattern and exposed pad vias.
4. Confirm copper-to-hole registration, screw centering and washer tolerances. The main screen uses a 4.50 maximum washer OD and 0.15 radial registration allowance. Only 0.01151 extra remains at N_H102. Check actual hardware before accepting that clearance.

## Engineering acceptance before release

- Recompute supply resistance with guaranteed process minima and actual transfer depths. Measure each local feed with four-wire probes against 1 mΩ and each installed link including both joints against 2 mΩ. Test simultaneous loading, sharing, common return loss, startup, fault behavior, transient response and temperature.
- Confirm isolated supply references, LT3045 CSET and COUT return currents, noise and rejection. Verify analog performance and audio clocks with the complete codec and headers installed.
- Check updated component and lead geometry, washer and sensor stacks, harness access, insulation over live copper, thermal interface compression and junction temperatures. Re-run installed clearances and review final fabrication and assembly outputs against the released design.
