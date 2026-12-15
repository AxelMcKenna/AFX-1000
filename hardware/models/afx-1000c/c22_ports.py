"""Carrier terminals for the C22 DC extractor."""

from c21_dc import NETS as original

BOARDS = {"W": "c22/power/power"}
NETS = {k: v for k, v in original.items() if k.startswith("W.")}
NETS["W.GND"] += " U4.3 U4.9 U4.11 R18.2 U3.7"
NETS["W.STAR5"] = "U1.6 U4.5 J4.1 J4.3 U2.1 U3.14"
NETS["W.REG5"] = "U4.1 J3.1 R17.1"
