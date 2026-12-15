"""C38 DC terminal ordering. Source first, then loads for each net."""

BOARDS = {"A": "c38/audio/insert"}
NETS = {
    "A.GND": (
        "J_PWR1.2 J_AUD1.5 J_BP2.6 J24.2 Q1.2 Q2.2 U28.4 U29.4 J_IN1.2 J_IN2.2 J_OUT1.2 J_OUT2.2 "
        "U39.2 U27.2 R58.2 R501.2 U26.2 U35.3 U38.3 U32.2"
    ),
    "A.VIN5": "J_PWR1.1 F1.1",
    "A.FUSED5": "F1.2 U39.1",
    "A.+5V": "U39.5 K1.1 K2.1 K3.1 U28.8 U27.6 U27.3 R500.1 R57.1 D410.1 D412.1 C500.1",
    "A.COIL_LOW": "Q1.3 K1.16",
    "A.GAIN_LOW": "Q2.3 K2.8 K3.8",
}
