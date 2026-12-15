"""C37D transfer and divider checks. The solder scenarios are sensitivity tests only."""

import csv
import itertools
import json
import subprocess

import c37_fault
from c17_design import write
from c37_contact import scenarios
from c37_design import BASE, ROOT

PITCHES = (20, 22, 40, 60)
PATH = ROOT / "contact.csv"


def extract():
    for pitch in PITCHES:
        halves = [
            json.loads(
                subprocess.check_output(
                    ["/usr/bin/python3", BASE / "c21_mesh.py", "--c37", "--contact", "W." + net, str(pitch)]
                )
            )
            for net in ("LIMITED5", "INSERT5")
        ]
        for left, right in zip(*halves, strict=True):
            row = dict(cells_per_mm=pitch)
            for key in ("dx", "dy", "length", "width", "terminal", "thickness"):
                assert left[key] == right[key]
                row[key + "_mm"] = left[key]
            for side, part in (("left", left), ("right", right)):
                for key in ("area_mm2", "sensed_mOhm", "path_mOhm"):
                    row[side + "_" + key] = part[key]
            yield row


def corners(top, bottom):
    for ref, hi, lo, comparator, gain, offset, resistance in itertools.product((-1, 1), repeat=7):
        above = top * (1 + hi * 0.002)
        below = bottom * (1 + lo * 0.002)
        threshold = 2.5 * (1 + ref * 0.0025) * below / (above + below) + 0.012 * comparator
        drop = threshold / (200 * (1 + gain * 0.0035)) - offset * 0.00005
        yield 1e6 * drop / (39.40 if resistance < 0 else 40.90)


def span(values):
    numbers = list(values)
    return [round(f(numbers), 6) for f in (min, max)]


def check(supply, mesh=False):
    with PATH.open() as f:
        rows = list(csv.DictReader(f))
    if mesh:
        assert rows == [{k: str(v) for k, v in r.items()} for r in extract()]
    pickup = []
    path = []
    centre = []
    for r, (p, geometry) in zip(rows, itertools.product(PITCHES, scenarios()), strict=True):
        assert int(r["cells_per_mm"]) == p
        assert (
            tuple(float(r[x + "_mm"]) for x in ("dx", "dy", "length", "width", "terminal", "thickness"))
            == geometry
        )
        for side in ("left", "right"):
            assert 0 < float(r[side + "_area_mm2"]) <= 1.02 * 1.27
            assert 0 < float(r[side + "_sensed_mOhm"]) < float(r[side + "_path_mOhm"])
        pickup.append(float(r["left_sensed_mOhm"]) + float(r["right_sensed_mOhm"]))
        path.append(float(r["left_path_mOhm"]) + float(r["right_path_mOhm"]))
        if geometry == (0, 0, 2.03, 1.27, 0.381, 0.080):
            centre.append(pickup[-1])
    assert len(centre) == 4 and max(centre) - min(centre) < 0.001
    assert 0 < min(pickup) < max(pickup) < 0.25 and max(path) < 15
    # Board resistance includes both contact drops. The 41.5 mOhm DC model
    # retains extra headroom. The two pickup estimates must not be added.
    assert 0.125 * (40.90 + max(path)) < supply["max_switched_path_mV"]
    with (ROOT / "power/bom.csv").open() as f:
        parts = {r["Reference"]: r["Part_or_value"] for r in csv.DictReader(f)}
    assert [parts[k] for k in ("R39", "R40", "R41", "R42")] == [
        "0.040R 1%",
        "309k 0.1%",
        "6.19k 0.1%",
        "8.45k 0.1%",
    ]
    # Enumerate the actual basket. The reference-current allocation includes drift.
    with (ROOT / "sourcing.csv").open() as f:
        values = [
            float(r["value"][:-2]) * 1000
            for r in csv.DictReader(f)
            if r["package"] == "0603" and r["tolerance"] == "±0.1%" and r["value"].endswith("kΩ")
        ]
    options = []
    for a, b in itertools.product(values, repeat=2):
        if 2.5 * 1.0025 / ((a + b) * 0.998) > 0.000172:
            continue
        bounds = span(corners(a, b))
        if bounds[0] > 172 and bounds[1] < 188:
            options.append([a, b])
    assert [6190, 8450] in options and 309000 in values
    current = span(corners(6190, 8450))
    assert [round(v, 4) for v in current] == c37_fault.bounds(revised=True)["trip_mA"]
    input_uv = [current[0] * 40.90, current[1] * 39.40]
    assert 7049 < input_uv[0] < 7051 and 7380 < input_uv[1] < 7382
    drift = 75e-6 * 25
    unsorted = 39.6 * (1 - drift), 40.4 * (1 + drift) + max(pickup)
    assert 39.40 < unsorted[0] < unsorted[1] < 40.90
    return dict(
        solder_cases=len(rows),
        centred_mOhm=span(centre),
        added_mOhm=span(pickup),
        path_mOhm=span(path),
        unselected_estimate_mOhm=span(unsorted),
        required_installed_mOhm=[39.40, 40.90],
        required_trip_mA=[172, 188],
        divider_candidates=len(values) ** 2,
        matching_ohm=options,
        corners=128,
        sense_at_trip_uV=span(input_uv),
        C37C_same_transfer_trip_mA=span(corners(3300, 6190)),
        C37D_trip_mA=current,
        nominal_at_40mOhm_mA=round(2.5 * 8450 / 14640 / 200 / 0.04 * 1000, 4),
    )


def chart(report):
    """Show the two divider tolerance bands on a common installed-resistance axis."""

    def x(r):
        return 100 + (r - 39.25) * (780 / 1.8)

    def y(i):
        return 410 - (i - 168) * 6.6

    data = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 500" role="img" aria-labelledby="title desc">',
        '<title id="title">C37D overload trip margins</title>',
        '<desc id="desc">Calculated C37D trip extremes fit inside the required window over 39.40 to 40.90 milliohms. The upper C37C curve exceeds the window. No measurements.</desc>',
        '<rect width="960" height="500" fill="#fff"/>',
        '<g font-family="Arial, sans-serif" font-size="16" fill="#19314a">',
        '<text x="36" y="36" font-size="24" font-weight="bold">Rising trip current  /  mA</text>',
        '<text x="925" y="35" text-anchor="end" fill="#964321">CALCULATED   ·   HARDWARE UNVERIFIED</text>',
        f'<rect x="{x(39.4):.1f}" y="{y(188)}" width="650" height="105.6" fill="#dcf3ec"/>',
    ]
    for i in [168, 172, 180, 188, 196, 204, 212]:
        colour = "#62998b" if i in [172, 188] else "#dce5ea"
        data.append(
            f'<path d="M100 {y(i):.1f} h780" stroke="{colour}"/><text x="87" y="{y(i) + 5:.1f}" text-anchor="end">{i}</text>'
        )
    for j in range(7):
        value = 39.4 + 0.25 * j
        pos = x(value)
        data.append(
            f'<path d="M{pos:.1f} 93 V410" stroke="#98acb8" stroke-dasharray="3 4"/><text x="{pos:.1f}" y="434" text-anchor="middle">{value:.2f}</text>'
        )
    data.append(
        '<text x="490" y="474" text-anchor="middle" font-weight="bold">Installed transfer resistance  /  mΩ</text>'
    )
    data.append(
        '<rect x="100" y="57" width="22" height="17" fill="#dcf3ec" stroke="#62998b"/><text x="132" y="71">Acceptance window</text>'
    )
    for key, colour, style, pos in [
        ("C37C", "#a44723", 'stroke-dasharray="7 5"', 365),
        ("C37D", "#00736e", "", 625),
    ]:
        data.append(
            f'<path d="M{pos} 66 h40" stroke="{colour}" stroke-width="3" {style}/><text x="{pos + 52}" y="71">{key} extremes</text>'
        )
        for limit, r in zip(
            report[key + "_same_transfer_trip_mA" if key == "C37C" else key + "_trip_mA"],
            (40.9, 39.4),
            strict=True,
        ):
            coords = []
            for n in range(151):
                m = 39.4 + n / 100
                coords.append(f"{x(m):.1f},{y(limit * r / m):.1f}")
            data.append(
                f'<polyline points="{" ".join(coords)}" stroke="{colour}" fill="none" stroke-width="3" {style}/>'
            )
            side, align = (-10, "end") if r == 39.4 else (10, "start")
            label_x = x(r) - 76 if r == 39.4 else x(r) + 6
            data.append(
                f'<rect x="{label_x:.1f}" y="{y(limit) - 10:.1f}" width="70" height="20" fill="white"/>'
            )
            data.append(
                f'<circle cx="{x(r):.1f}" cy="{y(limit):.1f}" r="4.5" fill="{colour}"/><text x="{x(r) + side:.1f}" y="{y(limit) + 5:.1f}" fill="{colour}" text-anchor="{align}" font-weight="bold">{limit:.2f}</text>'
            )
    return "\n".join(data + ["</g></svg>", ""])


if __name__ == "__main__":
    import c36_dc

    write(PATH, list(extract()))
    (ROOT / "trip.svg").write_text(chart(check(c36_dc.check(h1=True))))
