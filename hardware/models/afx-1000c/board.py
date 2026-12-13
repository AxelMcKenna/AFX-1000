"""Four-layer placement and migration of compatible P03 copper. KiCad 9 format."""

import math
import re
import uuid
from pathlib import Path

from design import MONITOR, NAME, OUT, SOURCE, design, schematic

from hardware.electronics.common.sexpr import a, children, first, read_sexpr, sexpr

LIB = Path("/usr/share/kicad/footprints")
KEEP = {"F.Cu", "B.Cu", "In1.Cu", "In2.Cu"}


def uid(key):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, "AFX-1000C/C01/" + key))


def strip(node, tags):
    node[:] = [x for x in node if not (isinstance(x, list) and x[0] in tags)]


def local_fp(part, x, y, back=False):
    lib, name = part["footprint"].split(":")
    base = {"RMX_P03": SOURCE, "RMX_E13": MONITOR}.get(lib, LIB)
    if lib == "RMX_C01":
        base = SOURCE if name.startswith("DD-") else MONITOR
        lib = "RMX_P03" if base == SOURCE else "RMX_E13"
    fp = read_sexpr((base / (lib + ".pretty") / (name + ".kicad_mod")).read_text())
    fp[1] = part["footprint"]
    strip(fp, {"version", "generator", "generator_version", "model", "uuid", "fp_text"})
    ref = part["ref"]
    fp[3:3] = [[a("uuid"), uid(ref)], [a("at"), x, y]]
    for i, p in enumerate(fp[2:]):
        if not isinstance(p, list):
            continue
        for ident in children(p, "uuid"):
            ident[1] = uid(ref + ":" + str(i))
        if p[0] == "property":
            if p[1] == "Reference":
                p[2] = ref
                first(p, "layer")[1] = "F.Fab"
            if p[1] == "Value":
                p[2] = part["part"]
        if back:
            for t in ("at", "start", "end", "center"):
                for pos in children(p, t):
                    pos[2] = -float(pos[2])
            for t in ("layer", "layers"):
                for layer in [p] if p[0] == t else children(p, t):
                    layer[1:] = [v.replace("F.", "B.") for v in layer[1:]]
            if p[0] == "property":
                first(p, "effects").append([a("justify"), a("mirror")])
    return fp


def monitor_placement(parts):
    # Place each window's resistors and caps under its comparator, reserving
    # the center for inverters and the reference. Y grows towards the source.
    active = [110, 147, 208, 245, 168, 186, 158, 198, 129, 227, 177, 138]
    groups = [0] * 5
    decoupling = iter([110, 147, 208, 245, 168, 186, 158, 198, 129, 227, 177, 138])
    aux = 0
    for c in parts:
        kind = c["ref"][0]
        i = int(c["ref"][1:]) - 500
        if kind == "J":
            f = local_fp(c, [116, 144, 197, 232][i - 1], 97)
            first(f, "at").append(90)
            for pad in children(f, "pad"):
                first(pad, "at").append(90)
            yield f
        elif kind == "U":
            yield local_fp(c, active[i - 1], 87)
        elif kind == "C" and 37 <= i <= 48:
            yield local_fp(c, next(decoupling), 76.7, True)
        else:
            if (kind == "R" and i <= 101) or (kind == "C" and i <= 32):
                names = " ".join(p["net"] for p in c["pins"])
                group = next(
                    j
                    for j, pattern in enumerate(("P19|N19", "P12|N12", "NBIAS", "5V_DIG|V5_REG"))
                    if re.search(pattern, names)
                )
                n = groups[group]
                groups[group] += 1
                x = [102.5, 132, 196, 226][group] + 4.25 * (n % 7)
                y = 79.5 + 2.9 * (n // 7)
            else:
                x = 162 + 4.1 * (aux % 8)
                y = 79.5 + 2.9 * (aux // 8)
                aux += 1
            yield local_fp(c, x, y, True)


def build():
    parts = design()
    schematic(parts)
    by_ref = {p["ref"]: p for p in parts}
    board = read_sexpr((SOURCE / "power_p03.kicad_pcb").read_text())
    # Remap labelled KiCad 10 nets to the numeric KiCad 9 board representation.
    nets = {}

    def net(name):
        return nets.setdefault(name, len(nets) + 1)

    items = []
    package = OUT / "RMX_C01.pretty"
    package.mkdir(exist_ok=True)
    for mod in [
        next((SOURCE / "RMX_P03.pretty").glob("DD-*.kicad_mod")),
        next((MONITOR / "RMX_E13.pretty").glob("C1005*.kicad_mod")),
    ]:
        tree = read_sexpr(mod.read_text())
        strip(tree, {"duplicate_pad_numbers_are_jumpers", "embedded_fonts"})
        first(tree, "version")[1] = a("20241229")
        (package / mod.name).write_text(sexpr(tree) + "\n")
    for f in children(board, "footprint"):
        r = first(f, "property")[2]
        if r in ("C32", "C33"):
            name = by_ref[r]["footprint"]
            f[1] = name
            if r == "C32":
                tree = read_sexpr(sexpr(f))
                tree[1] = name.split(":")[1]
                strip(tree, {"at", "uuid", "duplicate_pad_numbers_are_jumpers", "embedded_fonts"})
                tree.insert(2, [a("version"), a("20241229")])
                first(tree, "property")[2] = "REF**"
                for p in children(tree, "pad"):
                    strip(p, {"net"})
                (package / (tree[1] + ".kicad_mod")).write_text(sexpr(tree) + "\n")
        if r in ("U10", "U11"):
            f = local_fp(by_ref[r], *map(float, first(f, "at")[1:3]), back=True)
        items.append(f)
    items.extend(monitor_placement(parts[255:]))
    for f in items:
        strip(f, {"duplicate_pad_numbers_are_jumpers", "embedded_fonts"})
        ref = first(f, "property")[2]
        if ref.startswith("H"):
            continue
        c = by_ref[ref]
        props = {p[1]: p for p in children(f, "property")}
        props["Value"][2] = c["part"]
        assert f[1] == c["footprint"], ref
        pins = {p["number"]: p for p in c["pins"]}
        assert {p[1] for p in children(f, "pad") if p[1]} == set(pins), ref
        for p in children(f, "pad"):
            if not p[1]:
                continue
            strip(p, {"net"})
            pin = pins[p[1]]
            n = "/" + pin["net"] if pin["net"] else f"unconnected-({ref}-{pin['name']}-Pad{p[1]})"
            p.append([a("net"), net(n), n])
    for tag in ("segment", "via"):
        for t in children(board, tag):
            if tag == "segment" and first(t, "layer")[1] not in KEEP:
                continue
            # Legacy return crosses the corrected U11 shutdown pad.
            if first(t, "uuid")[1] == "3146197f-80de-4dbc-b9e9-8e6fa7065592":
                continue
            points = [list(map(float, v[1:3])) for k in ("start", "end", "at") for v in children(t, k)]
            if any(math.dist(pt, p) < 3.35 for pt in points for p in [(192.5, 128.5), (223, 127)]):
                continue
            strip(t, {"capping", "covering", "plugging", "filling"})
            n = first(t, "net")
            n[1] = net(n[1])
            items.append(t)
    for z in children(board, "zone"):
        if not children(z, "layer") or first(z, "layer")[1] not in ("F.Cu", "B.Cu") or children(z, "keepout"):
            continue
        strip(z, {"filled_polygon"})
        n = first(z, "net")
        name = n[1]
        n[1] = net(name)
        z.insert(2, [a("net_name"), name])
        items.append(z)
    header = """(kicad_pcb (version 20241229) (generator pcbnew)
(general (thickness 1.6)) (paper "A4")
(layers (0 "F.Cu" signal) (4 "In1.Cu" power) (6 "In2.Cu" signal) (2 "B.Cu" signal)
(13 "F.Paste" user) (15 "B.Paste" user) (5 "F.SilkS" user) (7 "B.SilkS" user)
(1 "F.Mask" user) (3 "B.Mask" user) (25 "Edge.Cuts" user) (31 "F.CrtYd" user)
(29 "B.CrtYd" user) (35 "F.Fab" user) (33 "B.Fab" user))
(setup (pad_to_mask_clearance 0))
(net 0 "")
(gr_rect (start 100 75) (end 260 145) (stroke (width .05) (type default)) (fill no) (layer "Edge.Cuts"))
(gr_text "AFX-1000C   C01   /   DO NOT POWER" (at 177 97) (layer "F.SilkS") (effects (font (size 1 1) (thickness .16))))"""
    lines = [header] + [f'(net {v} "{k}")' for k, v in nets.items()]
    lines.extend(map(sexpr, items))
    lines.append(
        f'(zone (uuid "{uid("plane")}") (net {nets["/AGND"]}) (net_name "/AGND") (layer "In1.Cu") (hatch edge .5) (connect_pads yes (clearance .16)) (min_thickness .16) (fill yes (thermal_gap .24) (thermal_bridge_width .35)) (polygon (pts (xy 100.6 75.6) (xy 259.4 75.6) (xy 259.4 144.4) (xy 100.6 144.4))))'
    )
    # Preserved monitor copper in 100 um steps from the top-left corner.
    for i, row in enumerate((OUT.parent / "monitor.routes").read_text().splitlines()):
        label, kind, *coords = row.split()
        n = nets[label]
        assert kind in ("v", "s")

        def pt(x, y):
            return f"{100 + int(x) / 10:g} {75 + int(y) / 10:g}"

        key = uid("sense:" + str(i))
        if kind == "s":
            x, y, u, v, layer = coords
            face = ["F.Cu", "B.Cu", "In2.Cu"][int(layer)]
            lines.append(
                f'(segment (start {pt(x, y)}) (end {pt(u, v)}) (width 0.16) (layer "{face}") (net {n}) (uuid "{key}"))'
            )
        else:
            lines.append(
                f'(via (at {pt(*coords)}) (size 0.56) (drill 0.24) (layers "F.Cu" "B.Cu") (net {n}) (uuid "{key}"))'
            )
    (OUT / (NAME + ".kicad_pcb")).write_text("\n".join(lines + [")"]) + "\n")
    (OUT / (NAME + ".kicad_dru")).write_text((SOURCE / "power_p03.kicad_dru").read_text())


if __name__ == "__main__":
    build()
