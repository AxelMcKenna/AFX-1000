"""Bound the two RUN paths for a common input. SI except ms, kOhm, uF, mA."""

import argparse
import json
import math
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent


def bounds(c1=(0.9, 1.1), c34=(4.1, 4.9), r34=10, err=0.002, threshold=3.08):
    z = 60.4 * 150 / (60.4 + 150)
    gain = 1 / (1 + 60.4 * 1.015 / (150 * 0.985))
    amin, amax = z * 0.985 * c1[0], z * 1.015 * c1[1]
    bmin, bmax = r34 * (1 - err) * c34[0], r34 * (1 + err) * c34[1]
    # x follows RUN through R34 and C34 with R35 unloaded. y is the
    # normalized ON response. Both start at zero. Bound actual initial
    # voltages and all leakage as constant offsets in the adverse direction.
    assert z * 1.015 * 0.0045 <= 0.20 and r34 * (1 + err) * 0.0085 <= 0.10
    assert 365 * 1.015 * 0.0002 < 0.075
    p = max(1.0, bmax / amin)
    q = min(1.0, bmin / amax)
    assert 0 < q < 1 < p
    join = (p - 1) / (p - q)

    def envelope(x):
        if x <= join:
            return q * join * (x / join) ** p
        return 1 - p * (1 - join) * ((1 - x) / (1 - join)) ** q

    # Numerical check of the two boundary inequalities, including the join.
    for x in [join] + [k / 10000 for k in range(1, 10000)]:
        y = envelope(x)
        slope = p * y / x if x <= join else q * (1 - y) / (1 - x)
        assert 0 <= y <= x and p * y / x - 1e-11 <= slope <= q * (1 - y) / (1 - x) + 1e-11

    def main(v):
        x = (v - 0.10) / 5.5
        # 75 mV for R36 and 2 mV for dynamic lag. Check both in circuit.
        return gain * 5.5 * envelope(x) - 0.20 - 0.075 - 0.002

    trip = threshold * 0.98
    high = main(trip)
    low = main(trip * 0.90)
    # Use the fastest fall of the *lower bound*, not that of the pin.
    rate = gain * 5.5 / amin
    return dict(
        p=round(p, 6),
        q=round(q, 6),
        join=round(join, 6),
        main_at_threshold_V=round(high, 5),
        main_at_overdrive_V=round(low, 5),
        max_fall_V_per_ms=round(rate, 6),
        separation_us=math.floor(1000 * max(0, low - 1.116) / rate),
    )


def simulate(width, step):
    text = (HERE / "switch.cir").read_text()
    assert text.count("295m 5.35 295.001m") == 1
    edge = 331 - width
    text = text.replace("295m 5.35 295.001m", f"{edge}m 5.35 {edge}.001m")
    text = text.replace(".tran 5u 800m 0 5u", f".tran {step}u 800m 0 {step}u")
    result = subprocess.run(["ngspice", "-b"], input=text, capture_output=True, text=True, check=True)
    nums = {k: float(v) for k, v in re.findall(r"^(\w+)\s+=\s+([-+0-9.eE]+)", result.stdout, re.M)}
    output = []
    for tag, c1, r34, c34, threshold in (("49", 0.8, 6.81, 12, 2.93), ("50", 0.9, 10, 4.9, 3.08)):
        main = nums["main" + tag]
        filt = nums["filter" + tag]
        z = 60.4 * 150 / (60.4 + 150)
        onset = 5.35 * z / 60.4 * (1 - math.exp(-edge / (z * c1)))
        expect = onset * math.exp(-width / (z * c1)) - z * 0.0045 - 0.365 * 0.2
        assert abs(main - expect) < 0.002
        # Include the 40 ohm asserted sink and remove the R35 load if
        # U14 releases before RUN returns (the C50 20 ms example).
        z = r34 * 68.14 / (r34 + 68.14)
        peak = z * (5.35 / r34 - 0.002)
        onset = peak * (1 - math.exp(-edge / (z * c34)))
        release = 270 - z * c34 * math.log1p(-threshold * 0.98 * 1.012 / peak)
        held = min(width, release - edge)
        assert held > 0
        expect = (onset + z * 0.002) * math.exp(-held / (z * c34)) - z * 0.002
        if held < width and expect > threshold * 0.98:
            # If the filter then falls through the threshold, the sink
            # reasserts and the last part again discharges through R35.
            free = min(
                width - held, r34 * c34 * math.log((expect + r34 * 0.002) / (threshold * 0.98 + r34 * 0.002))
            )
            expect = (expect + r34 * 0.002) * math.exp(-free / (r34 * c34)) - r34 * 0.002
            expect = (expect + z * 0.002) * math.exp(-(width - held - free) / (z * c34)) - z * 0.002
        elif held < width:
            expect = (onset + z * 0.002) * math.exp(-width / (z * c34)) - z * 0.002
        assert abs(filt - expect) < 0.002, (width, tag, filt, expect)
        retained = nums["timer" + tag] > 0.001
        assert retained == (filt > threshold * 0.98)
        delay = 1000 * nums["deadline" + tag] - 331
        assert delay < 20 if retained else delay > 270
        if tag == "50":
            assert main > 1.116 or not retained
        if width == 36:
            if tag == "49":
                assert main < 1.076 and retained
            else:
                assert main > 1.223 and not retained
        output.append(
            dict(
                revision="C" + tag,
                width_ms=width,
                main_V=main,
                filter_V=filt,
                retained=retained,
                deadline_after_return_ms=round(delay, 3),
            )
        )
    return output


def verify(spice=False, save=False):
    checks = {
        "screened": bounds(),
        "wide": bounds((0.8, 1.2), (3.5, 5.64)),
        "original": bounds((0.8, 1.2), (5, 12), 6.81, 0.015, 2.93),
    }
    assert checks["screened"]["separation_us"] > 250
    assert checks["screened"]["main_at_threshold_V"] > 1.223
    assert checks["wide"]["separation_us"] == checks["original"]["separation_us"] == 0
    file = HERE / "switch.json"
    if spice:
        data = []
        for width in (20, 30, 36, 45):
            coarse = simulate(width, 5)
            fine = simulate(width, 2)
            for lo, hi in zip(coarse, fine, strict=True):
                assert lo["retained"] == hi["retained"]
                assert abs(lo["deadline_after_return_ms"] - hi["deadline_after_return_ms"]) < 0.025
                assert all(abs(lo[k] - hi[k]) < 0.0005 for k in ("main_V", "filter_V"))
            data.extend(fine)
        if save:
            file.write_text(json.dumps(data, indent=2) + "\n")
        assert data == json.loads(file.read_text())
    checks["cases"] = len(json.loads(file.read_text()))
    assert checks["cases"] == 8
    return checks


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    if not __debug__:
        p.error("Enable assertions")
    print(verify(True, p.parse_args().save))
