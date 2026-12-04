# Positive regulator and protected load interfaces

The drain-transfer trial connects the LT3080 through both MOSFETs to the fixed E_J3 takeoff. A full 533-zone KiCad refill confirms 0.50973 mΩ at the 0.075 mm reference mesh. Refining the mesh to 0.030 mm gives 0.48868 mΩ nominal and 0.62401 mΩ under the stated construction stress. A later placement trial adds the isolated drive pair and regulator feeds. These staged layouts still have open nets. [Drain routing, full refill and thermal spreader](native-drain-transfers/README.md) · [Construction assumptions and mesh results](CONSTRUCTION.md) · [Isolated driver and regulator feeds](native-driver-and-regulator-feeds/README.md)

On revision 640 the LT3080 output at P_U7 reaches its raw supply header P_J2 pin 1 through **7.6532 mΩ** of board copper. The independent path to the local backside capacitor P_C37 pin 1 measures **1.0069 mΩ**. Both results use the four output lands as one ideal device terminal, 70 µm copper at 85 °C, finite via barrels and the finest 0.05 mm mesh. These are two measurements from the same source and must not be added. [Raw header](regulator-header.json) · [Regulator capacitor](regulator-capacitor.json)

The raw supply header and E_J1 pin 1 occupy different physical copper groups on this carrier. P_R304 pin 1 is a third raw-rail group. E_J3 pin 1 is the protected-load takeoff, and M_J2 pin 1 monitors it. The monitor group still needs a physical board connection. The generator-to-load voltage and return loop therefore remain open. [Native physical groups](parent-pad-groups.json) · [Interface contract](../../../../electronics/rail_disconnect/README.md)

To repeat the resistance calculations, run these commands from the repository root using the KiCad Python environment.

```sh
audit=hardware/fabrication/staging/two-board-bipolar-star-resistance-01
board=hardware/fabrication/staging/two-board-clamp-input-bypass-640/power_protection.kicad_pcb
PYTHONPATH=. python "$audit/verify_star.py" "$board" regulator_header /tmp/regulator-header.json
PYTHONPATH=. python "$audit/verify_star.py" "$board" regulator_capacitor /tmp/regulator-capacitor.json
```

## Floorplan with fixed mating interfaces

The centers of the LT3080 output lands and the E_J3 protected takeoff are 178.58 mm apart. A uniform straight plate spanning that distance would need 55.22 mm of total parallel width at 70 µm and 85 °C for 1 mΩ. This first-order estimate allows the entire budget for that plate and omits the package land constrictions and barrel transfers. P_J2 and E_J1 are 199.45 mm apart, and the protected monitor tap is 124.04 mm from E_J3.

The placement screen keeps every header and mounting hole fixed, uses the captured enclosure and installed body envelopes, and tests four orientations for the aligned common-source FETs on a 1 mm grid. No empty position for both packages passed in the 40 × 40 mm windows around the generator, E_J1 or E_J3. Within each window the screen first minimizes the number of occupied component sites, then the distance to the terminal. The follow-up brings the LT3080 with the backside P_C35 SET and P_C37 output capacitors to the FET input, keeping the relative placement and mounting faces of those three parts.

| Group at the fixed E_J3 protected output | Local bodies occupying its space | Regulator output to first drain | Second drain to E_J3 | Regulation stage displacement |
| --- | --- | ---: | ---: | ---: |
| P_U7 at (75, 135) mm, E_Q1/E_Q2 at (75, 142)/(67.20, 140.73) mm | E_U20 supervisor, E_C8 negative-rail 1,500 µF bulk capacitor | 6.77 mm | 16.83 mm | 162.58 mm |
| P_U7 at (74, 169) mm, E_Q1/E_Q2 at (67, 163)/(59.20, 161.73) mm | F_U1 fan MCU, F_U2 fan regulator and F_C18 bypass capacitor | 9.74 mm | 6.23 mm | 166.05 mm |

Both options keep the external mating interfaces in place. The second preserves all four existing bipolar bulk capacitors and the inductors. Its two straight copper legs total 15.97 mm before the source bridge. At that length, a uniform plate would need 4.94 mm total parallel width for 1 mΩ. A realizable layout adds source spreading, via and return-path constraints. The sampled positions identify equipment that a revised placement must accommodate. They have no routed or qualified connections. [Fixed-interface screen](fixed-interfaces.json) · [Retained bulk capacitors and inductors](retained-filters.json) · [Reproduction](screen_floorplan.py)

Moving the regulator also moves the boundary of the RAW_P22 feed and the P19_SET feedback connection to P_R23 and P_U5. The local clamp driver E_U1, damping and clamp-sense networks, AGND return, raw header branches and monitor tap all need new routes. A generator-to-switch direct trunk with branch connections to the prototype raw headers changes where current flows at P_J2 and E_J1. A production placement must first establish the actual load on any plugged-in header and qualify regulator stability, transient response, fan and supervisor interfaces after relocation. These sampled alternatives were kept out of the active carrier.

```sh
python "$audit/positive-generator-floorplan/screen_floorplan.py" /tmp/fixed-interfaces.json
python "$audit/positive-generator-floorplan/screen_floorplan.py" /tmp/retained-filters.json --preserve-filters
```

## Protected takeoff and regulator support

With all headers, mounts, inductors and four bipolar bulk capacitors fixed, the takeoff-first screen places E_Q1 at (51, 164) mm and E_Q2 at (52.27, 156.20) mm on the front. P_U7 is at (43, 169) mm. This moves the switch stage into the existing fan regulator, reservoir capacitors, rail bleed and fan relay area. It reserves three disjoint copper paths and keeps In1 and In6 for reference. The via model assumes 25 µm barrel plating and 1.6 mm board thickness. At 0.15 mm mesh, 70 µm copper and 85 °C, the modeled path values with the common-source corridor reserved are 0.233 mΩ from P_U7 to E_Q1, 0.084 mΩ across the common-source bridge and 0.319 mΩ from E_Q2 to E_J3. That 0.636 mΩ total assumes relocation of 44 existing copper objects and leaves the original regulator support placement’s ground land intruding into its thermal area. The estimates exclude component and mating-contact resistance. [Placement](port-first.json) · [Finite-barrel copper model](port-first-clear-bridge.json)

A separate coordinated backside placement clears the full nominal 8 × 6 mm output-connected thermal reserve of foreign passive lands. It puts the P_C36 10 µF input reservoir 2.88 mm from P_U7 pin 5, the P_C37 22 µF output reservoir 1.03 mm from the exposed output pad, and P_C38 2.11 mm from the same pad. The SET capacitor P_C35 and series resistor P_R23 lie 3.05 and 2.85 mm from pin 4. These are land-center distances before routing. Ground-return paths, RAW_P22 delivery, separate Kelvin sense to P_R20, the retained amplifier compensation and the rerouting of displaced circuitry still require verification. The original fan supply cluster and relay had zero available front-side locations within ±12 mm of their starting positions while the fan supply kept its original relative placement. [Local support](port-first-support.json) · [Fan supply and relay clearance](port-first-neighbors.json)

```sh
floor="$audit/positive-generator-floorplan"
PYTHONPATH=. python "$floor/screen_floorplan.py" "$floor/port-first.json" --preserve-filters --thermal-first --power-first
PYTHONPATH=. python "$floor/screen_copper.py" /tmp/positive-bridge.json "$floor/port-first.json" --clear-bridge
PYTHONPATH=. python "$floor/screen_support.py" "$floor/port-first.json" /tmp/positive-support.json
PYTHONPATH=. python "$floor/screen_neighbors.py" "$floor/port-first.json" /tmp/positive-neighbors.json
```

The updated calculation places all five regulator passives near P_U7, includes the backside spreader in the output copper and excludes stencil-only apertures from electrical obstacles. With 70 µm copper at 85 °C, the 0.075 mm mesh gives **0.7384 mΩ**, comprising 0.3562 mΩ input, 0.0757 mΩ common-source and 0.3065 mΩ output. The corresponding totals at 0.10 and 0.15 mm are 0.7385 and 0.7669 mΩ. The model reserves all 48 mm² on the back for the P19 source and fits 16 conventional transfers inside that rectangle. [Convergence](port-first-local-fine.json) · [Local-passive copper model](port-first-local-resistance.json) · [Original passives without clearing the source bridge](port-first-resistance.json)

The fan relay F_U15 can fit on the back at (37, 178) mm with its body inside the captured enclosure clearance. Four remaining components fit on the front. Their sampled positions avoid hard short circuits between new lands and existing tracks, but separate placements move the F_U2 fan regulator and its F_C1 input reservoir apart. The fan loop and switching-driver connections need new routes before this layout can qualify. A separate grid search allowing only resistor and capacitor displacement found no front switch-pair position near the takeoff in the 40 × 40 mm window. [Backside relay and displaced parts](port-first-back-relay.json) · [Front-only search](port-first-wide-neighbors.json) · [Restricted displacement](passive-only.json)

Earlier screens of the retained-filter, thermal-first and backside-FET placements are archived for comparison. The original finite and ideal-transfer models included stencil-only apertures in the package obstacles. That assumption can falsely constrict copper, so those earlier resistance numbers cannot establish an electrical limit. [Backside switch geometry](back-switches.json) · [Thermal-first geometry](thermal-first.json) · [Ideal-transfer estimates](copper-bounds.json) · [First finite-barrel estimates](finite-copper.json) · [Reference-preserving trial plates](workable-copper.json)

## Native copper and SET return

The first native preview that retained all required contours and assigned via nets gives 0.8923 mΩ with 14 new zones refilled. The layout still has 317 opens and two via drills within paste-target lands. [Native copper preview and reproducible patch](native-takeoff-preview/README.md)

The source uses a 47 nF local compensation capacitor around P_U5. The relocated 19 V regulator creates separate long drive and SET-sense paths. Using the repository’s two-pole amplifier and the stated 200–300 mm distributed-line cases, placing the 6.8 kΩ R23 within 5 mm of the regulator gives a minimum sampled phase margin of 47.70°. Placing it within 25 mm of the amplifier raises that minimum to 58.35°. The project’s original hypothetical loop screen uses 50° as its lower threshold. The updated study spans 3,072 cases per resistor location. It assumes 5–50 Ω small-signal output resistance, 40–100 Ω trace impedance and 1.5–1.9 × 10⁸ m/s propagation velocity. The actual OPA4192 and LT3080 device loops, trace geometry and coupled noise require verification. The next placement keeps R23 near P_U5. [Servo model](screen_servo_lines.py) · [Corners and results](servo-lines.json)

The integrated revision 650 trial includes all eight isolated-driver connections, the fixed production and test headers, local fan controls and the restored interlocks. [Copper cleanup and paired placement on signal revision 132](positive-stage-on-650/cleaned/README.md)

The LT3080 feedback study measures the original SET and raw-supply routing, the input capacitor and return geometry, and local alternatives for the shared +19 V and +12 V servo. [Feedback placement and raw-input budget](local-servo-study/README.md)
