"""Evaluate two U14 options against the original C49 shutdown criteria."""

import csv
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import c28_timing
import c40_fault
import c46_fault
import c49_fault

ROOT = c49_fault.ROOT / "sourcing"


def deck(*case, threshold):
    text = c49_fault.deck(*case)
    spread, hys = (0.98, 0.009) if case[-1].startswith("early") else (1.02, 0.015)

    def model(v):
        vt = v * spread
        return f".model sense sw(ron=1 roff=1e12 vt={vt * (1 + hys / 2)} vh={vt * hys / 2})"

    assert text.count(model(2.93)) == 1
    return text.replace(model(2.93), model(threshold))


def cases():
    yield from c49_fault.sweep(("cold_15", "inrush", "full"))


def fine():
    for case in c49_fault.fine():
        if case[1] in ("cold_15", "inrush", "full"):
            yield case


def candidate(threshold, spice=False, save=False):
    folder = ROOT / ("a26" if threshold == 2.64 else "a30")

    def repeat(factory, step):
        with ThreadPoolExecutor(4) as pool:
            return list(
                pool.map(
                    lambda c: c40_fault.run(c, step, generate=lambda *args: deck(*args, threshold=threshold)),
                    factory(),
                )
            )

    sweeps = (("trip.csv", cases, 20), ("fine.csv", fine, 5))
    report = c46_fault.validate(folder, sweeps, repeat, spice, save, 192, 24)
    for name, _, _ in sweeps:

        def rows(folder):
            with (folder / name).open() as f:
                return {tuple(r[k] for k in c40_fault.KEYS): float(r["kill_at"]) for r in csv.DictReader(f)}

        ref = rows(c49_fault.ROOT)
        other = rows(folder)
        assert Counter(k[1] for k in other) == dict.fromkeys(("cold_15", "inrush", "full"), len(other) // 3)
        assert all((ref[k] > 0) == (value > 0) for k, value in other.items())
        report[name + "_shift_ms"] = round(max(abs(ref[k] - value) * 1000 for k, value in other.items()), 4)
    report["timing"] = c28_timing.supervisor_budget(threshold)
    return report


def verify(spice=False, save=False):
    report = {}
    parts = {r["ref"]: r for r in json.loads((ROOT.parents[1] / "c46/power/components.json").read_text())}
    for ref, part, nets in (
        ("U14", "TLV803EA29DCKR", "GND DEADLINE FILTERED_RUN"),
        ("U13", "SN74LVC2G14DCKR", "READY GND DEADLINE ARM_N PROTECTED READY_N"),
        ("R34", "6.81k 1%", "RUN FILTERED_RUN"),
        ("R35", "68.1k 1%", "FILTERED_RUN DEADLINE"),
        ("C34", "10u 25V X5R", "FILTERED_RUN GND"),
        ("R37", "33k 1%", "STAR5 ARM_KEEP"),
    ):
        assert parts[ref]["part"] == part
        assert {int(p["number"]): p["net"] for p in parts[ref]["pins"]} == dict(enumerate(nets.split(), 1))
    report["original"] = c28_timing.check()
    for name, threshold in (("a26", 2.64), ("a30", 3.08)):
        report[name] = candidate(threshold, spice, save)
    return report


if __name__ == "__main__":
    print(verify(True))
