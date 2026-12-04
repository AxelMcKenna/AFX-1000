# Positive regulator and protected load interfaces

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

The placement screen keeps every header and mounting hole fixed, uses the captured enclosure and installed body envelopes, and tests four orientations for the aligned common-source FETs on a 1 mm grid. No empty position for both packages passed in the 40 × 40 mm windows around the generator, E_J1 or E_J3. Within each window the screen first minimizes the number of occupied component sites, then the distance to the terminal. The follow-up brings the LT3080 with the backside P_C35 input and P_C37 output capacitors to the FET input, keeping the relative placement and mounting faces of those three parts.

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
