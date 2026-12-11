# Current hardware designs

Both boards remain under engineering review. Open the latest power routing checkpoint below for the editable project and its verification results.

## Power/protection

**Current working layout** — KiCad measures 193 open connections. It includes the local comparator and amplifier bypasses and the load-side 5 V sensing connection. Removing and restoring the new via reproduces the parent and child pad groups. A complete refill preserved all 193 opens. DRC found zero other violations or schematic parity findings. [Editable 193-open project](../../cad/power_completion/native-routes-193/power_protection.kicad_pro) · [Routing and verification](../../cad/power_completion/native-routes-193/README.md)

A separate placement trial moves P_R47 clear of the P03 thermal interface, reducing the overlapping backside courtyards from eight to seven. [Thermal placement check](../staging/two-board-negative-regulator-pin-correction/local-regulator-and-efuse-routing/mount-and-ground-clearance/dual-regulator-enable/negative-19v-output/negative-12v-distribution/negative-switcher-feedback/regulator-thermal/lt3471-input-bypass/parallel-analog-efuse-bank/front-bypass/lt3090-dd-lands/watchdog-enable/monitor-and-boost-feedback/analog-servo-compensation/negative-output-window-sense/reference-via-clearance/negative-12v-overvoltage-sense/negative-converter-soft-start/monitor-ic-supply/protected-monitor-feeder/bias-window-interlock/analog-efuse-input/negative-bias-filter-review/reference-divider-review/thermal-pad-edge/tim.json)

In the historical 235-open revision, P_U10 ties pin 8 of the LT3090IDD to RAW_N22 and P_U11 ties it to RAW_N17. Analog Devices assigns pin 8 to GND, pins 1 and 2 to IN, and pins 9 and 10 to OUT. That revision also reverses those input and output connections. The working layout corrects all 22 pad assignments and restores twenty-two connections across the regulators and analog eFuses. Both negative regulators now receive their enable voltage from the filtered digital supply. The −19 V output reaches its downstream load group, and the −12 V output reaches connector P_J2 and its voltage monitor divider. The LT3471 negative feedback pin reaches its divider and compensation network. Six plated vias now conduct heat from the −12 V regulator’s exposed pad to backside copper. The third analog eFuse now connects to both bank rails. The fan watchdog enable pull-up now sits beside its controller. The positive boost feedback pin now reaches its divider, and the negative overvoltage monitor reaches its sense resistor. The analog servo compensation capacitor now connects directly below the OPA2192. The negative converter now reaches its local soft-start capacitor and pull-up. The analog eFuse input stud reaches the bank. KiCad reported 197 open connections at that checkpoint. A full-board comparison on its feeder parent found reduced ground coverage beneath 21 existing trace sections. The low-range LT3471 now reaches its 100 nF input bypass on the component face. This recovers 6.61 mm² of backside courtyard in the original module’s thermal-contact allowance. Eight existing backside courtyards still intersect that allowance, and installed thermal contact remains unverified. The remaining routing, full-board checks and regulator thermal margins still require verification before power-up. [197-open eFuse checkpoint](../staging/two-board-negative-regulator-pin-correction/local-regulator-and-efuse-routing/mount-and-ground-clearance/dual-regulator-enable/negative-19v-output/negative-12v-distribution/negative-switcher-feedback/regulator-thermal/lt3471-input-bypass/parallel-analog-efuse-bank/front-bypass/lt3090-dd-lands/watchdog-enable/monitor-and-boost-feedback/analog-servo-compensation/negative-output-window-sense/reference-via-clearance/negative-12v-overvoltage-sense/negative-converter-soft-start/monitor-ic-supply/protected-monitor-feeder/bias-window-interlock/analog-efuse-input/README.md) · [Pinout correction](../staging/two-board-negative-regulator-pin-correction/README.md) · [LT3090 datasheet, DD package pin configuration, page 2](https://www.analog.com/media/en/technical-documentation/data-sheets/3090fa.pdf)

## Signal main

KiCad reports zero open connections among placed parts. A_U201, the ES9292QPRO codec, still needs a verified land and stencil pattern before its connections can be completed. [Editable KiCad project](../../cad/signal_completion/native-routes-135/signal_main.kicad_pro) · [Signal routing and codec status](../../cad/signal_completion/native-routes-135/README.md)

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
