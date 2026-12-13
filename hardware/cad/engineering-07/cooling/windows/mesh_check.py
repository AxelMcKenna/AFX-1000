"""Compare contact solutions on independent cell sizes at nominal registration."""

import json

from model import HERE, WINDOWS, compare, read


def run():
    contacts = read(HERE.parent / "layout.json")["contacts"]
    d = read(HERE / "model.json")
    result = {}
    for ref in WINDOWS:
        c = d["contacts"][ref]["nominal"]
        fine = compare(
            ref, contacts[ref], c["local_plate_C"], (5, 0.15, 6, 150, 3), dx=0.05, offsets=[(0, 0)]
        )
        delta = round(abs(c["samples"][0]["copper_C"] - fine["samples"][0]["copper_C"]), 4)
        result[ref] = {
            "coarse_mm": 0.1,
            "fine_mm": 0.05,
            "refined_C": fine["samples"][0]["copper_C"],
            "change_C": delta,
        }
        print(ref, result[ref], flush=True)
        assert delta < 0.25
    (HERE / "convergence.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    run()
