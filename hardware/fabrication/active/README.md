# Current hardware designs

The digital 5 V source now reaches the shutdown input of the negative 12 V regulator. [Revision 647](../staging/two-board-negative-regulator-enable-647/README.md)
[TBP50](../staging/two-board-fabrication-status-50/status.json) remains an earlier recorded selection.
Neither board is ready for fabrication.

| Design | Editable project | Review |
| --- | --- | --- |
| Signal main | [KiCad project](../../cad/signal_completion/native-routes-130/signal_main.kicad_pro) | [5 opens and missing codec footprint](../../cad/signal_completion/native-routes-130/README.md) |
| Power/protection | [KiCad project](../staging/two-board-negative-regulator-enable-647/power_protection.kicad_pro) | [273 opens and verified regulator enable](../staging/two-board-negative-regulator-enable-647/README.md) |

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
