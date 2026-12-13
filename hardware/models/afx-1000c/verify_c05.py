"""C05 KiCad 10 equivalence, assembly and E12-R2 bias corner checks."""

import json
import os
import subprocess
import tempfile
from hashlib import sha256
from itertools import product
from pathlib import Path

from c05_panel import make_loom
from c05_signal import NEW, OLD, PCB, PROBES, RATIOS, ROOT, blocks, props
from model import PORTS, SIGNAL_SHA
from procurement import read, signal_parts, write

from hardware.electronics.common.netlists import netlist, number
from hardware.electronics.common.sexpr import first, read_sexpr


def interval(ra, rb, rc, rd, error):
    # E12-R2 TLV9024 input offset 2 mV, CMR/PSR/leakage allowance 0.6 mV.
    levels = []
    for supply in (4.975, 5.025):
        for a, b, c, d, o in product((-1, 1), repeat=5):
            x = rb * (1 + b * error) / (ra * (1 + a * error))
            y = rc * (1 + c * error) / (rd * (1 + d * error))
            levels.append((supply / (1 + y) + o * 0.0026) * (1 + x) - supply * x)
    return min(levels), max(levels)


def bias(parts, old):
    def r(table, i):
        return number(table["A_R" + str(i)].findtext("value"))

    rows = {}
    for k, side in [(134, "left"), (136, "right")]:
        for j, label in [(138, "upper"), (140, "lower")]:
            refs = [k, k + 1, j, j + 1]
            lo, hi = interval(*(r(parts, i) for i in refs), 0.0016)
            a, b = interval(*(r(old, i) for i in refs), 0.0012)
            assert a <= lo <= hi <= b, (side, label, lo, hi, a, b)
            if label == "upper":
                assert lo > -0.20198 and 0.144875 - hi > 0.300
            else:
                assert hi < -0.256 and 5.025 - lo < 5.5
            rows[side + "_" + label] = dict(old_v=[a, b], new_v=[lo, hi])
    return dict(
        corners=4 * 64,
        limits=rows,
        offset_and_leakage_v=0.0026,
        normal_pump_v=[-0.256, -0.20198],
        total_error_ppm=1600,
        minimum_headroom_screen_v=0.144875 - max(rows[k]["new_v"][1] for k in rows if k.endswith("upper")),
        measured=False,
    )


def artwork():
    before = (OLD / PCB).read_text()
    after = (NEW / PCB).read_text()
    assert sha256(before.encode()).hexdigest() == SIGNAL_SHA
    # Reverse just the permitted value, datasheet and stuffing changes.
    # This checks vias, zones, nets, drills, layers, graphics and all pad geometry.
    edits = []
    seen = set()
    for m, n in zip(blocks(before), blocks(after), strict=True):
        if m.group() == n.group():
            continue
        left, right = map(read_sexpr, (m.group(), n.group()))
        ref = props(left)["Reference"][2]
        if ref in PROBES:
            assert set(first(right, "attr")[1:]) == {
                "through_hole",
                "dnp",
                "exclude_from_pos_files",
                "exclude_from_bom",
            }
            first(right, "attr")[:] = first(left, "attr")
        else:
            assert props(right)["Value"][2] == RATIOS[ref]
            for label in ("Value", "Datasheet"):
                if label in props(right):
                    props(right)[label][2] = props(left)[label][2]
        assert left == right
        seen.add(ref)
        edits.append((n.start(), n.end(), m.group()))
    assert seen == PROBES | set(RATIOS)
    for start, end, text in reversed(edits):
        after = after[:start] + text + after[end:]
    assert before == after


def compare(original, version):
    old, orig = netlist(original)
    new, pins = netlist(version)
    assert new.keys() == old.keys() and orig == pins
    assert len(new) == 467 and sum(map(len, pins.values())) == 1680
    for ref, c in new.items():
        assert c.findtext("footprint") == old[ref].findtext("footprint")
        assert c.findtext("value") == RATIOS.get(ref, old[ref].findtext("value"))
        if ref in PROBES:
            assert {"dnp", "exclude_from_bom"} <= {x.get("name") for x in c.findall("property")}
        else:
            assert [x.attrib for x in c.findall("property")] == [
                x.attrib for x in old[ref].findall("property")
            ]
    for _, _, r, p, _, net, *_ in PORTS:
        assert pins[r][str(p)] == net.lstrip("/")
    # Verify the new schedule against actual native headers, including orientation.
    loom = make_loom()
    for c in read("c05/loom.csv"):
        assert pins[c["header"]][c["pin"]] == c["net"].lstrip("/")
    geometry = signal_parts()
    tests = []
    for ref in sorted(PROBES):
        for pin, net, x, y, *_ in geometry[ref]["pins"]:
            assert pins[ref][pin] == net
            assert any(net in pp.values() for r, pp in pins.items() if r not in PROBES)
            tests.append(dict(reference=ref, pin=pin, net=net, x_mm=x, y_mm=y))
    write("c05/probes.csv", tests)
    results = bias(new, old)
    f = new["A_R138"].find("value")
    previous = f.text
    f.text = "240k"
    try:
        bias(new, old)
    except AssertionError:
        pass
    else:
        raise AssertionError("swapped bias threshold accepted")
    f.text = previous
    return dict(
        bias=results,
        loom=loom,
        probe_headers=len(PROBES),
        bare_test_pads=len(tests),
        signal_pin_assignments=sum(map(len, pins.values())),
    )


def main():
    if not __debug__:
        raise RuntimeError("Use normal Python assertions")
    cli = os.environ.get("KICAD10_CLI", "kicad-cli")
    version = subprocess.check_output([cli, "version"], text=True).strip()
    assert version.startswith("10."), version
    artwork()
    with tempfile.TemporaryDirectory() as tmp:

        def run(*args):
            subprocess.run([cli, *args], check=True)

        temp = Path(tmp)
        for src, filename in [(OLD, "baseline"), (NEW, "candidate")]:
            run(
                "sch",
                "export",
                "netlist",
                "--format",
                "kicadxml",
                "-o",
                temp / filename,
                src / "signal_main.kicad_sch",
            )
        results = compare(temp / "baseline", temp / "candidate")
        run(
            "sch",
            "erc",
            "--severity-all",
            "--format",
            "json",
            "-o",
            temp / "erc",
            NEW / "signal_main.kicad_sch",
        )
        erc = json.loads((temp / "erc").read_text())
        assert not erc["ignored_checks"] and not any(r["violations"] for r in erc["sheets"])
        run(
            "pcb",
            "drc",
            "--severity-all",
            "--refill-zones",
            "--schematic-parity",
            "--format",
            "json",
            "-o",
            temp / "drc",
            NEW / PCB,
        )
        drc = json.loads((temp / "drc").read_text())
        assert not drc["ignored_checks"] and not drc["violations"] and not drc["unconnected_items"]
        assert [(v["type"], v["description"]) for v in drc["schematic_parity"]] == [
            ("missing_footprint", "Missing footprint A_U201 (ES9292QPRO)")
        ]
        results.update(
            kicad=version,
            erc=0,
            placed_drc=0,
            placed_opens=0,
            parity=drc["schematic_parity"],
            stack_and_copper_unchanged=True,
            baseline_sha256=SIGNAL_SHA,
            files={
                p.name: sha256(p.read_bytes()).hexdigest()
                for p in sorted(NEW.glob("*.kicad_*"))
                if p.suffix != ".kicad_prl"
            },
            audio_qualified=False,
            fabrication_released=False,
        )
        (ROOT / "verification.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
