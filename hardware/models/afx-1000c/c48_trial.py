"""Recheck the unpowered C48B trial using common case geometry and a lid-mounted C26."""

import csv
from zipfile import ZipFile

import c47_plug_card
import c47_plugs
import c48_keys
import c48_rotary
import c48_selectors
from c37_shop import table
from c46_blanks import cyl, export
from c48_design import BASE, ROOT


def check(kit, folder, save):
    folder.mkdir(parents=True)
    doc = BASE / "c47/mechanical"
    with ZipFile(kit) as z:
        assert z.testzip() is None
        for name in ("mounts.csv", "reach.csv", "print.csv", "leads.csv", "leads.svg", "trial.svg"):
            assert z.read(name) == (doc / name).read_bytes()
        parts = list(csv.DictReader((doc / "print.csv").read_text().splitlines()))
        assert len(parts) == 32
        for row in parts:
            name = row["name"] + ".stl"
            (folder / name).write_bytes(z.read("stl/" + name))
        for name in ("registration.pdf", "leads.pdf", "rca.svg", "run.svg"):
            (folder.parent / name).write_bytes(z.read(name))
        trial = z.read("trial.svg").decode().replace("C47B + C45B", "C48B + C47B + C45B")
        (folder.parent / "trial.svg").write_text(trial)
    inputs = {k: (doc / k).read_text() for k in ["mounts.csv", "reach.csv"]}
    rows = c47_plugs.check(folder, inputs, controller=ROOT)
    for row in parts:
        if row["name"].startswith("plug"):
            assert (folder / (row["name"] + ".stl")).is_file()
    # Circumscribe the 9.50 mm guard with a 64-sided print. The extra
    # 0.02 mm is below ordinary print error. Check the result after slicing.
    gauge = export(cyl(0, 0, 9.52, 0, 13.5), folder / "capFit.stl")
    parts.append(
        dict(
            name="capFit",
            trial=1,
            additional=0,
            installed=0,
            x_mm=9.52,
            y_mm=9.52,
            z_mm=13.5,
            solid_g_total=round(gauge.volume() * 0.00124, 2),
        )
    )
    knobs = c48_rotary.check(folder, parts, save)
    switches = c48_selectors.check(folder, parts)
    keys = c48_keys.check(folder, parts)
    for name in c48_keys.PRINTS:
        item = ROOT / "key-fit" / (name + ".stl")
        generated = (folder / item.name).read_bytes()
        if save:
            item.parent.mkdir(exist_ok=True)
            item.write_bytes(generated)
        assert item.read_bytes() == generated, name
    for name in ("switchPlate", "switchDeck", "slide", "dry"):
        item = ROOT / "selector-fit" / (name + ".stl")
        generated = (folder / item.name).read_bytes()
        if save:
            item.parent.mkdir(exist_ok=True)
            item.write_bytes(generated)
        assert item.read_bytes() == generated, name
    card = c48_selectors.drawing(folder)
    if save:
        (ROOT / "selectors.svg").write_text(card)
    assert (ROOT / "selectors.svg").read_text() == card
    table(ROOT / "print.csv", parts, save)
    table(ROOT / "bundle.csv", rows, save)
    drawing = c47_plug_card.bundle_drawing(rows, onboard=True)
    assert "mock taps" not in drawing and "C26" in drawing and "C47B" not in drawing
    if save:
        (ROOT / "bundle.svg").write_text(drawing)
    assert drawing == (ROOT / "bundle.svg").read_text()
    grams = sum(float(r["solid_g_total"]) for r in parts)
    assert grams * 1.2 < 1000
    return dict(
        poses=len(rows),
        max_lift_mm=rows[-1]["lift_mm"],
        min_sampled_gap_lower_mm=min(r["min_sampled_gap_lower_mm"] for r in rows),
        models=len(parts),
        selectors=switches,
        rotary=knobs,
        pushbuttons=keys,
        solid_g=round(grams, 1),
        with_allowance_g=round(grams * 1.2, 1),
    )
