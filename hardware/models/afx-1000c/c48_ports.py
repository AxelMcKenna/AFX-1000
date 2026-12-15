"""Include C26 as a measurement terminal on the C48B panel."""

from c21_dc import NETS as original

BOARDS = {"P": "c48/controller/panel"}
NETS = {key: v for key, v in original.items() if key.startswith("P.")}
NETS["P.+5V"] += " C26.1"
NETS["P.GND"] += " C26.2"
