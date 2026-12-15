"""C53 routes. Include the comparator supply and local reference returns."""

import c51_ports

BOARDS = dict(c51_ports.BOARDS, W="c53/power/power")
NETS = dict(c51_ports.NETS)
NETS["W.GND"] += " U18.2 R44.2 R46.2 C17.2 C39.2"
NETS["W.PROTECTED"] += " U18.5"
NETS["W.STAR5"] += " R16.1"
