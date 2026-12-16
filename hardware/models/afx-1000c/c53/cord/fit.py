"""Unpowered C53 J4 study with no intermediate tap corner. Units mm."""

import hashlib
import json
import math
import tempfile
from pathlib import Path
from zipfile import ZipFile

import c47_bundle as bundle
import c47_plugs as plugs
import numpy as np
from c20_fit import box
from c47_rca import rounded
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
FREE = (166, 155, 144, 133)
ERRORS = (-1, 0, 1)
SPANS = tuple(f + bundle.ENDS for f in FREE)
ANGLE = 20
HEIGHTS = tuple(i / 2 for i in range(81))


def solve(pin, lift, target):
    i = pin - 1
    w, p, y, z = 49 + 2.5 * i, 163.5 - 2.5 * i, 67 - 3 * i, 11.4 + lift
    tilt = math.tan(math.radians(ANGLE))

    def corners(h):
        return [
            (w, 38.7, 8),
            (w, 38.7, 19),
            (w + (h - 38.7) * tilt, h, 19),
            (p - (y - 46) * tilt, y, z),
            (p, 46, z),
            (p, 46, z + 8),
        ]

    def residual(h):
        edges = np.diff(corners(h), axis=0)
        lengths = np.linalg.norm(edges, axis=1)
        units = edges / lengths[:, None]
        a = np.arccos((units[1:] * units[:-1]).sum(axis=1))
        return lengths.sum() + bundle.RADIUS * (a - 2 * np.tan(a / 2)).sum() + bundle.ENDS - target

    h = brentq(residual, 42, 99)
    path, length = rounded(corners(h), bundle.RADIUS)
    assert abs(length + bundle.ENDS - target) < 1e-6
    path = np.array(path)
    # The plug gauge ends at z=19.4+lift. Only the straight terminal
    # segment approaches that face. Keep the two exit straights intact.
    assert np.allclose(path[1], (w, 38.7, 13)) and np.allclose(path[-2], (p, 46, 17.4 + lift))
    assert max(path[:-1, 2][path[:-1, 0] >= 151]) <= 17.4 + lift + 1e-6
    assert np.all(path.min(axis=0) >= [49 - 1e-6, 38.7 - 1e-6, 8 - 1e-6])
    assert np.all(path.max(axis=0) <= [163.51, 78, 59.41])
    return path, h


def screen(wires, paths, fixed, panel, rear):
    # The J4 housing ends at its own exit face. Other housings move
    # with the lid, including their modeled first bends.
    assert np.allclose(paths["P.J4"][0].bounding_box(), (153, 42, 19.4, 166.5, 50, 29.4))
    fixed = dict(fixed)
    panel = dict(panel)
    for ref, objs in paths.items():
        if ref.startswith("P.") and ref != "P.J4":
            panel.update({(ref, i): o for i, o in enumerate(objs)})
    fixed.update({("audio", i): o for i, o in enumerate(rear)})
    # Conservative 3 mm component shelf past the solder row. The gauges
    # already carry the tall W bodies. Restrict tests to the proven path
    # box with more than the 1.04 mm insulation sweep in every direction.
    fixed["shelf"] = box(46, 106, 40.5, 60.7, 8, 11)
    volume = box(47, 166, 37, 80, 6, 61)
    fixed = {k: obj ^ volume for k, obj in fixed.items()}
    fixed = {k: obj for k, obj in fixed.items() if not obj.is_empty()}
    return bundle.check(wires, paths, fixed, panel, onboard=True, trial=(HEIGHTS, SPANS, solve, ERRORS))


def fit(archive):
    with tempfile.TemporaryDirectory() as tmp, ZipFile(archive) as z:
        folder = Path(tmp)
        package = json.loads(z.read("kit.json"))
        assert package == json.loads((HERE.parent / "precision/kit.json").read_text())
        hashes = {
            Path(k).name: hashlib.sha256(z.read(k)).hexdigest()
            for k in z.namelist()
            if k.startswith("fit/") and k.endswith(".stl")
        }
        assert (
            hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
            == package["physical"]["mesh_set_sha256"]
        )
        for name in ["baseL", "baseR", "trialA", "trialW", "jackKey"]:
            (folder / (name + ".stl")).write_bytes(z.read("fit/" + name + ".stl"))
        # The old reach sheet defines the connector coordinates and ordered
        # stock. Source the actual mounts and pad positions from the matched kit.
        precision = HERE.parent / "precision"
        assert z.read("assembly.html") == (precision / "assembly.html").read_bytes()
        boards = json.JSONDecoder().raw_decode(z.read("assembly.html").decode().split("const boards=")[1])[0]
        for i, pad in enumerate(boards[1]["parts"]["J4"]["pads"]):
            assert pad[:3] == [str(i + 1), 37 + 2.5 * i, 36] and pad[-1] == ("STAR5" if i % 2 == 0 else "GND")
        inputs = {
            "mounts.csv": z.read("fit/mounts.csv").decode(),
            "reach.csv": (BASE / "c47/mechanical/reach.csv").read_text(),
        }
        return plugs.check(folder, inputs, controller=precision, cord_trial=screen)
