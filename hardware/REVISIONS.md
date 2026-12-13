# Earlier AFX-1000 hardware revisions

Each result applies to the revision named here. For the current designs, see the [S07 engineering review](cad/engineering-07/README.md) and [P06-T4 cooling assembly](cad/engineering-07/cooling/t4/README.md).

## S06 signal and original P06 power boards

[Signal S06 and power P06 review](cad/engineering-06/README.md) · [Copper and clock comparison](cad/engineering-06/review.html) · [Searchable component and pin map](cad/engineering-06/bench.html)

[Etch review coordinates](cad/engineering-06/etch-review.csv) · [Clock routing](cad/engineering-06/signal/clock.svg) · [LT3045 sense, P01](cad/power_completion/kelvin-01/power.svg) · [Rear thermal contact options](cad/engineering-06/power/contact-options.svg) · [OpenSCAD fit study](cad/engineering-06/power/fit-review.scad) · [Portable checks for both review projects](cad/engineering-06/test_engineering.py)

S06 reserves space for the codec. The [routing experiment](cad/ess9292_routing/README.md) provides the baseline for the S07 reference capacitor comparison. The original P06 predates the [rear contact trial](cad/p06_contact_trial/README.md). Moving three passives increased the number of thermal windows that fit rectangular insulators at ±0.15 mm placement error from [eight](cad/pcb_review_06/contacts.svg) to ten. Both revised contacts are off centre.

The ten-layer power design closed 193 original opens and added two inner layers for the analog 5 V supply and fan input. The [eight-layer alternative](cad/power_completion/native-routes-3/README.md) retained three opens. See the [supply construction notes](cad/engineering-06/qualification.md).

### Outer copper plots

These S06 and original P06 copper plots use the front viewpoint, including the back layers. Select a plot for its native SVG.

**Signal main** · [Front copper](cad/engineering-06/signal/plots/signal_main-F_Cu.svg) · [Back copper](cad/engineering-06/signal/plots/signal_main-B_Cu.svg)

[![Signal board, front copper](cad/engineering-06/signal/plots/signal_main-F_Cu.png)](cad/engineering-06/signal/plots/signal_main-F_Cu.svg)

**Power and protection** · [Front copper](cad/engineering-06/power/plots/power_protection-F_Cu.svg) · [Back copper](cad/engineering-06/power/plots/power_protection-B_Cu.svg)

[![Power and protection board, back copper](cad/engineering-06/power/plots/power_protection-B_Cu.png)](cad/engineering-06/power/plots/power_protection-B_Cu.svg)

The earlier TBP73 AUX survey found 78 of 87 capacitor ground pins connected and 72 of 81 IC supply pins still awaiting regulator connections. Those counts describe TBP73. [TBP73 evidence](fabrication/staging/two-board-power-aux-local-distribution-native-03/final-review.json) · [AUX inventory](fabrication/staging/two-board-aux-distribution-survey-07/inventory.json)

## Cooling trials

The [T2 assembly](cad/engineering-07/cooling/README.md) paired a lighter finned base with ceramic posts, with two filled and capped ground vias under U20. The [T3 study](cad/engineering-07/cooling/windows/README.md) added paste-free ground openings at U20 and U101. The [T4 trial](cad/engineering-07/cooling/t4/README.md) retains those openings, changes two post bases and adds a third filled via. Use the matching board, shell and via schedule for each trial.

## Housing and mounting checks

The [r107 repair](cad/assembly_workflow/pcb_updates/r107/README.md) cleared two SDA traces and an LED via from the D_H4 washer area and added keepouts. The [r125 assembly](cad/assembly_workflow/pcb_updates/r125/README.md) covered 86 modeled roles and 169 clearance checks. The [placement comparison](cad/engineering-06/power/mechanical-freshness.json) shows subsequent changes. Repeat those checks with the selected boards before relying on the clearances.

## Sealed r6 housing and r5 lever

**Unpowered fit prototype only.** The [r6 package](cad/two_board_print_01/README.md) contains 67 checked STL designs. It predates the updated touch mounts, removable lever and T4 cooling assembly. The largest split part is 175 × 192.4 × 43.6 mm before brim. Follow the [print order](cad/two_board_print_02/README.md) for the four test coupons, tray and lid.

[Print-first kit](cad/two_board_print_02/TBH01-r6-print-first-kit.zip) · [Full print package](cad/two_board_print_01/TBH01-r6-print-package.zip)

[![Assembled r6 housing with control-panel apertures, viewed from the front](../docs/assets/hardware/afx1000-cad-front.jpg)](../docs/assets/hardware/afx1000-cad-front.jpg)

| Rear connector panel | Open shell and PCB supports |
| --- | --- |
| [![Rear view of the r6 housing and removable connector panel](../docs/assets/hardware/afx1000-cad-rear.jpg)](../docs/assets/hardware/afx1000-cad-rear.jpg) | [![Open r6 housing showing the internal mounting posts](../docs/assets/hardware/afx1000-cad-open.jpg)](../docs/assets/hardware/afx1000-cad-open.jpg) |

[Housing and two-board placement overview](cad/two_board_print_01/preview-r6.png)

The [r5 lever kit](cad/two_board_print_03/TBH03-lever-retention-r5.zip) replaces the original bracket and adds a removable bearing cap. The housing and lever arm are unchanged. See the [assembly instructions and checks](cad/two_board_print_03/README.md).

[![R5 lever CAD assembly with replacement bracket, removable bearing cap and thrust shims](../docs/assets/hardware/afx1000-cad-lever.jpg)](../docs/assets/hardware/afx1000-cad-lever.jpg)

## Earlier standalone variants

The [B1 5 V budget prototype](budget/README.md) and [A0.2 higher-headroom carrier](electrical/README.md) each have their own board layouts, enclosure files, estimates and draft fabrication outputs. See the [power-board review](fabrication/staging/two-board-overvoltage-reference-657/README.md) and [fabrication inventory](fabrication/README.md) for earlier checkpoints.
