"""Extract small DC terminal matrices from filled two-layer KiCad 9 boards."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
import pcbnew as k
from cvxopt import cholmod, matrix, spmatrix
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parent

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--c22", action="store_true")
parser.add_argument("--c24", action="store_true")
parser.add_argument("--c25", action="store_true")
parser.add_argument("--c26", action="store_true")
parser.add_argument("--c27", action="store_true")
parser.add_argument("--c28", action="store_true")
parser.add_argument("--c29", action="store_true")
parser.add_argument("--c31", action="store_true")
parser.add_argument("--c32", action="store_true")
parser.add_argument("--c34", action="store_true")
parser.add_argument("--contact", action="store_true")
parser.add_argument("--c37", action="store_true")
parser.add_argument("--c39", action="store_true")
parser.add_argument("--c48", action="store_true")
parser.add_argument("--c49", action="store_true")
parser.add_argument("--c51", action="store_true")
parser.add_argument("--c53", action="store_true")
parser.add_argument("--c54", action="store_true")
parser.add_argument("--inrush", action="store_true")
parser.add_argument("--c47", action="store_true")
parser.add_argument("--c46", action="store_true")
parser.add_argument("--c38", action="store_true")
parser.add_argument("--c35", action="store_true")
parser.add_argument("--logic34", action="store_true")
parser.add_argument("--logic32", action="store_true")
options, _ = parser.parse_known_args()
if options.logic34:
    from c34_rail import BOARDS, NETS
elif options.logic32:
    from c32_rail import BOARDS, NETS
elif options.c31 or options.c32 or options.c34:
    from c21_dc import NETS as all_nets

    revision = "c34" if options.c34 else "c32" if options.c32 else "c31"
    BOARDS = {"A": revision + "/audio/insert"}
    NETS = {k: v for k, v in all_nets.items() if k.startswith("A.")}
elif options.inrush:
    from c53.startup.ports import BOARDS, NETS
elif options.c54:
    from c54_ports import BOARDS, NETS
elif options.c53:
    from c53_ports import BOARDS, NETS
elif options.c51:
    from c51_ports import BOARDS, NETS
elif options.c49:
    from c49_ports import BOARDS, NETS
elif options.c48:
    from c48_ports import BOARDS, NETS
elif options.c47:
    from c47_ports import BOARDS, NETS
elif options.c46:
    from c46_ports import BOARDS, NETS
elif options.c39:
    from c39_ports import BOARDS, NETS
elif options.c38:
    from c38_ports import BOARDS, NETS
elif options.c37:
    from c35_ports import NETS

    BOARDS = {"W": "c37/power/power"}
elif options.c35:
    from c35_ports import BOARDS, NETS
elif options.c29:
    from c29_ports import BOARDS, NETS
elif options.c28:
    from c28_ports import BOARDS, NETS
elif options.c27:
    from c27_ports import BOARDS, NETS
elif options.c26:
    from c26_ports import BOARDS, NETS
elif options.c25:
    from c25_ports import BOARDS, NETS
elif options.c24:
    from c24_ports import BOARDS, NETS
elif options.c22:
    from c22_ports import BOARDS, NETS
else:
    from c21_dc import BOARDS, NETS
parser.add_argument("key", choices=NETS)
parser.add_argument("pitch", type=int)
args = parser.parse_args()
ports = NETS[args.key].split()
board_id, net = args.key.split(".")
name = "/" + net
board = k.LoadBoard(str(ROOT / (BOARDS[board_id] + ".kicad_pcb")))
assert __debug__ and board.GetCopperLayerCount() == 2
layers = [0, 2]
pitch = args.pitch
if args.contact:
    assert args.c37 and net in ("LIMITED5", "INSERT5") and pitch in (20, 22, 40, 60)
else:
    assert pitch in ((8, 10) if net == "GND" else (20, 22))
# Crop to occupied extents before rasterisation. Filled ground spans the whole board.
boxes = [
    t.GetBoundingBox() for t in list(board.GetTracks()) + list(board.GetPads()) if t.GetNetname() == name
]
if net == "GND":
    boxes.append(board.GetBoardEdgesBoundingBox())
x0, y0 = [
    math.floor(k.ToMM(min(f(b) for b in boxes))) - 1 for f in (lambda b: b.GetLeft(), lambda b: b.GetTop())
]
w = (math.ceil(k.ToMM(max(b.GetRight() for b in boxes))) + 1 - x0) * pitch
height = (math.ceil(k.ToMM(max(b.GetBottom() for b in boxes))) + 1 - y0) * pitch
scale = 4 * pitch
image = {l: Image.new("L", (w * 4, height * 4), 0) for l in layers}
draw = {l: ImageDraw.Draw(img) for l, img in image.items()}


def xy(p):
    x, y = k.ToMM(p)
    return round((x - x0) * scale), round((y - y0) * scale)


def idx(layer, p):
    x, y = k.ToMM(p)
    return (layers.index(layer) * height + int((y - y0) * pitch)) * w + int((x - x0) * pitch)


def circle(layer, p, r):
    x, y = xy(p)
    rad = round(r * scale)
    draw[layer].ellipse((x - rad, y - rad, x + rad, y + rad), fill=255)


for z in board.Zones():
    if z.GetNetname() != name:
        continue
    for l in z.GetLayerSet().Seq():
        copper = z.GetFilledPolysList(l)
        for i in range(copper.OutlineCount()):
            assert not copper.HoleCount(i)
            chain = copper.Outline(i)
            draw[l].polygon([xy(chain.CPoint(j)) for j in range(chain.PointCount())], fill=255)
links = []


def hole(p, r, d):
    # Single vertical connection per layer pair. Idealised filled lands.
    for l in layers:
        circle(l, p, r)
    links.append((idx(0, p), idx(2, p), math.pi * d * 0.020 / (0.0193 * 1.6)))


for t in board.GetTracks():
    if t.GetNetname() != name:
        continue
    if isinstance(t, k.PCB_VIA):
        hole(t.GetPosition(), k.ToMM(t.GetWidth(0)) / 2, k.ToMM(t.GetDrillValue()))
    else:
        l = t.GetLayer()
        a = t.GetStart()
        b = t.GetEnd()
        r = k.ToMM(t.GetWidth()) / 2
        draw[l].line([xy(a), xy(b)], fill=255, width=round(r * 2 * scale))
        for p in (a, b):
            circle(l, p, r)
pins = {}
for f in board.GetFootprints():
    for p in f.Pads():
        if p.GetNetname() != name:
            continue
        key = f.GetReference() + "." + p.GetNumber()
        pos = p.GetPosition()
        assert p.IsOnLayer(k.F_Cu)
        if key in ports:
            assert key not in pins
            pins[key] = idx(0, pos)
        box = p.GetBoundingBox()
        if p.GetDrillSize().x:
            hole(pos, min(k.ToMM(box.GetWidth()), k.ToMM(box.GetHeight())) / 2, k.ToMM(p.GetDrillSize().x))
        else:
            draw[0].rectangle((xy(box.GetOrigin()), xy(box.GetEnd())), fill=255)
mask = np.stack([np.array(im.resize((w, height), Image.Resampling.BOX)) >= 128 for im in image.values()])
draw.clear()
image.clear()
r = np.arange(mask.size, dtype=np.int32).reshape(mask.shape)
a = r[:, :, :-1][mask[:, :, :-1] & mask[:, :, 1:]]
b = r[:, :-1, :][mask[:, :-1, :] & mask[:, 1:, :]]
u, v, g = zip(*links) if links else ([], [], [])
src = np.concatenate((a, b, np.asarray(u, dtype=np.int32)))
dst = np.concatenate((a + 1, b + w, np.asarray(v, dtype=np.int32)))
# Approximate 30 um copper, 50 C, 0.0193 mOhm mm
weight = np.r_[np.full(a.size + b.size, 0.03 / 0.0193), g]
del a, b
# Each adjacent pair of square cells is one sheet resistance.
mat = coo_matrix((weight, (src, dst)), shape=(mask.size, mask.size)).tocsr()
del weight, src, dst
_, components = connected_components(mat, directed=False)
assert set(pins) == set(ports)
reference = ports[0]
ref = pins[reference]
live = components == components[ref]
isolated = [pin for pin, loc in pins.items() if not live[loc]]
assert not isolated, isolated
if args.contact:
    from c37_contact import solve

    print(json.dumps(solve(net, mask, pitch, x0, y0, mat, components, pins)))
    raise SystemExit(0)
# Ground the reference by removing its row and column after collecting the diagonal.
live[ref] = False
mat = mat + mat.T
diag = np.asarray(mat.sum(axis=1)).ravel()
mat = -mat[live][:, live].tocsc()
mat.setdiag(diag[live])
ids = np.cumsum(live) - 1


def terminal(pin):
    return ids[pins[pin]]


coo = mat.tocoo()
m = spmatrix(coo.data, coo.row, coo.col, mat.shape)
del coo
factor = cholmod.symbolic(m)
cholmod.numeric(m, factor)
del m
indices = [terminal(p) for p in ports[1:]]
z = []
for t in indices:
    rhs = matrix(0.0, (mat.shape[0], 1))
    rhs[int(t)] = 1.0
    cholmod.solve(factor, rhs)
    err = mat @ np.asarray(rhs).ravel()
    err[t] -= 1
    assert np.max(abs(err)) < 1e-8
    z.append([rhs[int(t)] for t in indices])
assert np.allclose(z, np.transpose(z)) and min(np.linalg.eigvalsh(z)) > 0
print(json.dumps(dict(ports=ports, pitch=pitch, mOhm=np.array(z).round(6).tolist())))
