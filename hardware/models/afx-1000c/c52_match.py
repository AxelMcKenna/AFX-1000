"""Cross-check the C52 home population, assembly files and cable schedules."""

import csv
import json
import re
import subprocess

from c52_build import BASE, LABEL, ROOT
from verify_c49 import NEW, OLD

PROJECTS = {"A": ("audio", "insert"), "W": ("power", "power"), "P": ("controller", "panel")}


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def audio(name, data):
    # Only C500 changes. C51 and C54 keep the larger, same-diameter capacitor.
    anchors = {
        "RMX_C47A.kicad_sym": 'C47A_C500"',
        "insert.kicad_sch": 'C47A_C500"',
        "insert.kicad_pcb": '"Reference" "C500"',
        "components.json": '"ref": "C500"',
        "bom.csv": "C500,",
    }
    if name not in anchors:
        return data
    anchor = anchors[name]
    parts = data.decode().split(anchor)
    assert len(parts) == (3 if name.endswith("_sch") else 2)
    for i in range(1, len(parts)):
        head = parts[i][:800]
        assert "100uF 35V" in head, name
        head = head.replace("100uF 35V", "47uF 35V", 1)
        parts[i] = head.replace(OLD, NEW, 1).replace("ZLH.pdf", "YXF.pdf", 1) + parts[i][800:]
    text = anchor.join(parts)
    if name.endswith("_pcb"):
        assert text.count("100uF 35V") == 2
        assert data == (parts[0] + anchor + parts[1].replace("47uF 35V", "100uF 35V", 1)).encode()
    if name.endswith("_sch"):
        text = (
            text.replace(
                "C45B S2 POWER / C21 PANEL / C44 FIRMWARE ONLY", "C52 POWER / C48B PANEL / C49 FIRMWARE ONLY"
            )
            .replace("Standalone RMX - insert", "AFX-1000C home insert")
            .replace('(rev "C47A")', '(rev "C49 on C47B")')
        )
        assert "C52 POWER" in text and text.count("YXF.pdf") == 1
    return text.replace("C47B with C45B S2", "C49 insert with C52 power").encode()


def stage(tmp, power_root=ROOT):
    rev = power_root.name.upper()
    assert rev in ("C52", "C53", "C54")
    for key, (folder, _) in PROJECTS.items():
        source = BASE / dict(A="c47", W=power_root.name, P="c48")[key] / folder
        for path in source.rglob("*"):
            if path.suffix not in (
                ".kicad_sch",
                ".kicad_pcb",
                ".kicad_sym",
                ".kicad_mod",
                ".kicad_pro",
                ".csv",
            ) and path.name not in ("fp-lib-table", "sym-lib-table", "components.json"):
                continue
            target = tmp / folder / path.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            data = path.read_bytes()
            if key == "A":
                data = (
                    audio(path.name, data)
                    .replace(b"C52 POWER", rev.encode() + b" POWER")
                    .replace(b"C52 power", rev.encode() + b" power")
                )
            target.write_bytes(data)
    for filename in ("insert-bom.csv", "insert-positions.csv"):
        (tmp / "audio" / filename).write_bytes(
            (BASE / "c47" / filename).read_bytes().replace(b"A,C47B,", b"A,C49 on C47B,")
        )
    extras = ("divider.svg", "inspect.svg") if rev == "C52" else ()
    for filename in ("power-smt.csv", "positions.csv", *extras):
        (tmp / "power" / filename).write_bytes((power_root / filename).read_bytes())
    hand = (BASE / "c49/non-smt.csv").read_bytes()
    hand = hand.replace(b"C47B with C45B S2", b"C49 insert with C52 power")
    hand = hand.replace(b"W,C45B S2,", b"W,C52 on C51 S2,").replace(b"A,C47B,", b"A,C49 on C47B,")
    if rev in ("C53", "C54"):
        hand = hand.replace(LABEL.encode(), rev.encode() + b" S2").replace(b"C52 power", rev.encode() + b" power")
    if rev == "C54":
        hand = hand.replace(b"Anchor to tray.", b"Anchor to tray. Pin 1 switched by U19. Never join pins 1 and 3.")
    (tmp / "non-smt.csv").write_bytes(hand)
    for name in ["harness.html", "wiring.html"]:
        text = (
            (BASE / "c48" / name)
            .read_text()
            .replace("C48B &nbsp;", "C52 Home &nbsp;")
            .replace("<title>C48B", "<title>C52 Home")
        )
        if rev == "C54":
            text = text.replace("Meter each loose wire", "W.J4 pin 1 is switched. Never bridge pins 1 and 3. Keep the 170 mm leads uncut pending the lid trial. Meter each loose wire")
            text = text.replace("Seed 5 V", "Seed via U19").replace("No wire taps.", "No wire taps. W.J4.1 is switched. Never join 1 and 3. Do not cut to the estimated lengths.")
        (tmp / name).write_text(text.replace("C52 Home", rev + " Home"))


def check_xy(actual, x, y):
    assert abs(actual[0] - float(x)) < 0.00011 and abs(actual[1] - float(y)) < 0.00011, (actual, x, y)


def populate(tmp, power_root=ROOT, *, estimate=None):
    rev = power_root.name.upper()
    power_count = {"C52": 100, "C53": 106, "C54": 110}[rev]
    boards = json.loads(subprocess.check_output(["/usr/bin/python3", BASE / "c52_locator.py", tmp]))
    cart = {}
    for line in rows(estimate or power_root / "estimate.csv"):
        for code in line["placements"].split():
            assert code not in cart, code
            cart[code] = line
    hand = rows(tmp / "non-smt.csv")
    assert len(hand) == 47
    for key, (folder, _) in PROJECTS.items():
        panel = key == "P"
        parts = boards[key]["parts"]
        bom = {}
        for line in rows(
            tmp / folder / dict(A="insert-bom.csv", W="power-smt.csv", P="assembly-bom.csv")[key]
        ):
            refs = line["Designator"].split(",") if panel else line["refs"].split()
            if not panel:
                assert line["board"] == key and int(line["qty_per_board"]) == len(refs)
            for ref in refs:
                assert ref not in bom
                assert (
                    line["Footprint" if panel else "footprint"].split(":")[-1] == parts[ref]["footprint"]
                ), ref
                bom[ref] = line["Comment" if panel else "mpn"]
        positions = rows(tmp / folder / ("insert-positions.csv" if key == "A" else "positions.csv"))
        assert len(positions) == len(bom) == dict(A=125, W=power_count, P=163)[key]
        seen = set()
        for line in positions + [r for r in hand if r["board"] == key]:
            ref = line.get("ref", line.get("Designator"))
            code = key + "." + ref
            assert ref not in seen, code
            seen.add(ref)
            item = parts[ref]
            if "operation" in line:
                assert ref not in bom and item["face"] == line["side"] and item["mode"] == "Owner", code
                item.update(note=line["note"] or item["note"])
                order = cart[code]["order"]
                if code == "W.J4":
                    assert "four 22 AWG XHP-4 leads" in order and "Direct" in line["item"]
                elif key == "A" and ref.startswith("J"):
                    assert "2.54 mm breakaway strips" in order
                elif code == "P.A1":
                    assert "Seed3 65 MB" in order
                elif key == "P" and ref.startswith("J"):
                    assert order == f"B{ref[1]}B-XH-A(LF)(SN)"
                else:
                    assert line["item"] in order, code
            else:
                assert item["face"] == "F.Cu" and line.get("side", line.get("Layer")) == "Top"
                assert bom[ref] == cart[code]["order"] == line.get("mpn", bom[ref]), code
                if panel:
                    assert item["mode"] == "Factory"
                    check_xy(
                        item["origin"], line["Mid X"].removesuffix("mm"), line["Mid Y"].removesuffix("mm")
                    )
                else:
                    assert line["board"] == key and line["revision"] == (
                        "C49 on C47B" if key == "A" else (rev+" S2" if rev!="C52" else LABEL)
                    )
                    check_xy(item["origin"], line["origin_x_mm"], line["origin_y_mm"])
                assert (
                    abs(
                        (item["angle"] - float(line.get("Rotation", line.get("kicad_deg"))) + 180) % 360 - 180
                    )
                    < 0.001
                ), code
            if "marked_pad" in line:
                item["mark"] = line["marked_pad"]
                pad = next(p for p in item["pads"] if p[0] == item["mark"])
                check_xy(
                    [pad[1], (0 if key == "A" else boards[key]["h"]) - pad[2]],
                    line["pad_x_mm"],
                    line["pad_y_mm"],
                )
        assert set(parts) - seen == ({f"E{i}" for i in range(1, 9)} if panel else set())
        for ref, item in parts.items():
            code = key + "." + ref
            item["order"] = cart.pop(code)["order"]
            if code == "W.J4":
                item["order"] = "Four direct 22 AWG leads from the XHP-4 set"
            if item["mode"] == "Electrode":
                item["order"] = "Panel copper"
    assert not cart, cart.keys()
    return boards


def wires(tmp, boards):
    # Both connector circuits must agree even where the two boards use different names.
    nets = {}
    for key, b in boards.items():
        for ref, p in b["parts"].items():
            if ref.startswith("J"):
                for n, *_, net in p["pads"]:
                    nets[f"{key}.{ref}.{n}"] = net
    assert nets["W.J24.2"].startswith("unconnected-")
    path = (tmp / "wiring.html").read_text()
    pairs = re.findall(
        r"<th>([PW]\.J\d+) · (\d)</th><td>([^<]+)</td>\s*<td>([AW]\.J\w+) · (\d)</td><td>(\d+) / (\d+)</td>",
        path,
    )
    measured = re.findall(
        r"<td>([PW]\.J\d+\.\d)</td><td>([AW]\.J\w+\.\d)</td>", (tmp / "harness.html").read_text()
    )
    seed = "VIN_SEED" if "U19" in boards["W"]["parts"] else "STAR5"
    expected = [
        ("P.J2", "A.J_BYP1", "MANUAL_N +3V3", 200, 26),
        ("P.J4", "W.J4", f"VIN5:{seed} GND +5V:STAR5 GND", 170, 22),
        ("P.J5", "A.J_AUD1", "ADC_L ADC_R DAC_L DAC_R GND", 150, 24),
        ("P.J6", "A.J_BP2", "D13:HEARTBEAT D26:DSP_READY D28 D14:SEND +3V3 GND", 200, 24),
        ("W.J3", "A.J_PWR1", "INSERT5:VIN5 GND", 250, 24),
        ("W.J24", "A.J24", "LINE24:VIN24 GND", 250, 24),
    ]
    required = []
    for left, right, signals, length, gauge in expected:
        for i, signal in enumerate(signals.split(), 1):
            a = f"{left}.{3 if left == 'W.J24' and i == 2 else i}"
            b = f"{right}.{i}"
            assert (nets[a], nets[b]) == (signal.split(":")[0], signal.split(":")[-1]), (a, b)
            required.append((a, b, length, gauge))
    assert [
        (l + "." + p, r + "." + q, int(length), int(gauge)) for l, p, _, r, q, length, gauge in pairs
    ] == required
    assert measured == [(a, b) for a, b, _, _ in required]
    return len(required)


def locator(boards):
    c53 = "U18" in boards["W"]["parts"]
    extra = [("W.U18", "Start"), ("W.R43", "Select")] if c53 else []
    text = (BASE / "c19_locator.html").read_text()
    shortcuts = (
        '<nav aria-label="Review critical parts">'
        + "".join(
            f'<button data-jump="{ref}">{ref} · {desc}</button>'
            for ref, desc in [
                ("W.R42", "Trip"),
                *extra,
                ("W.U5", "Timer"),
                ("W.U14", "Reset"),
                ("A.C500", "Inrush"),
                ("P.C26", "Display"),
                ("W.J4", "Direct leads"),
            ]
        )
        + "</nav>"
    )
    data = json.dumps(list(boards.values()), separators=(",", ":")).replace("<", r"\u003c")
    return (
        text.replace("C19 audio insert", "A · C49 on C47B")
        .replace("C14 power", "W · C53 S2" if c53 else "W · C52 on C51 S2")
        .replace("C12 controller", "P · C48B")
        .replace("C19", "C53 Home" if c53 else "C52 Home")
        .replace("/*BOARD_DATA*/null", data)
        .replace("<main>", shortcuts + "<main>")
        .replace(
            "</style>",
            """nav+nav{margin-top:10px}nav+nav button{font-size:13px;padding:6px 9px}
@media(max-width:730px){nav{gap:6px}nav+nav{display:grid;grid-template-columns:repeat(2,1fr)}
body{padding:10px}nav+nav button{padding:5px}header{gap:4px;margin-bottom:10px}
main{margin-top:10px}svg{height:29vh}article{padding:10px}}
</style>""",
        )
        .replace("part.note;", "part.order+'\\n'+part.note;")
        .replace("r+' '+b.parts[r].value", "r+' '+b.parts[r].value+' '+b.parts[r].order")
        .replace("ref+'  ·  '+part.value", "'AWP'[board.selectedIndex]+'.'+ref+'  ·  '+part.value")
        .replace(
            "refresh('U34');",
            """function jump(code){
  const [prefix,ref]=code.split('.');
  board.selectedIndex='AWP'.indexOf(prefix);
  search.value='';filter.selectedIndex=0;detail=true;
  refresh(ref);
  const list=el('list'),row=list.querySelector('[aria-current=true]');
  list.scrollTop=row.getBoundingClientRect().top-list.getBoundingClientRect().top-list.clientHeight/2;
}
for(const button of document.querySelectorAll('[data-jump]'))button.onclick=()=>jump(button.dataset.jump);
jump('W.R42');""",
        )
    )
