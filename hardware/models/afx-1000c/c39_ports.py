"""Separate the two winding returns before the common C39 clamp."""

import c38_ports

BOARDS = {"A": "c39/audio/insert"}
NETS = {
    **c38_ports.NETS,
    "A.GAIN_LOW": "Q2.3 R540.2 R541.2",
    "A.K2_RETURN": "R540.1 K2.8",
    "A.K3_RETURN": "R541.1 K3.8",
}
