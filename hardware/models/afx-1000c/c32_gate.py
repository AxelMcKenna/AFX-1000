"""Relay-drive sensitivity. Lumped gate capacitance and injected charge, not a FET macromodel."""

import itertools
import math

import c31_logic
from c32_build import BASE

from hardware.electronics.common.netlists import number


def settle(initial, target, limit, ohms, nf):
    assert target < limit < initial
    return ohms * nf / 1000 * math.log((initial - target) / (limit - target))


def check(parts, pins, *, buffered=False, h1=False):
    logic = c31_logic.check(parts, pins, filtered=True, buffered=buffered, h1=h1)
    for ref, nets in {
        "Q2": "GATE GND GAIN_LOW",
        "C34": "RELAY_GATE GND",
        "C35": "GATE GND",
        "R55": "SEND GATE",
        "R56": "GATE GND",
        "D2": "+5V GAIN_LOW",
    }.items():
        assert pins[ref] == {str(i): n for i, n in enumerate(nets.split(), 1)}
    for key in ("GATE", "RELAY_GATE"):
        expected = {"GATE": {"C35", "R55", "R56", "Q2"}, "RELAY_GATE": {"C34", "R30", "R31", "U27", "Q1"}}
        assert {r for r in pins if key in pins[r].values()} == expected[key]
    for q in ("Q1", "Q2"):
        assert parts[q].findtext("value") == "AO3400A"
        assert parts[q].findtext("footprint") == "Package_TO_SOT_SMD:SOT-23"

    def value(ref):
        return number(parts[ref].findtext("value"))

    assert value("R55") == 1500 and value("R56") == 34000
    assert all(math.isclose(value(c), 10e-9) for c in ("C34", "C35"))
    fw = BASE.parents[1] / "firmware"
    assert "gainMode.Init(seed::D14, GPIO::Mode::OUTPUT)" in (fw / "BoardIO.h").read_text()
    assert "dryWaitMs = 20, settleMs = 30" in (fw / "ConnectionMode.h").read_text()
    # Worst-case 12 nF external plus 2 nF assumed effective internal. Allow
    # 100 ohm driver impedance in addition to the output offsets during discharge.
    drives = {}
    for ref, r, tol, voh, vol in [("Q1", "R30", 0.015, 2.9, 0.1), ("Q2", "R55", 0.002, 2.7, 0.2)]:
        corners = []
        for a, b in itertools.product((-1, 1), repeat=2):
            series = value(r) * (1 + a * tol)
            shunt = value("R31") * (1 + b * 0.002)
            drive = series + 100
            z = drive * shunt / (drive + shunt)
            on = z * (voh / drive - 1e-6)
            off = z * (vol / drive + 1e-6)
            fall = settle(3.6, off, 0.4, z, 14)
            rise = settle(on, 0, on - 2.5, z, 14)
            # If the driver never relinquishes the high state, model U27
            # as a 1 mA sink until the gate reaches its 0.4 V screen.
            clamp = None
            if ref == "Q1":
                zc = series * shunt / (series + shunt)
                clamp = settle(3.6, zc * (3.6 / series + 1e-6 - 1e-3), 0.4, zc, 14)
            corners.append((on, off, fall, rise, clamp, 3600 / series))
        on = min(x[0] for x in corners)
        off, fall, rise, clamp, peak = (max(x[i] or 0 for x in corners) for i in range(1, 6))
        assert on > 2.55 and off < 0.20 and max(fall, rise, clamp or 0) < 250
        drives[ref] = dict(
            on_V=round(on, 5),
            off_V=round(off, 5),
            fall_us=round(fall, 2),
            rise_us=round(rise, 2),
            clamp_us=round(clamp, 2) if clamp else None,
            initial_mA=round(peak, 4),
        )
    # With neither device driving, bleed time must be tested independently.
    # Test high leakage and a negative control. No assumption of a nominal clamp.
    shunt = value("R31") * 1.002
    decay = {}
    for leakage in (1, 5, 10, 11, 12):
        target = shunt * leakage * 1e-6
        decay[str(leakage)] = round(settle(3.6, target, 0.4, shunt, 14), 2) if target < 0.4 else None
    assert decay["11"] < 2500 and decay["12"] is None
    # Impulsive positive drain coupling. Ignore all bleed during injection.
    # 1.8 nC is typical Qgd in the manufacturer's switching test only.
    pulses = {}
    for path, initial in [
        ("Q1", drives["Q1"]["off_V"]),
        ("Q2", drives["Q2"]["off_V"]),
        ("floating", shunt * 11e-6),
    ]:
        pulses[path] = {str(q): round(initial + q / 8, 5) for q in (0.5, 1.8, 3.6)}
    assert pulses["Q1"]["1.8"] < 0.4 and pulses["floating"]["3.6"] > 0.65
    return logic | dict(
        fet_datasheet_sha256="9c60d0b6c1ddc7609a4b788a91181468d8ffe6c3e9ba425c3d8ffc5ba88c5033",
        drive_model=drives,
        passive_fall_us_by_uA=decay,
        injection_peak_V_by_nC=pulses,
        active_delay_allocation_us=250,
    )
