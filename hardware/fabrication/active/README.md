# Current hardware designs

[Signal S06 and power P06 review](../../cad/engineering-06/README.md) · [Copper and clock comparison](../../cad/engineering-06/review.html) · [Searchable component and pin map](../../cad/engineering-06/bench.html)

Both boards remain under engineering review. Open the latest power routing checkpoint below for the editable project and its verification results.

## Power/protection

**Ten-layer routing option** — KiCad reports zero opens after refill and reload, zero other violations and zero schematic differences. The isolated-reference ERC warnings remain at N_U19 and N_U24. Two new inner layers connect the analog supply and fan feed. The fabricator must confirm the stackup and the installed links need loaded testing. [Editable project](../../cad/engineering-06/power/power_protection.kicad_pro) · [Verification and release limits](../../cad/engineering-06/README.md) · [Eight-layer alternative with 3 opens](../../cad/power_completion/native-routes-3/README.md)

The [earlier thermal survey](../../cad/power_completion/thermal-clearance-02/README.md#thermal-review) shows four clear contact areas after 16 rear placement changes. The remaining six projected contacts overlap 31 component courtyards. The [routed parent](../../cad/power_completion/native-routes-0/README.md) had 44 overlaps. The [earlier rear ground pours](../../cad/power_completion/thermal-clearance-02/README.md#rear-ground-spreaders) add 301.72 mm². The [new contact study](../../cad/power_completion/kelvin-01/contact-options.svg) identifies eight possible patches, with five centered. The [mounting check](../../cad/power_completion/kelvin-01/mounts.json) covers the 22 main washer locations. Update the stale housing capture before repeating the installed fit checks. Confirm the heat spreader design, live node isolation and enclosure fit before fabrication.

An earlier placement trial moves P_R47 clear of the P03 thermal interface, reducing the overlapping backside courtyards from eight to seven. [Thermal placement check](../staging/two-board-negative-regulator-pin-correction/local-regulator-and-efuse-routing/mount-and-ground-clearance/dual-regulator-enable/negative-19v-output/negative-12v-distribution/negative-switcher-feedback/regulator-thermal/lt3471-input-bypass/parallel-analog-efuse-bank/front-bypass/lt3090-dd-lands/watchdog-enable/monitor-and-boost-feedback/analog-servo-compensation/negative-output-window-sense/reference-via-clearance/negative-12v-overvoltage-sense/negative-converter-soft-start/monitor-ic-supply/protected-monitor-feeder/bias-window-interlock/analog-efuse-input/negative-bias-filter-review/reference-divider-review/thermal-pad-edge/tim.json)

In the historical 235-open revision, P_U10 ties pin 8 of the LT3090IDD to RAW_N22 and P_U11 ties it to RAW_N17. Analog Devices assigns pin 8 to GND, pins 1 and 2 to IN, and pins 9 and 10 to OUT. That revision also reverses those input and output connections. The working layout corrects all 22 pad assignments and restores twenty-two connections across the regulators and analog eFuses. Both negative regulators now receive their enable voltage from the filtered digital supply. The −19 V output reaches its downstream load group, and the −12 V output reaches connector P_J2 and its voltage monitor divider. The LT3471 negative feedback pin reaches its divider and compensation network. Six plated vias now conduct heat from the −12 V regulator’s exposed pad to backside copper. The third analog eFuse now connects to both bank rails. The fan watchdog enable pull-up now sits beside its controller. The positive boost feedback pin now reaches its divider, and the negative overvoltage monitor reaches its sense resistor. The analog servo compensation capacitor now connects directly below the OPA2192. The negative converter now reaches its local soft-start capacitor and pull-up. The analog eFuse input stud reaches the bank. KiCad reported 197 open connections at that checkpoint. A full-board comparison on its feeder parent found reduced ground coverage beneath 21 existing trace sections. The low-range LT3471 now reaches its 100 nF input bypass on the component face. This recovers 6.61 mm² of backside courtyard in the original module’s thermal-contact allowance. Eight existing backside courtyards still intersect that allowance, and installed thermal contact remains unverified. The remaining routing, full-board checks and regulator thermal margins still require verification before power-up. [197-open eFuse checkpoint](../staging/two-board-negative-regulator-pin-correction/local-regulator-and-efuse-routing/mount-and-ground-clearance/dual-regulator-enable/negative-19v-output/negative-12v-distribution/negative-switcher-feedback/regulator-thermal/lt3471-input-bypass/parallel-analog-efuse-bank/front-bypass/lt3090-dd-lands/watchdog-enable/monitor-and-boost-feedback/analog-servo-compensation/negative-output-window-sense/reference-via-clearance/negative-12v-overvoltage-sense/negative-converter-soft-start/monitor-ic-supply/protected-monitor-feeder/bias-window-interlock/analog-efuse-input/README.md) · [Pinout correction](../staging/two-board-negative-regulator-pin-correction/README.md) · [LT3090 datasheet, DD package pin configuration, page 2](https://www.analog.com/media/en/technical-documentation/data-sheets/3090fa.pdf)

## Signal main

KiCad reports zero open connections among placed parts. Ground on In1, In4 and B.Cu covers the nominal codec body at the center of its reservation. A_U201 still needs a verified ES9292QPRO land and stencil pattern, placement and routing. [Editable project](../../cad/engineering-06/signal/signal_main.kicad_pro) · [Signal checks](../../cad/signal_completion/codec-support-01/README.md)

## Earlier revisions

The 235-open layout and TBP50 retain their original verification scope. [235-open power layout](../staging/two-board-overvoltage-reference-657/README.md) · [TBP50 selection](../staging/two-board-fabrication-status-50/status.json)

Supporting inventories retain their own revision scope; the latest [control-return survey](../staging/two-board-control-return-survey-after-08/survey.json) covers TBP67. Earlier inventories cover [startup connectivity](../staging/two-board-startup-connectivity-survey-06/README.md),
[local startup cells](../staging/two-board-startup-cell-survey-04/README.md) and
[current AUX distribution](../staging/two-board-aux-distribution-survey-07/inventory.json).
The [fabrication inventory](../README.md) records remaining electrical, mechanical,
manufacturing and qualification work. The earlier module-level selections in
[scope.json](../scope.json) remain reference checkpoints for the consolidation.

Browse [retained experiments](../experiments/README.md) separately. The
[workspace catalog](../workspace-catalog.json) records the earlier TBP50 selection,
module references, immediate review inputs, and retained history/experiments.
These categories organize the workspace; they do not change any review's scope.

Native designs and evidence remain at their recorded `staging/` paths so source
hashes, imported libraries and historical comparisons retain their meaning.
