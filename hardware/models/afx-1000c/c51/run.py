"""Independent C51 restart calculation and matched switch pulses. Units V, ms, kOhm, uF, mA."""

import json
import math
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent


def bounds(offset=0.0):
    """Allow independent local reference errors in volts at U14 and U1 with respect to C1."""
    z = 60.4 * 150 / (60.4 + 150)
    zlo, zhi = 0.985 * z, 1.015 * z
    tau_min, tau_max = 0.8 * zlo, 1.2 * zhi
    leak = 0.0045 * zhi
    high = 4.5 / (1 + 60.4 * 1.015 / (150 * 0.985)) - leak
    low = 1.67 * 0.985
    rise = 1.67 * 1.015 * 1.025 * 1.05 + offset
    # Max slew for inputs 0..5.5 and initial ON >= -200 mV. Stable upstream, U12 off.
    slew = ((5.5 + 0.2) / (60.4 * 0.985) + 0.2 / (150 * 0.985) + 0.0045) / 0.8
    assert slew * 365 * 1.015 * 20e-6 < 0.002
    delta = 365 * 1.015 * 0.0002 + 0.002 + offset
    # At any falling crossing the main pin remains above its highest rising threshold.
    main = 0.95 * low - offset - delta
    assert main > 1.223
    # Fastest possible decay to cutoff. Use independent worst bounds.
    gap = tau_min * math.log((0.95 * low - offset + leak) / (1.116 + delta + leak))
    tap = (high - 0.05 + leak) * math.exp(-10 / tau_min) - leak
    assert tap - offset > 1.67 * 1.015 and gap > 6
    # Include pull-up settling with 6.5 uA total leakage, Cload <=50p and VT+ <=0.70 VDD.
    pull = 68.1 * 1.015
    end = 4.5 - 0.0065 * pull
    wait = -pull * 50e-6 * math.log1p(-0.70 * 4.5 / end)
    latest = tau_max * math.log((high + 0.2) / (high - rise)) + 420 + wait
    assert latest < 480 and 0.4 < 0.24 * 4.5 and end > 0.70 * 4.5
    assert 5.5 / (68.1 * 0.985) + 0.0065 < 1
    # Discharged start only. With arbitrary unpowered dwell or partial backfeed, remeasure.
    return dict(
        reference_error_V=offset,
        ON_min_V=round(high, 5),
        main_at_reset_V=round(main, 5),
        separation_ms=math.floor(gap * 1000) / 1000,
        tap_min_V=round(tap, 5),
        deadline_high_margin_V=round(end - 0.70 * 4.5, 5),
        latest_arm_ms=math.ceil(latest * 1000) / 1000,
        earliest_arm_ms=180,
    )


def simulate(width, cap, delay, step):
    text = (HERE / "switch.cir").read_text()
    edge = 331 - width
    text = text.replace("295m 5.35 295.001m", f"{edge}m 5.35 {edge}.001m").replace("0 .8u", f"0 {cap}u")
    text = text.replace(".300-v(timer)", f"{delay / 1000}-v(timer)").replace(
        "5u 900m 0 5u", f"{step}u 900m 0 {step}u"
    )
    out = subprocess.run(["ngspice", "-b"], input=text, capture_output=True, text=True, check=True)
    n = {k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+0-9.eE]+)", out.stdout, re.M)}
    z = 60.4 * 150 / 210.4
    peak = 5.35 * z / 60.4 * (1 - math.exp(-edge / (z * cap)))
    expected = peak * math.exp(-width / (z * cap)) - 0.0045 * z
    assert abs(n["sense"] - expected) < 0.002 and abs(n["main"] - expected + 0.073) < 0.002
    retained = n["timer"] > 0.001
    assert retained == (n["sense"] > 1.67 * 0.985)
    arm = n["arm"] * 1000 - 331
    if n["main"] <= 1.116:
        assert not retained and arm > delay
    if width == 36 and cap == 0.8:
        assert n["main"] < 1.076 and arm > delay
    return dict(
        off_ms=width,
        C1_uF=cap,
        delay_ms=delay,
        main_V=n["main"],
        on_V=n["sense"],
        retained=retained,
        arm_after_return_ms=round(arm, 4),
    )


def verify(spice=False, save=False):
    path = HERE / "switch.json"
    if spice:
        rows = []
        for cap in (0.8, 1.2):
            for width in (10, 20, 30, 36, 45, 60):
                for delay in (180, 300, 420):
                    a, b = [simulate(width, cap, delay, s) for s in (5, 2)]
                    assert (
                        a["retained"] == b["retained"]
                        and abs(a["arm_after_return_ms"] - b["arm_after_return_ms"]) < 0.025
                    )
                    rows.append(b)
        if save:
            path.write_text(json.dumps(rows, indent=2) + "\n")
        assert json.loads(path.read_text()) == rows
    rows = json.loads(path.read_text())
    assert len(rows) == 36 and all(not r["retained"] for r in rows if r["main_V"] <= 1.116)
    return [bounds(), bounds(0.020)]


if __name__ == "__main__":
    print(verify(True))
