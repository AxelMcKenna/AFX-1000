# Startup permission route

The PRE_ANALOG_OK output at M_U12 pin 11 connects to M_J4 pin 2 and M_R114 pin 1 through 20.75 mm of 0.21 mm copper and one 0.30 mm drilled via. The local WINDOWS_OK trace moves sideways at its original 0.20 mm width. No components move. [Native geometry](geometry.json)

The same copper joins exactly the intended physical lands on power revision 640 and on the interim revision 642 board identified in the preflight results. The reconstruction keeps the starting board’s saved fills, so each copy can be opened and refilled independently in KiCad. [Preflight results](preflight.json)

On the cumulative board, the complete native solve yielded 277 opens and 463 filled zone/layer fields. All 463 saved fields matched that solve. The two PRE_ANALOG_OK sections and the reshaped WINDOWS_OK trace have adjacent ground outside terminal clearances. The route splits one In5 ground region into two areas. The smaller area has two plated contacts bonded to both main ground planes and the larger has 58. The nearest bonds are 0.80 mm and 1.77 mm from the route, respectively. No retained adjacent trace crosses both areas. [Measured copper and source hashes](native-review.json)

From the repository root, reconstruct the route on power revision 640 with the following command. For interactive editing and DRC, open the reconstructed PCB in a copy of the parent KiCad project with its original board filename and project rules.

```sh
python hardware/fabrication/staging/two-board-startup-permit-route-study-01/apply_route.py \
  hardware/fabrication/staging/two-board-clamp-input-bypass-640/power_protection.kicad_pcb \
  /tmp/afx-power-permit.kicad_pcb
```
