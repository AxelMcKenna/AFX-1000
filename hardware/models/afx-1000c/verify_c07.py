"""Run native KiCad checks, reconcile firmware pins and model C07 levels."""

import csv
import json
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

from c07.firmware.calibrate import header
from c07_audio import build as audio
from c07_costs import ROOT, evaluate, lots
from c07_tile import build as tile

from hardware.electronics.common.netlists import netlist, number


def run(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL)


def check(folder, name, expected, tmp):
    base = ROOT / folder / name
    for kind, check, suffix, opts in [
        ("sch", "erc", ".kicad_sch", []),
        ("pcb", "drc", ".kicad_pcb", ["--schematic-parity", "--all-track-errors"]),
    ]:
        run(
            "kicad-cli",
            kind,
            check,
            base.with_suffix(suffix),
            "--format",
            "json",
            "--exit-code-violations",
            *opts,
            "-o",
            tmp / check,
        )
    run(
        "kicad-cli",
        "sch",
        "export",
        "netlist",
        "--format",
        "kicadxml",
        base.with_suffix(".kicad_sch"),
        "-o",
        tmp / "net.xml",
    )
    parts, pins = netlist(tmp / "net.xml")
    assert expected == json.loads((base.parent / "components.json").read_text())
    assert {p["ref"] for p in expected} == set(parts)
    for p in expected:
        r = p["ref"]
        assert parts[r].findtext("value") == p["part"] and parts[r].findtext("footprint") == p["footprint"]
        for pin in p["pins"]:
            n = pins[r][pin["number"]]
            assert n == pin["net"] if pin["net"] else n.startswith("unconnected-"), (r, pin, n)
    return parts, pins


def level(parts, pins):
    def v(ref):
        return number(parts[ref].findtext("value"))

    for ref, links in {
        "K1": {4: "OUT_L", 6: "IN_L", 8: "WET_L", 13: "OUT_R", 11: "IN_R", 9: "WET_R"},
        "K2": {1: "+5V", 2: "IP_L", 3: "PAD_L", 6: "PAD_R", 7: "IP_R", 8: "GAIN_LOW"},
        "K3": {1: "+5V", 3: "FB_L", 4: "OP_L", 5: "OP_R", 6: "FB_R", 8: "GAIN_LOW"},
        "U33": {1: "EXT_RAILS_OK", 5: "V24_SENSE"},
        "U24": {9: "RELAY_PERMISSION"},
        "Q2": {1: "GATE", 2: "GND", 3: "GAIN_LOW"},
    }.items():
        for pin, net in links.items():
            assert pins[ref][str(pin)] == net
    for prefix in "RC":
        for i in range(410, 420):
            left = prefix + str(i)
            if left in parts:
                assert v(left) == v(prefix + str(i + 20))

    def par(x, y):
        return x * y / (x + y)

    # Model a low-Z source, 20k assumed ADC port, 100 ohm assumed DAC source,
    # 10k receiving line input. Codec internal filters and active errors excluded.
    ri = par(v("R413"), 20000)
    ro = par(v("R418"), 10000)
    noise = -10 * math.log10(10**-11 + 10**-11.1)
    result = {}
    for send in [False, True]:
        nominal = 0.1**0.5 if send else 0.775 * 10**0.2
        fi = v("R411") if send else par(v("R411"), v("R419"))
        fo = par(v("R416"), v("R414")) if send else v("R416")

        def response(f):
            s = 2j * math.pi * f

            def z(ref):
                return 1 / (s * v(ref))

            adc = par(fi, z("C411")) / (v("R410") + z("C410")) * ri / (ri + v("R412") + z("C412"))
            dac = par(fo, z("C415")) / (v("R415") + 100 + z("C413")) * ro / (ro + v("R417") + z("C414"))
            return abs(adc), abs(dac)

        a, b = response(1000)
        peak = min(1 / a, 0.94 * b)

        def db(x):
            return 20 * math.log10(x)

        assert peak * math.sqrt(2) * (1 + v("R417") / ro) < 22.3 / 2 - 1
        result["send" if send else "master"] = dict(
            adc_gain=a,
            output_gain=b,
            nominal_v=nominal,
            ceiling_v=peak,
            headroom_db=db(peak / nominal),
            peak_dbu=db(peak / 0.775),
            trim_db=-db(a * b),
            trim_if_adc_3v6pp_db=-db(a * b / (3.6 / 2**1.5)),
            optimistic_chip_snr_db=noise + db(a * nominal),
            response_20Hz_db=db(math.prod(response(20)) / (a * b)),
            response_20kHz_db=db(math.prod(response(20000)) / (a * b)),
        )
        assert abs(result["send" if send else "master"]["trim_if_adc_3v6pp_db"]) < 3
    return {k: {i: round(j, 4) for i, j in values.items()} for k, values in result.items()}


def panel(pins):
    rows = []
    for c in json.loads((ROOT.parents[2] / "firmware/control-inputs.json").read_text())["front_inputs"]:
        n = c["logical_index"]
        t = c["address"] - 32
        local = n % 14 if n < 28 else n - 28 + 7
        net = f"CONTROL_{local:02}"
        assert pins["J4"][str(2 + local)] == pins["U2"][str(c["soic_pin"])] == net
        rows.append(("key", n, c["id"], f"T{t}.J4.{local + 2}", "close to J4.1"))
    for c in csv.DictReader((ROOT.parent / "panels/lot-channels.csv").open()):
        n = int(c["channel"])
        t, k = divmod(n, 24)
        h, p = ("J1", 2 + k) if k < 12 else ("J2", 25 - k)
        assert pins[h][str(p)] == pins["U1"][str(5 + k)] == f"LED_{k:02}"
        dest = c["installed_at"]
        if 69 <= n <= 92:
            dest += "." + "abcdefgP"[(n - 69) % 8]
        rows.append(("LED", n, dest, f"T{t}.{h}.{p}", f"anode to T{t}.{h}.1"))
    for i in range(10):
        rows.append(("pot", i, f"RV{i + 1}.2", f"D{i + 15}", "1 AGND / 3 +3V3A"))
    assert len(rows) == 138 and len({r[3] for r in rows}) == 138
    with (ROOT / "panel.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["function", "index", "destination", "source", "return_or_feed"])
        w.writerows(rows)


def software(tmp):
    data = [
        dict(mode=m, channel=c, dry_v=x, wet_v=x * y)
        for (m, x) in [("master", 1.228), ("send", 0.316)]
        for c, y in [("L", 0.97), ("R", 1.03)]
    ]
    data[2]["wet_v"] = 0.26
    for broken in (data[:-1], data + data[:1], [dict(data[0], wet_v=0.25), *data[1:]]):
        try:
            header(broken)
        except ValueError:
            continue
        raise AssertionError("Unsafe calibration accepted")
    fw = ROOT / "firmware"
    for p in fw.glob("*.h"):
        shutil.copy(p, tmp)
    shutil.copy(fw / "test.cpp", tmp)
    for measured in (False, True):
        if measured:
            (tmp / "Trim.h").write_text(header(data))
        run(
            "g++",
            "-std=c++20",
            "-Wall",
            "-Werror",
            "-O3",
            "-I",
            ROOT.parents[2] / "firmware",
            tmp / "test.cpp",
            "-o",
            tmp / "test",
        )
        run(tmp / "test")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        levels = level(*check("audio", "insert", audio(), tmp))
        panel(check("tile", "tile", tile(), tmp)[1])
        software(tmp)
        assert evaluate(lots()) == json.loads((ROOT / "cost-check.json").read_text())
        (ROOT / "levels.json").write_text(json.dumps(levels, indent=2) + "\n")
        print("Native checks, panel, estimates and C07 host tests passed", levels)
