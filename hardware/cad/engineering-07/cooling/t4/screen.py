"""T3 and T4 contact sensitivity at fixed loss, including incomplete wetting."""
# ruff: noqa: E402

import json
import sys
from math import prod
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "windows")]

from model import K_MASK, MASK, film
from post import post_resistance
from shoulders import BASES, ROOT, offset, profile, read
from thermal import AMBIENT, resistance, solve

CASES = {"nominal": (5, 0.15, 6, 150, 3), "adverse": (3, 0.21, 4, 130, 2)}


def slab(tip, args):
    return resistance(prod(tip), *args) + 1000 * MASK / K_MASK / prod(tip)


def run():
    data = read(ROOT.parent / "layout.json")
    windows = read(ROOT.parent / "windows/model.json")
    report = dict(ambient_C=AMBIENT, mask_mm=MASK, k_mask=K_MASK, unlanded_W=data["unlanded_W"], cases={})
    for label, (h, *args) in CASES.items():
        original = solve(data, h)[0]
        new = solve(data, h, profile_fn=profile, base_offset=offset)[0]
        rows = {}
        for ref, c in data["contacts"].items():
            tip, power = c["size"], c["watts"]
            t0, t1 = original["land_C"][ref], new["land_C"][ref]
            extra = {}
            if ref in windows["contacts"]:
                # Same footprint, gel, step and mask for T3 and T4. Reuse the 3D solution,
                # changing only the local plate boundary for the new heat distribution.
                result = windows["contacts"][ref][label]
                assert abs(result["local_plate_C"] - t0) <= 0.00051
                assert [result[key] for key in ["h", "gap_over_mask_mm", "k_gel", "k_ceramic", "k_bond"]] == [
                    h,
                    *args,
                ]
                r0 = r1 = result["samples"][0]["R_K_W"]
                extra["max_offset_C"] = round(result["max_sample_C"] + t1 - t0, 3)
            else:
                r0 = r1 = slab(tip, args)
                if ref in BASES:

                    def measure(interface):
                        return post_resistance(
                            ref, tip, *args, interface=interface, profile_fn=profile, base_offset=offset
                        )

                    r1 = measure(film(None))

                    # Omit the rightmost quarter of the tip. Integrate partial cells exactly.
                    def dry_edge(x, y, dx, *material):
                        wet = ((tip[0] / 4 - x) / dx + 0.5).clip(0, 1)
                        assert abs(wet.mean() - 0.75) < 1e-8
                        return film(None)(x, y, dx, *material) * wet

                    extra["dry_quarter_C"] = round(t1 + power * measure(dry_edge), 3)
            rows[ref] = dict(
                watts=power,
                T3_C=round(t0 + power * r0, 3),
                T4_C=round(t1 + power * r1, 3),
                T4_K_W=round(r1, 4),
                **extra,
            )
            print(label, ref, rows[ref], flush=True)
        report["cases"][label] = dict(
            plate=new, gap_mm=args[0], k_gel=args[1], k_ceramic=args[2], k_bond=args[3], contacts=rows
        )
    (ROOT / "screen.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    run()
