# Rail supervision routes on power revision 655

ANA_OUTPUT_OK connects E_U18 pin 14 to E_U39 pin 3 in 40.03 mm. E28_AUX_SENSE connects E_U19 pin 1 to the E_R138/E_R139 divider in 8.91 mm. The fan bypass capacitor F_C4 moves 0.79 mm in X and 0.38 mm in Y. The combined copper uses four new plated transfers. KiCad reload verifies the two joins, reducing the parent from 259 to 257 open connections and preserving all other pad groups. [Native preflight](preflight.json) · [Analog route](../analog-output-monitor-on-653/README.md) · [Auxiliary route](../auxiliary-supervisor-sense-on-653/README.md)

A 0.170 mm shift of the first internal bend on ANA_OUTPUT_OK preserves full-width adjacent ground in the local filled-field measurement. The two segments clear neighboring In5 copper by 0.310 mm. [Geometry and comparison source](bend-clearance.json)

Apply the patch with `git apply --unidiff-zero` to a copy of the revision 655 project. Forward replay produces the raw candidate hash in the native preflight. Reverse replay reproduces the parent byte for byte. This study records the raw routing change. The active project index identifies the selected, refilled design. [Routing patch](routing.patch) · [Parent board](../two-board-fan-watchdog-overvoltage-655/README.md) · [Active projects](../../active/README.md)
