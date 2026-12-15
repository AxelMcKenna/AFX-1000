"""C51 supervisor pin and supply changes on W, with the C49 insert geometry."""

import c47_ports

BOARDS = dict(c47_ports.BOARDS, W="c51/power/power")
NETS = dict(c47_ports.NETS)
NETS["W.GND"] = NETS["W.GND"].replace("U14.1", "U14.2")
NETS["W.PROTECTED"] += " U14.6"
