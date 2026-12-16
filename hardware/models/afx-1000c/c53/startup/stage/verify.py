"""Compare the present J4.1 feed with three cold-start handoffs. No board changes."""

import argparse
import csv
import io
import json
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from c52.startup.verify import board, dump
from c53.startup.network import load, matrix

from .gate import HERE, gate
from .plot import chart
from .residual import decay

MODES = ("direct", "STAR5", "REG5", "REG_EN")


def design():
    assert 42.01 < board() < 42.02
    parts = json.loads((HERE.parents[1] / "power/components.json").read_text())
    pins = {p["ref"] + "." + i["number"]: i["net"] for p in parts for i in p["pins"]}
    for net, refs in {
        "PROTECTED": "U1.5 U18.5",
        "STAR5": "U1.6 J4.1 J4.3 U4.5",
        "REG_EN": "U18.1 U4.6 U11.4 R30.2 R45.1 R46.1",
        "REG5": "U4.1 U15.1",
    }.items():
        assert all(pins[p] == net for p in refs.split())
    base = HERE.parents[1] / "precision"
    assert json.loads((base / "kit.json").read_text())["R43"] == "RN73H2ATTD1293B25"
    data = load()
    r = [matrix(data, g, c)[0, 0] for g in (0, 1) for c in (0, 10, 20)]
    assert 60 < min(r) <= max(r) < 100
    # The 33k / 10k divider options use installed ±1.5% and ±100 nA input current.
    edges = []
    for sign in (-1, 1):
        high = 33000 * (1 + sign * 0.015)
        low = 10000 * (1 - sign * 0.015)
        edges.append(
            [
                round(v * (1 + high / low) + sign * high * 1e-7, 6)
                for v in ((0.65, 0.56) if sign < 0 else (0.75, 0.64))
            ]
        )
    assert 2.72 < edges[0][0] < edges[1][0] < 3.32 and edges[1][1] < 2.84
    return dict(
        residual=decay(parts, edges),
        existing_path_mOhm=[round(float(f(r)), 3) for f in (min, max)],
        divider_rise_V=[x[0] for x in edges],
        divider_fall_V=[x[1] for x in edges],
    )


def rows(exe, step, *args):
    run = subprocess.run([str(exe), str(step), *args], capture_output=True, text=True)
    if run.returncode:
        raise RuntimeError(run.stderr)
    return list(csv.DictReader(io.StringIO(run.stdout)))


def compare(fine, coarse):
    assert len(fine) == len(coarse) == 19968
    changes = []
    for a, b in zip(fine, coarse, strict=True):
        assert list(a.values())[:12] == list(b.values())[:12]
        if a["status"] != b["status"]:
            assert {a["status"], b["status"]} == {"clear", "dip"}
            changes.append(dict(id=a["id"], mode=MODES[int(a["mode"])], fine=a["status"], coarse=b["status"]))
        for r in (a, b):
            assert r["status"] in ("timeout", "dip", "clear")
            if r["status"] == "timeout":
                assert r["mode"] == "0" and float(r["exit"]) < 0
            elif r["status"] == "dip":
                assert 0 < float(r["at4"]) < float(r["dip"]) and float(r["minAfter4"]) < 4
            if r["mode"] in ("2", "3"):
                assert r["status"] == "clear"
                assert float(r["exit"]) < float(r["connect"]) < float(r["at4"])
                assert float(r["peakFold"]) < 400 and float(r["minVana"]) > 3.400
                assert float(r["minAfter4"]) >= 4 and float(r["peakFeed"]) < 920
                assert float(r["reg"]) + 42.02 < 110 and float(r["insert"]) + 42.02 < 116
    result = []
    for mode, name in enumerate(MODES):
        for step, records in [(1, fine), (2, coarse)]:
            group = [r for r in records if int(r["mode"]) == mode]
            complete = [r for r in group if r["status"] != "timeout"]
            assert len(group) == (1536 if not mode else 6144)

            def extreme(key, op=max):
                return op(float(r[key]) for r in complete)

            result.append(
                dict(
                    mode=name,
                    step_us=step,
                    cases=len(group),
                    stalls=len(group) - len(complete),
                    dips=sum(r["status"] == "dip" for r in complete),
                    lowest_after_4V=extreme("minAfter4", min),
                    minimum_vana_after_enable_V=extreme("minVana", min),
                    max_early_request_mA=max(float(r["peakFold"]) for r in group),
                    max_seed_feed_mA=extreme("peakFeed"),
                    max_settled_request_mA=extreme("peakSettled"),
                    latest_seed_4V_from_RUN_ms=round(42.02 + extreme("at4"), 4),
                    latest_reg_from_RUN_ms=round(42.02 + extreme("reg"), 4),
                    latest_insert_from_RUN_ms=round(42.02 + extreme("insert"), 4),
                    max_completed_main_mJ=extreme("loss_mJ"),
                    max_added_path_mJ=extreme("path_mJ"),
                )
            )
    assert result[0]["stalls"] == 384 and result[0]["dips"] > 0 and result[2]["dips"] > 0
    return result, changes


def main(save, spice):
    if not __debug__ or (save and not spice):
        raise ValueError("Enable assertions and use --spice when saving")
    details = design()
    details["enable"] = gate(spice, save)
    with tempfile.TemporaryDirectory() as temporary:
        exe = Path(temporary) / "sequence"
        subprocess.run(
            [
                "g++",
                "-O3",
                "-std=c++17",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE.parent / "sequence.cpp",
                "-o",
                exe,
            ],
            check=True,
        )
        with ThreadPoolExecutor(2) as pool:
            fine, coarse = pool.map(lambda step: rows(exe, step), [1, 2])
        result, changes = compare(fine, coarse)
        details["changed_classifications"] = len(changes)
        outputs = {
            "handoff.svg": chart(fine, lambda n: rows(exe, 1, n)),
            "results.json": json.dumps(details, indent=2) + "\n",
            "summary.csv": dump(result),
            "sensitivity.csv": dump(changes),
        }
        for name, content in outputs.items():
            if save:
                (HERE / name).write_text(content)
            assert (HERE / name).read_text() == content, name
        print(outputs["summary.csv"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    parser.add_argument("--spice", action="store_true")
    main(**vars(parser.parse_args()))
