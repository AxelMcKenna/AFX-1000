"""Offline C38 gain relay test. Uses corresponding steady 1 kHz RMS amplitudes."""

import argparse
import csv
import io
import itertools
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = (
    "serial condition channel state input_mVrms adc_mVrms dac_mVrms output_mVrms error_pct evidence".split()
)
PAIRS = tuple(itertools.product(("room", "hot"), ("L", "R")))
STATES = ("main", "send", "return")
KEYS = [(*pair, state) for pair in PAIRS for state in STATES]
TOL = 0.25  # dB, provisional diagnostic band including measurement uncertainty


def expected(root=ROOT):
    parts = {p["ref"]: p for p in json.loads((root / "audio/components.json").read_text())}

    def check(ref, value, nets):
        part = parts[ref]
        assert [p["net"] for p in part["pins"]] == nets, ref
        if value:
            assert part["part"].split()[0] == value, ref

    check("J_AUD1", None, ["ADC_L", "ADC_R", "DAC_L", "DAC_R", "GND"])
    fixed = root.name in ("c44", "c46", "c47")
    passive = fixed or root.name == "c43"
    te = passive or root.name in {"c39", "c41", "c42"}
    value = "IM21GR" if te else "G6K-2F-Y"
    if fixed:
        assert "K2" not in parts
    else:
        check(
            "K2",
            value,
            "+5V NC_L ADC_L HI_L HI_R ADC_R NC_R K2_RETURN".split()
            if passive
            else ["+5V", "IP_L", "PAD_L", None, None, "PAD_R", "IP_R", "K2_RETURN" if te else "GAIN_LOW"],
        )
    check("K3", value, ["+5V", None, "FB_L", "OP_L", "OP_R", "FB_R", None, "K3_RETURN" if te else "GAIN_LOW"])
    for channel, offset, n in (("L", 0, 1), ("R", 20, 2)):
        check(f"J_IN{n}", None, ["IN_" + channel, "GND"])
        check(f"J_OUT{n}", None, ["OUT_" + channel, "GND"])
        if fixed:
            nodes = [f"{name}_{channel}" for name in ("IN", "ATT1", "ATT2", "ATT3", "ATT4", "ADC")]
            for i in range(10):
                check(
                    f"R{600 + 10 * (n - 1) + i}",
                    "2.67k" if i < 5 else "11.3k",
                    nodes[i : i + 2] if i < 5 else [nodes[-1], "GND"],
                )
        elif passive:
            for i, value, pins in [
                (0, "11.3k", "IN HI"),
                (1, "3.01k", "HI LO"),
                (2, "3.01k", "LO GND"),
                (9, "1.5k", "LO NC"),
                (3, "100k", "ADC GND"),
            ]:
                check(
                    f"R{410 + offset + i}",
                    value,
                    [k if k == "GND" else k + "_" + channel for k in pins.split()],
                )
        for ref, value, pins in (
            ("R411", "6.19k", "BUF PAD"),
            ("R419", "6.19k", "BUF IP"),
            ("C411", "100pF", "BUF PAD"),
            ("R416", "36.5k", "LINE FB"),
            ("R414", "36.5k", "LINE OP"),
            ("C415", "15pF", "LINE FB"),
        ):
            if passive and ref in ("R411", "R419", "C411"):
                continue
            name = ref[0] + str(int(ref[1:]) + offset)
            check(name, value, [p + "_" + channel for p in pins.split()])

    def step(r, c):
        # One resistor vs two equal parallel resistors with the feedback cap present.
        wrc = math.tau * 1000 * r * c
        return 10 * math.log10((4 + wrc**2) / (1 + wrc**2))

    if fixed:
        return 0.0, -step(36500, 15e-12)
    # The passive target is the ideal 2:1 tap ratio. Include load error in the tolerance.
    return (20 * math.log10(2) if passive else step(6190, 100e-12)), -step(36500, 15e-12)


def template():
    f = io.StringIO()
    w = csv.writer(f, lineterminator="\n")
    w.writerow(FIELDS)
    for k in KEYS:
        w.writerow(["", *k] + [""] * 6)
    return f.getvalue()


def review(stream, *, root=ROOT):
    rows = csv.DictReader(stream, strict=True)
    if rows.fieldnames != FIELDS:
        raise ValueError("Use ranges.csv columns in order")
    points = {}
    serials = set()
    for n, r in enumerate(rows, 2):
        if None in r or any(v is None or not v.strip() for v in r.values()):
            raise ValueError(f"Incomplete row {n}")
        key = tuple(r[k] for k in FIELDS[1:4])
        if key not in KEYS or key in points:
            raise ValueError(f"Unexpected or duplicate point on row {n}")
        serials.add(r["serial"].strip())
        vin, adc, dac, out, error = map(float, (r[k] for k in FIELDS[4:9]))
        if not all(0.001 <= v <= 10000 for v in (vin, adc, dac, out)) or not 0 < error < 100:
            raise ValueError(f"Check mV RMS and positive percentage uncertainty on row {n}")
        e = error / 100
        points[key] = (
            20 * math.log10(adc / vin),
            20 * math.log10(out / dac),
            20 * math.log10((1 + e) / (1 - e)),
            20 * math.log10(dac / adc),
        )
    if len(serials) != 1 or set(points) != set(KEYS):
        raise ValueError("Require all 12 states for one serial")
    targets = expected(root)
    flags = []
    comparisons = {}
    for pair in PAIRS:
        main, send, back = (points[(*pair, s)] for s in STATES)
        for label, point, wanted in (("send", send, targets), ("return", back, (0, 0))):
            tag = " ".join((*pair, label))
            delta = [point[i] - main[i] for i in (0, 1)]
            err = point[2] + main[2]
            comparisons[tag] = dict(
                input_dB=round(delta[0], 4), output_dB=round(delta[1], 4), error_dB=round(err, 4)
            )
            if targets[0] == 0:
                # C44 at unity trim with effects off. Neither analogue test
                # alone catches loading firmware without SEND compensation.
                dsp = point[3] - main[3]
                comparisons[tag]["dac_over_adc_dB"] = round(dsp, 4)
                if abs(dsp - (20 * math.log10(2) if label == "send" else 0)) + err > TOL:
                    flags.append(f"{tag} C44 digital gain outside diagnostic band or uncertainty too large")
            for i, relay in enumerate(("fixed input" if targets[0] == 0 else "K2", "K3")):
                if abs(delta[i] - wanted[i]) + err > TOL:
                    flags.append(f"{tag} {relay} stage outside diagnostic band or uncertainty too large")
    return dict(
        serial=next(iter(serials)),
        send_targets_dB=targets,
        changes_vs_main=comparisons,
        flags=flags,
        status="Investigate before use"
        if flags
        else "Within supplied records only. Engineering hold remains.",
    )


def tests(root=ROOT):
    assert template() == (ROOT / "ranges.csv").read_text()
    k2, k3 = expected(root)
    assert 6.02 < k2 < 6.021 and -6.021 < k3 < -6.02 and abs(k2 + k3) < 0.001

    def batch(states):
        rows = []
        for cond, ch, state in KEYS:
            a, b = states[STATES.index(state)] if (cond, ch) == ("hot", "R") else (state == "send",) * 2
            adc = 14 * 10 ** (k2 * a / 20)
            out = adc * 7 * 10 ** (k3 * b / 20)
            rows.append(["test", cond, ch, state, 100, adc, adc, out, 0.25, "synthetic"])
        return rows

    def run(rows):
        f = io.StringIO()
        writer = csv.writer(f)
        writer.writerow(FIELDS)
        writer.writerows(rows)
        f.seek(0)
        return review(f, root=root)

    good = ((0, 0), (1, 1), (0, 0))
    for states in itertools.product(tuple(itertools.product((0, 1), repeat=2)), repeat=3):
        result = run(batch(states))
        assert bool(result["flags"]) == (states != good)
    stuck = run(batch(((0, 0),) * 3))
    assert len(stuck["flags"]) == 2
    rows = batch(good)
    rows[-1][8] = 2
    assert len(run(rows)["flags"]) == 2
    for col, value in ((0, "another"), (3, "send"), (5, "nan"), (6, "0"), (7, "inf"), (8, "0"), (9, "")):
        rows = batch(good)
        rows[-1][col] = value
        try:
            run(rows)
        except ValueError:
            continue
        raise AssertionError(col)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    args = p.add_mutually_exclusive_group(required=True)
    args.add_argument("--test", action="store_true")
    args.add_argument("--record", type=Path)
    a = p.parse_args()
    if not __debug__:
        p.error("Enable assertions")
    if a.test:
        tests()
        print("Checked all 64 synthetic gain sequences")
    else:
        try:
            with a.record.open(encoding="utf-8-sig", newline="") as f:
                report = review(f)
        except (OSError, ValueError, csv.Error) as exc:
            p.error(str(exc))
        print(json.dumps(report, indent=2))
        sys.exit(int(bool(report["flags"])))
