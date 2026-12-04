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
