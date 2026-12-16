"""Extract the two sides of U19 separately, including its logic supply and local returns."""

import c53_ports

BOARDS = dict(c53_ports.BOARDS, W="c54/power/power")
NETS = dict(c53_ports.NETS)
NETS["W.GND"] += " U19.5 U19.11 U1.8 C40.2 C41.2 C42.2"
NETS["W.PROTECTED"] += " U19.3"
NETS["W.STAR5"] = NETS["W.STAR5"].replace("J4.1", "U19.1 U19.2")
NETS["W.VIN_SEED"] = "J4.1 U19.9 U19.10"
