"""DC terminals for the matched C45B and C46-M1 layouts."""

import c35_ports

BOARDS = {"A": "c46/audio/insert", "W": "c46/power/power"}
NETS = {
    **c35_ports.NETS,
    "A.GND": (
        "J_PWR1.2 J_AUD1.5 J_BP2.6 J24.2 Q1.2 Q2.2 U29.4 J_IN1.2 J_IN2.2 J_OUT1.2 J_OUT2.2 "
        "U39.2 U27.2 R58.2 R501.2 R542.2 R500.2 C500.2 U26.2 U32.2 D1.2"
    ),
    "A.VIN5": "J_PWR1.1 F1.1",
    "A.FUSED5": "F1.2 U39.1 R60.1 R542.1",
    "A.+5V": "U39.5 K1.1 K3.1 U27.6 U27.3 R500.1 R57.1 D2.1 C500.1",
    "A.COIL_LOW": "Q1.3 K1.16",
    "A.GAIN_LOW": "Q2.3 R541.2 D2.2",
    "A.K3_RETURN": "R541.1 K3.8",
}
