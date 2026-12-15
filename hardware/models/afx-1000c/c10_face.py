"""Carry the C09 artwork and coordinate datum forward with new insert cutouts."""

import json

from c09_mechanical import OUT as OLD
from c09_mechanical import slides
from c10_controller import ROOT, mounts, outline

OUT = ROOT / "mechanical"
slots = [[6.7, 4.5], [6.7, 4.5], [6.3, 4.2], [8.7, 4.5]]


def make():
    s = (OLD / "locations.scad").read_text().split("boards=")[0]
    for label, data in [("boards", [[222, 33]]), ("mounts", mounts), ("panel", outline), ("slots", slots)]:
        s += label + "=" + json.dumps(data) + ";\n"
    (OUT / "locations.scad").write_text(s)
    for name in ["assembly", "legends", "fit", "caps"]:
        s = (OLD / (name + ".svg")).read_text().replace("C09", "C10")
        s = s.replace("DEF   USER", "USER   DEF").replace("HI     LO", "SEND   MAIN")
        if name == "caps":
            s = s.replace(' r="5"', ' r="4.25"')
        elif name == "assembly":
            s = s.replace(' r="5.5"', ' r="4.5"')
        else:
            s = s.replace(' r="2.75"', ' r="4.8"').replace(' r="1.625"', ' r="1.35"')
        for (x, y, _, _, w, h), (u, v) in zip(slides, slots):
            s = s.replace(
                f'x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}"',
                f'x="{x - u / 2}" y="{y - v / 2}" width="{u}" height="{v}"',
            )
        if name == "legends":
            assert 'width="76" height="17"' in s
        (OUT / (name + ".svg")).write_text(s)


if __name__ == "__main__":
    make()
