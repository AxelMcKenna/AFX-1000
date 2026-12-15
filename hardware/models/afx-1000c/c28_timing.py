"""C28 timer, enable and startup budgets. Boundaries are qualification targets."""

import hashlib
import itertools
import math
from pathlib import Path

import c26_window
from c28_design import contract

IBIS_SHA256 = "88a7ceb05329fcd5d5621be89caf273bddde8fd73c063710c0a63186c239917d"


def pinout(source=None):
    part = next(p for p in contract() if p["ref"] == "U13")
    assert part["part"] == "SN74LVC2G14DCKR"
    labels = {p["number"]: p["name"] for p in part["pins"]}
    assert list(labels.values()) == "1A GND 2A 2Y VCC 1Y".split()
    if source:
        data = Path(source).read_bytes()
        assert hashlib.sha256(data).hexdigest() == IBIS_SHA256
        lines = (
            data.decode("latin1")
            .split("[Component]            LVC2G14_DCK", 1)[1]
            .split("[Component]", 1)[0]
            .split("[Pin]", 1)[1]
            .splitlines()
        )
        pins = {a[0]: a[1] for line in lines if (a := line.split()) and a[0].isdigit()}
        assert pins == labels
    return dict(source="TI SCEM252 LVC2G14_DCK", ibs_sha256=IBIS_SHA256, pins=labels)


def pair(x):
    return x * 0.985, x * 1.015


def window(divider=None):
    # Comparator, discharge through R31, C1 and reset network retained.
    result = c26_window.check(divider)
    parts = {p["ref"]: p["part"] for p in contract()}
    assert parts["R3"] == "60.4k 1%" and parts["R4"] == "150k 1%" and parts["R36"] == "365k 1%"
    high, off, enable = [], [], []
    # Total ON leakage includes 0.2 uA at MAIN_EN. The powered U12 release
    # needs characterisation. Its powered-down Ioff is not an IOZ rating.
    for r, g, iso, c, v, i, t in itertools.product(
        pair(60400), pair(150000), pair(365000), (0.8, 1.2), (4.5, 5.5), (-1, 1), (1.183, 1.223)
    ):
        z = r * g / (r + g)
        rest = i * (z * 4.5e-6 + iso * 0.2e-6)
        end = rest + v * z / r
        high.append(end)
        off.append(rest)
        # Start from settled OFF, worst signed leakage on each end.
        for start in (-0.28, 0.28):
            enable.append(z * c / 1000 * math.log((end - start) / (end - t)))
    assert -0.3 < min(off) and max(off) < 0.45 and min(high) > 1.223 and max(high) < 5
    assert min(pair(365000)) > 350000
    # Allow 20 pF at the isolated pin and seven time constants for it to settle.
    buffer = 7 * max(pair(365000)) * 20e-12 * 1000
    assert min(enable) > result["reset_release_ms"][1]
    result.update(
        main_enable_ms=[round(min(enable), 4), round(max(enable) + buffer, 4)],
        on_high_V=[round(min(high), 5), round(max(high), 5)],
        off_max_V=round(max(off), 5),
        main_pin_settle_us=round(buffer * 1000, 3),
        enable_cases=len(enable),
        min_series_kohm=min(pair(365000)) / 1000,
    )
    return result


def check():
    p = {a["ref"]: a["part"] for a in contract()}
    assert p["R34"] == "6.81k 1%" and p["R35"] == "68.1k 1%" and p["C34"] == "10u 25V X5R"
    assert p["U14"] == "TLV803EA29DCKR"
    assert p["R37"] == "33k 1%"
    return supervisor_budget(2.93)


def supervisor_budget(threshold, *, series=None, capacitance=(5e-6, 12e-6)):
    """Evaluate the same RUN filter with a specified U14 falling threshold in volts."""
    # Rising Schmitt threshold 0.70 VCC, 2 uA total pin and board leakage.
    keep_margin = 4.5 - 2e-6 * max(pair(33000)) - 0.70 * 5.5
    assert keep_margin > 0.5
    times = []
    holds = []
    discharged = []
    logic = []
    for v, r, g, c, ith, hys in itertools.product(
        (4.5, 5.5), series or pair(6810), pair(68100), capacitance, (0.98, 1.02), (0.009, 0.015)
    ):
        vt = threshold * ith
        # Fastest possible release budget takes no credit for the input RC.
        # For late release include 10% overdrive and 2 uA supply current.
        z = r * g / (r + g)
        target = vt * (1 + hys) * 1.10
        end = z * (v / r - 2e-6)
        late = -z * c * math.log((end - target) / (end + 0.1))
        # Once released, include the output leakage, both board leakages and U13.
        top = v - r * 8.5e-6
        settled = top - 6.5e-6 * g
        logic.append(settled - 0.69 * v)
        # Additional time to traverse the Schmitt threshold even if the
        # monitor releases with its supply exactly at the static threshold.
        extra = max(0, r * c * math.log((top - vt * (1 + hys)) / (settled - 0.69 * v)))
        times.append(270 + 1000 * (late + extra) + 0.1)
        # 10 ms tap after settling to within 50 mV. Include the pull-up
        # drop and test Schmitt hysteresis as well as the U14 supply.
        dip = (top - 0.05 + r * 8.5e-6) * math.exp(-0.010 / (r * c)) - r * 8.5e-6
        holds.append(min(dip - vt, dip - g * 6.5e-6 - 0.46 * v))
        discharged.append(5.5 * math.exp(-0.5 / (r * c)) + r * 8.5e-6)
    assert min(holds) > 0 and min(logic) > 0 and max(discharged) < 0.1
    assert max(times) < 480
    # U1 data-sheet equation 4 is nominal. Reduced charge current is a
    # stress screen, not a guaranteed mapping from IDVDT to output slew.
    rise = 5.5 * 8.61 / 0.81
    start = window()["main_enable_ms"][1] + rise + 8 + 10
    assert start < 110
    return dict(
        corners=len(times),
        arm_keep_margin_V=round(keep_margin, 4),
        arm_ms=[130, round(max(times), 3)],
        deadline_high_margin_V=round(min(logic), 4),
        tap_margin_V=round(min(holds), 4),
        max_residual_500ms_V=round(max(discharged), 4),
        slow_ramp_ms=round(rise, 4),
        stress_start_ms=round(start, 4),
        reserve_ms=round(130 - start, 4),
    )


if __name__ == "__main__":
    import sys

    print(pinout(*sys.argv[1:]), window(), check())
