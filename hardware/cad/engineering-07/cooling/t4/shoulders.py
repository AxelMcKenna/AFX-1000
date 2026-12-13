"""P06-T4 geometry in installed mm. Never shift the contact tip."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from design import read, sections  # noqa: E402

BASES = {"P_U102": (4.6, 4.9, 6.2), "P_U11": (5.0, 5.1, 6.2)}


def profile(name, tip):
    return ([BASES[name]] if name in BASES else []) + sections(name, tip)


def offset(name):
    return (-1.3, 0.9) if name == "P_U102" else (0.0, 0.0)


def make(folder, out):
    from build import build

    path = out / "layout.json"
    build(folder, out, profile_fn=profile, base_offset=offset, report=path)
    d = read(path)
    result = dict(checks=d["checks"], posts={})
    for name, c in d["contacts"].items():
        x, y = c["center"]
        ox, oy = offset(name)
        result["posts"][name] = dict(
            tip_xy_mm=[round(x, 3), round(y, 3)],
            base_xy_mm=[round(x + ox, 3), round(y + oy, 3)],
            levels_wh_top_mm=profile(name, c["size"]),
        )
    path.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    make(Path(sys.argv[1]), Path(sys.argv[2]))
