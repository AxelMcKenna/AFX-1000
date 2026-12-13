"""Derive C05 from the pinned S06 track, zone, via and pad geometry."""

import re
from hashlib import sha256

from design import HERE
from model import S06, SIGNAL_SHA

from hardware.electronics.common.sexpr import a, children, first, read_sexpr, sexpr

OLD = S06 / "signal"
ROOT = HERE / "c05"
NEW = ROOT / "signal"
PCB = "signal_main.kicad_pcb"
PROBES = {"A_J203", "A_J602", "A_J606", "D_J1003", "D_J1005", "D_J1006", "D_J1007"}
RATIOS = {
    f"A_R{i}": v + " 0.05% 5ppm"
    for i, v in enumerate(["115k", "7.87k", "115k", "7.87k", "249k", "7.87k", "249k", "2.94k"], 134)
}
CHANGED = PROBES | set(RATIOS)
LIB = "../../../../cad/engineering-06/signal/libraries"


def props(obj):
    return {p[1]: p for p in children(obj, "property")}


def modify(obj, board):
    fields = props(obj)
    ref = fields["Reference"][2]
    if ref in PROBES:
        # Retain the service option, with no header on the production BOM.
        if board:
            attr = first(obj, "attr")
            assert attr[1:] == ["through_hole"]
            attr.extend(map(a, ("exclude_from_pos_files", "exclude_from_bom", "dnp")))
        else:
            first(obj, "in_bom")[1] = a("no")
            first(obj, "dnp")[1] = a("yes")
    else:
        fields["Value"][2] = RATIOS[ref]
        if "Datasheet" in fields:
            fields["Datasheet"][2] = ""
    return ref


def blocks(text):
    return re.finditer(r'(?ms)^\t\(footprint ".*?^\t\)$', text)


def generate():
    NEW.mkdir(parents=True, exist_ok=True)
    assert sha256((OLD / PCB).read_bytes()).hexdigest() == SIGNAL_SHA
    for name in ["signal_main.kicad_pro", "signal_main.kicad_dru", "fp-lib-table", "sym-lib-table"]:
        txt = (OLD / name).read_text()
        if name.endswith("lib-table"):
            txt = txt.replace("${KIPRJMOD}/libraries/", "${KIPRJMOD}/" + LIB + "/")
        (NEW / name).write_text(txt)
    seen = set()
    for path in sorted(OLD.glob("*.kicad_sch")):
        text = path.read_text()
        if path.name == "signal_main.kicad_sch":
            text = text.replace(
                "AFX-1000 integrated signal main", "AFX-1000C signal study - HOLD FABRICATION"
            ).replace('(rev "TBI01")', '(rev "C05")')
        elif any(f'"{ref}"' in text for ref in CHANGED):
            tree = read_sexpr(text)
            for symbol in children(tree, "symbol"):
                if props(symbol)["Reference"][2] in CHANGED:
                    seen.add(modify(symbol, False))
            text = sexpr(tree) + "\n"
        (NEW / path.name).write_text(text)
    assert seen == CHANGED
    seen.clear()
    text = (OLD / PCB).read_text()
    edits = []
    for match in blocks(text):
        block = match.group()
        ref = re.search(r'\(property "Reference" "([^"]+)"', block)[1]
        if ref in CHANGED:
            obj = read_sexpr(block)
            seen.add(modify(obj, True))
            if ref in PROBES:
                block = block.replace("(attr through_hole)", sexpr(first(obj, "attr")))
            else:
                for key in ("Value", "Datasheet"):
                    if key in props(obj):
                        block = re.sub(
                            r'(\(property "' + key + r'" )"[^"]*"',
                            lambda m: m[1] + sexpr(props(obj)[key][2]),
                            block,
                        )
            assert read_sexpr(block) == obj
            edits.append((match.start(), match.end(), block))
    assert seen == CHANGED
    for start, end, block in reversed(edits):
        text = text[:start] + block + text[end:]
    (NEW / PCB).write_text(text)


if __name__ == "__main__":
    generate()
