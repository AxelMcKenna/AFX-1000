"""Exercise simulated C48B paired records, including threshold choice, errors and late bounce."""

import csv
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from c48 import loss  # noqa: E402


def contract():
    parts = {r["ref"]: r for r in json.loads((ROOT / "c47/audio/components.json").read_text())}
    for ref, part, nets in [
        ("K1", "G5V-2-H1 DC5", {4: "OUT_L", 6: "IN_L", 8: "WET_L", 13: "OUT_R", 11: "IN_R", 9: "WET_R"}),
        ("Q1", "AO3400A", {1: "RELAY_GATE", 2: "GND"}),
        ("U26", "TPS3808G18DBVR", {1: "PG_OK", 2: "GND", 5: "SENSE5", 6: "+3V3"}),
        ("U32", "TPS3808G18DBVR", {1: "EXT_RAILS_OK", 2: "GND", 5: "ENTRY_SENSE", 6: "+3V3"}),
        ("U22", "74LVC2G08DP", {5: "PG_OK"}),
    ]:
        assert parts[ref]["part"] == part
        pins = {int(p["number"]): p["net"] for p in parts[ref]["pins"]}
        assert all(pins[k] == net for k, net in nets.items())


def trace(poles, *, edits=None, first=1200, second=1450, stop=16600, right=5400, gate=1310, trial="a"):
    keys = loss.CONTACTS if poles else loss.AUDIO
    changes = {t: (keys.index(name), value) for t, (name, value) in (edits or {}).items()}

    def sense(t, delay):
        return 1870 if t < delay else 1699 if t < delay + 8 else 1639

    for t in range(-1010, stop + 1):
        row = [t, "synthetic", trial, sense(t, first), sense(t, second), 3300]
        if poles:
            row.extend(
                [
                    3300 if t < 1500 else 60,
                    2950 if t < gate else 200,
                    "wet" if t < 4100 else "open" if t < 4200 else "dry",
                    "wet" if t < 4300 else "open" if t < right else "dry",
                ]
            )
        else:
            row.extend([0, -4.5 if t == 5400 else -0.2])
        if t in changes:
            index, value = changes[t]
            row[index] = value
        yield row


def run(p=None, a=None):
    return loss.screen(trace(True, **(p or {})), trace(False, **(a or {})), 10, 5, 0.5)


def export(folder):
    for name, keys, poles in [("contacts", loss.CONTACTS, True), ("audio", loss.AUDIO, False)]:
        with (folder / (name + ".csv")).open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(keys)
            writer.writerows(trace(poles))


def cli():
    with tempfile.TemporaryDirectory() as d:
        work = Path(d)
        export(work)

        def check(status):
            r = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    ROOT / "c48/loss.py",
                    "--contacts",
                    "contacts.csv",
                    "--audio",
                    "audio.csv",
                    "--control-error-mv",
                    "5",
                    "--audio-error-mv",
                    "0.5",
                    "--skew-us",
                    "10",
                ],
                cwd=work,
                capture_output=True,
                text=True,
            )
            assert r.returncode == status, (r.stderr, r.stdout)
            return r

        assert json.loads(check(0).stdout) == run()
        audio = work / "audio.csv"
        audio.write_text(audio.read_text().replace(",-4.5\n", ",-4.51\n"))
        assert "silent transient" in check(1).stdout
        audio.write_text(audio.read_text().replace("entry_mV", "entry_V"))
        assert "Expected" in check(2).stderr


def tests():
    contract()
    good = run()
    assert not good["flags"]
    c = good["contacts"]
    assert c["first_trip_us"] == [1189, 1218] and c["U26_us"] == [1439, 1468]
    assert c["settled_from_fault_max_us"] == dict(left=3011, right=4211, gate=121)
    assert c["both_dry_from_disconnect_max_us"] == 5410
    assert good["audio"]["peak_including_error_mV"]["right"] == 5
    assert not run(dict(right=6189, gate=1739))["flags"]  # both inclusive boundaries
    other = dict(first=1450, second=1200)
    switched = run(other, other)
    assert switched["contacts"]["first_trip_us"] == c["first_trip_us"] and not switched["flags"]
    bounce = run(dict(edits={5600: ("left", "open")}))
    assert bounce["contacts"]["settled_from_fault_max_us"]["left"] == 4412
    assert bounce["contacts"]["departures_after_first_settle"]["left"] == 1
    failures = [
        (dict(right=6190), {}, "right"),
        (dict(second=1550), dict(second=1550), "PG_OK"),
        (dict(gate=1740), {}, "250 us"),
        (dict(edits={8000: ("left", "wet")}), {}, "left"),
        (dict(edits={9000: ("gate_mV", 396)}), {}, "gate"),
        (dict(edits={16600: ("left", "open")}), {}, "left"),
        ({}, dict(edits={16000: ("left_mV", 4.51)}), "left"),
        ({}, dict(edits={-1000: ("right_mV", -4.51)}), "right"),
        ({}, dict(first=1260), "U32_us"),
    ]
    for p, a, match in failures:
        assert any(match in flag for flag in run(p, a)["flags"]), match
    malformed = [
        (dict(stop=16217), {}),
        ({}, dict(stop=16217)),
        ({}, dict(trial="other")),
        (dict(edits={600: ("serial", "other")}), {}),
        (dict(edits={0: ("time_us", 1)}), {}),
        (dict(edits={-50: ("left", "dry")}), {}),
        (dict(edits={2000: ("right", "?")}), {}),
        (dict(edits={0: ("entry_mV", "NaN")}), {}),
        ({}, dict(edits={2: ("right_mV", "inf")})),
        (dict(edits={420: ("logic_mV", 3204)}), {}),
        (dict(edits={9800: ("pg_mV", 3300)}), {}),
        (dict(edits={1300: ("entry_mV", 1870)}), {}),
        ({}, dict(first=-20)),
        (dict(second=20000), {}),
        (dict(edits={-100: ("gate_mV", 2504)}), {}),
    ]
    for p, a in malformed:
        try:
            run(p, a)
        except ValueError:
            continue
        raise AssertionError((p, a))
    cli()
    print(
        f"Synthetic loss captures checked. {len(failures)} limit or pairing flags, {len(malformed)} invalid pairs rejected."
    )


if __name__ == "__main__":
    if not __debug__ or sys.argv[1:] != ["--test"]:
        raise SystemExit("Run with assertions enabled and --test")
    tests()
