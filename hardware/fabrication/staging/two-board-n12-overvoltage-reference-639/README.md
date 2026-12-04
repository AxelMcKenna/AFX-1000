# Negative 12 V output overvoltage reference

Pin 11 of the TLV1824DR comparator (N_U15) now joins the reference divider group at N_R46 pin 2. The front trace enters the comparator land and the back trace joins the existing divider trace. [Terminal contacts](terminal-contacts.json) The connection uses 2.36 mm of 0.27 mm copper across the front and back and one 0.30 mm plated drill. The adjacent ground planes cover both traces outside the terminal clearances. The closest via bonded to both ground planes is 0.90 mm from the reference via. [Route](layout.json) · [Ground and neighboring copper](reference-review.json)

Removing the added copper and refilling restores all previous pad groups and fills. KiCad reports 282 opens, zero geometry violations, zero schematic-parity issues and two existing ERC warnings. Threshold accuracy and transient response require assembled hardware testing. [Retained native source](retained-source.json) · [Trace cut](reverse.json) · [Connectivity](connectivity.json) · [Native verifier](verify_reference.py) · [DRC](drc.json)

The previous [negative output capacitor review](../two-board-n12-output-capacitor-638/README.md) records the high-current route, resistance assumptions, and remaining hardware checks.
