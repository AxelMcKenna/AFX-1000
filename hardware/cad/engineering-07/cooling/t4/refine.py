"""Refine both the plate and the new ceramic geometries at nominal load."""

import json

from screen import BASES, CASES, ROOT, film, offset, post_resistance, profile, read, solve


def refine():
    data = read(ROOT.parent / "layout.json")
    nominal = read(ROOT / "screen.json")["cases"]["nominal"]
    h, *args = CASES["nominal"]
    plate = solve(data, h, dx=0.5, profile_fn=profile, base_offset=offset)[0]
    rows = {}
    for ref in BASES:
        c = data["contacts"][ref]
        resistance = post_resistance(
            ref, c["size"], *args, dx=0.05, interface=film(None), profile_fn=profile, base_offset=offset
        )
        temp = plate["land_C"][ref] + c["watts"] * resistance
        delta = abs(temp - nominal["contacts"][ref]["T4_C"])
        rows[ref] = dict(refined_C=round(temp, 4), change_C=round(delta, 4))
        print(ref, rows[ref], flush=True)
        assert delta < 0.25
    (ROOT / "refine.json").write_text(
        json.dumps(dict(plate_mm=0.5, post_mm=0.05, nominal=rows), indent=2) + "\n"
    )


if __name__ == "__main__":
    refine()
