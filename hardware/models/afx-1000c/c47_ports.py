"""C47B terminals. First pad is the reference for each copper network."""

import c46_ports

BOARDS = dict(c46_ports.BOARDS, A="c47/audio/insert")
NETS = {
    **c46_ports.NETS,
    "A.GAIN_LOW": "Q2.3 R543.2 R545.2 D2.2",
    "A.K3_RETURN": "K3.8 R541.1 R544.1",
    "A.BALLAST_A": "R541.2 R543.1",
    "A.BALLAST_B": "R544.2 R545.1",
}
