"""Resistive copper mesh from filled KiCad zones. Units are mm, A and mV."""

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

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("pcb", type=Path)
parser.add_argument("pitch", type=int, choices=(10, 12, 16, 20, 24), help="cells per mm")
parser.add_argument("name", choices=("/GND", "/+5V"))
args = parser.parse_args()
pcb, pitch, name = args.pcb, args.pitch, args.name
if not __debug__:
    raise ValueError("Enable assertions")
board = k.LoadBoard(str(pcb))
assert board.GetCopperLayerCount() in (2, 4)
layers = [0, 2] + ([4, 6] if board.GetCopperLayerCount() == 4 else [])
# Supersample four times in each direction, then keep cells at least half filled.
scale = 4 * pitch
w = 100 * pitch
image = {l: Image.new("L", (4 * w, 4 * w), 0) for l in layers}
draw = {l: ImageDraw.Draw(img) for l, img in image.items()}


def xy(p):
    return tuple(round(i * scale) for i in k.ToMM(p))


def idx(layer, p):
    x, y = k.ToMM(p)
    return (layers.index(layer) * w + int(y * pitch)) * w + int(x * pitch)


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
    stack = [0, 4, 6, 2] if len(layers) == 4 else [0, 2]
    zs = [0, 0.20, 1.4, 1.6] if len(layers) == 4 else [0, 1.6]
    for i, l in enumerate(stack[:-1]):
        links.append((idx(l, p), idx(stack[i + 1], p), math.pi * d * 0.020 / (0.0193 * (zs[i + 1] - zs[i]))))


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
        assert p.IsOnLayer(k.F_Cu) and key not in pins
        pins[key] = idx(0, pos)
        box = p.GetBoundingBox()
        if p.GetDrillSize().x:
            hole(pos, min(k.ToMM(box.GetWidth()), k.ToMM(box.GetHeight())) / 2, k.ToMM(p.GetDrillSize().x))
        else:
            draw[0].rectangle((xy(box.GetOrigin()), xy(box.GetEnd())), fill=255)
mask = np.stack([np.array(im.resize((w, w), Image.Resampling.BOX)) >= 128 for im in image.values()])
draw.clear()
image.clear()
r = np.arange(mask.size, dtype=np.int32).reshape(mask.shape)
a = r[:, :, :-1][mask[:, :, :-1] & mask[:, :, 1:]]
b = r[:, :-1, :][mask[:, :-1, :] & mask[:, 1:, :]]
u, v, g = zip(*links)
src = np.concatenate((a, b, np.asarray(u, dtype=np.int32)))
dst = np.concatenate((a + 1, b + w, np.asarray(v, dtype=np.int32)))
# Approximate 30 um copper, 50 C, 0.0193 mOhm mm
weight = np.r_[np.full(a.size + b.size, 0.03 / 0.0193), g]
del a, b
# Each adjacent pair of square cells is one sheet resistance.
mat = coo_matrix((weight, (src, dst)), shape=(mask.size, mask.size)).tocsr()
del weight, src, dst
_, components = connected_components(mat, directed=False)
reference = "J_PWR1.2" if name == "/GND" else "F1.2"
ref = pins[reference]
live = components == components[ref]
isolated = [pin for pin, loc in pins.items() if not live[loc]]
assert not isolated, isolated
# Ground the reference by removing its row and column after collecting the diagonal.
live[ref] = False
mat = mat + mat.T
diag = np.asarray(mat.sum(axis=1)).ravel()
mat = -mat[live][:, live].tocsc()
mat.setdiag(diag[live])
ids = np.cumsum(live) - 1


def terminal(pin):
    return ids[pins[pin]]


# Superpose static relay currents. Keep loading elsewhere constant.
drive = (
    {"K1": {"Q1.2": 0.1}, "K23": {"Q2.2": 0.042}, "both": {"Q1.2": 0.1, "Q2.2": 0.042}}
    if name == "/GND"
    else {
        "K1": {"K1.1": 0.1},
        "K23": {"K2.1": 0.021, "K3.1": 0.021},
        "both": {"K1.1": 0.1, "K2.1": 0.021, "K3.1": 0.021},
    }
)
rhs = np.zeros((mat.shape[0], len(drive)))
for j, currents in enumerate(drive.values()):
    for pin, current in currents.items():
        rhs[terminal(pin), j] = current
coo = mat.tocoo()
m = spmatrix(coo.data, coo.row, coo.col, mat.shape)
out = matrix(rhs)
cholmod.linsolve(m, out)
res = np.array(out)
assert np.max(abs(mat @ res - rhs)) < 1e-8
print(
    json.dumps(
        {
            label: {p: round(res[terminal(p), j], 7) if p != reference else 0 for p in pins}
            for j, label in enumerate(drive)
        },
        indent=2,
    )
)
