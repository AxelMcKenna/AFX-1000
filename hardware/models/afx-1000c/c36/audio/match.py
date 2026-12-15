"""Offline C36 gain comparison. Reads C12 captures and never touches shared firmware."""

import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import tones  # noqa: E402
from tones import bench  # noqa: E402

MODES = ("master", "send")
VIEWS = ("dry", "quiet", "lit")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def evaluate(captures, uncertainty, final):
    if not math.isfinite(uncertainty) or not 0 < uncertainty < 0.25:
        raise ValueError("Supply positive combined gain uncertainty below 0.25 dB")
    issues = []
    report = {}
    for mode in MODES:
        dry, quiet, lit = (captures[mode, k] for k in VIEWS)
        rows = bench.compare(dry, quiet, lit)
        lines = tones.compare(quiet, lit)
        gains = []
        for channel in ("L", "R"):
            ref, q, l = (rows[v][channel] for v in VIEWS)

            def flag(test, reason):
                if test:
                    issues.append(f"{mode} {channel} {reason}")

            # A gain correction must not hide an illumination-dependent change.
            delta = q["gain_vs_dry_db"]
            gains.append(10 ** (-delta / 20))
            flag(abs(delta) + uncertainty > 3, "correction outside ±3 dB")
            flag(abs(l["gain_vs_dry_db"] - delta) + uncertainty > 0.25, "lighting changes gain")
            flag(lines[channel]["candidate_count"], "new narrow tone with lights")
            for test in ("noise_dbr", "thdn_db", "crosstalk_noise_db"):
                flag(l[test] - q[test] > 3, f"{test} rose by more than 3 dB with lights")
            for view, r in zip(VIEWS, (ref, q, l), strict=True):
                flag(
                    r["thdn_db"] > -50 or r["crosstalk_noise_db"] > -40,
                    f"{view} excessive residual or channel leakage for calibration",
                )
                for key in ("bass_db", "treble_db"):
                    flag(abs(r[key]) + uncertainty > 0.5, f"{view} {key} outside ±0.5 dB")
                if view == "dry":
                    continue
                flag(r["extra_latency_ms"] <= 0, f"{view} lacks processing delay, check K1 and timing")
                flag(
                    abs(
                        r["offset_frames"]
                        - rows[view]["L"]["offset_frames"]
                        - ref["offset_frames"]
                        + rows["dry"]["L"]["offset_frames"]
                    )
                    > 1,
                    f"{view} differential delay exceeds one sample",
                )
                if final:
                    flag(abs(r["gain_vs_dry_db"]) + uncertainty > 0.25, f"{view} gain outside ±0.25 dB")
        report[mode] = dict(measurements=rows, lit_tones=lines)
        if not final:
            report[mode]["proposed_multiplier_LR"] = gains
    return dict(
        stage="retest" if final else "baseline",
        uncertainty_dB=uncertainty,
        modes=report,
        hold_reasons=issues,
        hardware_release=False,
    )


def render(result):
    if result["stage"] != "baseline" or result["hold_reasons"]:
        raise ValueError("Do not trim a failed or already calibrated capture")
    values = [x for mode in MODES for x in result["modes"][mode]["proposed_multiplier_LR"]]
    return "#pragma once\ninline constexpr float c07Trim[2][2] = {{%s, %s}, {%s, %s}};\n" % tuple(
        f"{x:.8f}f" for x in values
    )


def analyze(folder, serial, uncertainty, image, audit=None):
    final = audit is not None
    reference = json.loads((HERE.parents[1] / "c33/firmware/build-check.json").read_text())["afx_1000c_c33"][
        "sha256"
    ]
    image_hash = digest(image.read_bytes())
    if not final and image_hash != reference:
        raise ValueError("Baseline requires the untrimmed reference C33 image")
    if final:
        if audit["candidate"]["sha256"] != image_hash or audit["baseline"]["serial"] != serial:
            raise ValueError("Retest serial or candidate image does not match the audit")
        if audit["baseline"]["application_sha256"] != reference:
            raise ValueError("Incorrect reference in audit")
    if not serial.strip():
        raise ValueError("Record the unit serial")
    voltages = {}
    with (folder / "levels.csv").open() as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["serial", "mode", "channel", "dry_v_rms", "error_v", "evidence"]:
            raise ValueError("Keep the levels.csv header")
        for row in reader:
            key = row["mode"], row["channel"]
            if (
                None in row
                or not all(x and x.strip() for x in row.values())
                or row["serial"] != serial
                or key in voltages
            ):
                raise ValueError("Require complete, unique meter readings for one serial")
            volts, err = float(row["dry_v_rms"]), float(row["error_v"])
            nominal = {"master": 1.2283, "send": 0.316228}.get(key[0], 0)
            if not (err > 0 and 0.8 * nominal < volts - err < volts + err < 1.2 * nominal):
                raise ValueError("Measure a nominal 1 kHz dry level in each range")
            voltages[key] = row
    if set(voltages) != {(m, c) for m in MODES for c in ("L", "R")}:
        raise ValueError("Require master and send, L and R")
    data = {}
    recordings = {}
    for mode in MODES:
        for view in VIEWS:
            path = folder / f"{mode}-{view}.wav"
            data[mode, view] = bench.load(path)
            recordings[path.name] = digest(path.read_bytes())
    if len(set(recordings.values())) != 6:
        raise ValueError("Use six independent recordings")
    if final and set(recordings.values()).intersection(audit["baseline"]["recordings_sha256"].values()):
        raise ValueError("Retest requires fresh recordings")
    report = evaluate(data, uncertainty, final)
    if final:
        for mode in MODES:
            measurements = report["modes"][mode]["measurements"]
            for view in ("quiet", "lit"):
                for ch, row in measurements[view].items():
                    old = audit["baseline"]["modes"][mode]["measurements"][view][ch]
                    for metric in ("thdn_db", "noise_dbr", "crosstalk_noise_db"):
                        if row[metric] - old[metric] > 3:
                            report["hold_reasons"].append(
                                f"{mode} {ch} {view} {metric} rose over 3 dB after calibration"
                            )
                    if abs(row["extra_latency_ms"] - old["extra_latency_ms"]) > 0.021:
                        report["hold_reasons"].append(
                            f"{mode} {ch} {view} latency changed by more than one sample"
                        )
    if not final:
        report["stock_gain_within_target"] = all(
            abs(row["gain_vs_dry_db"]) + uncertainty <= 0.25
            for mode in MODES
            for view in ("quiet", "lit")
            for row in report["modes"][mode]["measurements"][view].values()
        )
    for channel in ("L", "R"):
        dbfs = [report["modes"][m]["measurements"]["dry"][channel]["tone_dbfs"] for m in MODES]
        meter = [float(voltages[m, channel]["dry_v_rms"]) for m in MODES]
        bounds = [float(voltages[m, channel]["error_v"]) for m in MODES]
        # Record-side gain stays fixed across both ranges. Use the whole
        # worst-case meter interval to assess a possible range mix-up.
        for sign in (-1, 1):
            ratio = (meter[0] + sign * bounds[0]) / (meter[1] - sign * bounds[1])
            if abs(dbfs[0] - dbfs[1] - 20 * math.log10(ratio)) + uncertainty > 0.25:
                report["hold_reasons"].append(f"{channel} measured range ratio differs from recordings")
                break
    return dict(
        report,
        serial=serial,
        application_sha256=image_hash,
        recordings_sha256=recordings,
        meter=list(voltages.values()),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--serial", required=True)
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--uncertainty-db", type=float, required=True)
    p.add_argument("--retest", type=Path, metavar="CANDIDATE_AUDIT_JSON")
    a = p.parse_args()
    result = analyze(
        a.folder, a.serial, a.uncertainty_db, a.image, json.loads(a.retest.read_text()) if a.retest else None
    )
    print(json.dumps(result, indent=2, allow_nan=False))
    if result["hold_reasons"]:
        sys.exit(1)
