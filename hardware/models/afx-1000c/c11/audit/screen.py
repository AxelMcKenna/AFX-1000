"""C11 pre-fabrication inspection. KiCad 9 system Python. Writes evidence, never updates boards."""

import ast
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

import pcbnew as k

HERE = Path(__file__).resolve().parent
MODEL = HERE.parents[1]
BOARDS = {"P": "c10/controller/panel", "A": "c08/audio/insert", "W": "c11/power/power"}


def mm(x):
    return k.ToMM(x)


def distance(a, b):
    return math.dist(mm(a.GetPosition()), mm(b.GetPosition()))


def hole_clearance(fp, lines):
    """Minimum plated hole to unrelated track, excluding zones. Use actual slot axes."""

    def point(x, y, u, v, X, Y):
        dx, dy = X - u, Y - v
        t = max(0, min(1, ((x - u) * dx + (y - v) * dy) / (dx * dx + dy * dy or 1)))
        return math.hypot(x - u - t * dx, y - v - t * dy)

    assert not any(isinstance(t, k.PCB_ARC) for t in lines)
    traces = [(*mm(t.GetStart()), *mm(t.GetEnd()), mm(t.GetWidth()) / 2, t.GetNetCode()) for t in lines]
    best = (math.inf, "")
    for ref, f in fp.items():
        for p in f.Pads():
            if p.GetAttribute() != k.PAD_ATTRIB_PTH:
                continue
            x, y = mm(p.GetPosition())
            w, h = mm(p.GetDrillSize())
            radius = min(w, h) / 2
            theta = math.radians(p.GetOrientationDegrees())
            a, b = (w / 2 - radius), (h / 2 - radius)
            rx = a * math.cos(theta) + b * math.sin(theta)
            ry = b * math.cos(theta) - a * math.sin(theta)
            hole = x - rx, y - ry, x + rx, y + ry
            code = p.GetNetCode()
            for u, v, X, Y, r, n in traces:
                if (
                    n == code
                    or x + abs(rx) + radius + r + best[0] < min(u, X)
                    or x - abs(rx) - radius - r - best[0] > max(u, X)
                ):
                    continue
                if y + abs(ry) + radius + r + best[0] < min(v, Y) or y - abs(ry) - radius - r - best[0] > max(
                    v, Y
                ):
                    continue
                # Baseline DRC excludes crossings. Nonintersecting segments attain their minimum at an endpoint.
                d = min(
                    point(*hole[:2], u, v, X, Y),
                    point(*hole[2:], u, v, X, Y),
                    point(u, v, *hole),
                    point(X, Y, *hole),
                )
                best = min(best, (d - radius - r, ref + "." + p.GetNumber()))
    return round(best[0], 5), best[1]


def inspect(name, base, out):
    src = MODEL / (base + ".kicad_pcb")
    b = k.LoadBoard(str(src))
    fp = {f.GetReference(): f for f in b.GetFootprints()}
    tracks = list(b.GetTracks())
    vias = [t for t in tracks if isinstance(t, k.PCB_VIA)]
    lines = [t for t in tracks if not isinstance(t, k.PCB_VIA)]
    qty = len([f for f in fp if not f.startswith("H")])
    pth = []
    slots = []
    narrow = []
    for ref, f in sorted(fp.items()):
        for p in f.Pads():
            x, y = mm(p.GetSize())
            dx, dy = mm(p.GetDrillSize())
            if p.GetAttribute() == k.PAD_ATTRIB_SMD and p.GetNumber() and min(x, y) < 0.25:
                narrow.append(ref)
            if not dx:
                continue
            plated = p.GetAttribute() == k.PAD_ATTRIB_PTH
            if plated:
                pth.append((min(x - dx, y - dy) / 2, ref))
            if dx != dy:
                ratio = max(dx, dy) / min(dx, dy)
                finding = (
                    "review L/W"
                    if plated and ratio < 2
                    else "width"
                    if not plated and min(dx, dy) < 1
                    else "ok"
                )
                slots.append(
                    [name, ref, p.GetNumber(), *mm(p.GetPosition()), plated, dx, dy, round(ratio, 3), finding]
                )
    out.extend(slots)
    info = dict(
        sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
        pth_to_other_track_mm=hole_clearance(fp, lines),
        placements=qty,
        thickness_mm=mm(b.GetDesignSettings().GetBoardThickness()),
        min_track_mm=mm(min(t.GetWidth() for t in lines)),
        via_count=len(vias),
        min_via_drill_mm=min(mm(t.GetDrillValue()) for t in vias),
        min_via_ring_mm=round(min(mm(t.GetWidth() - t.GetDrillValue()) / 2 for t in vias), 5),
        min_pth_ring_mm=round(min(pth)[0], 4),
        pth_witness=min(pth)[1],
        slots=len(slots),
        slots_for_review=sum(r[-1] != "ok" for r in slots),
        smd_pads_narrower_than_025_mm=len(narrow),
        parts_with_narrow_pads=sorted(set(narrow)),
    )

    def pad(ref, n):
        return fp[ref].FindPadByNumber(str(n))

    def net(ref, n):
        return pad(ref, n).GetNetname().lstrip("/")

    if name == "P":
        connections = [net("S33", n) for n in range(1, 5)]
        assert (
            connections[:2] == ["GND", "K30"]
            and connections[3] == "K31"
            and connections[2].startswith("unconnected")
        )
        assert [net("U5", n) for n in (12, 11)] == ["K30", "K31"]
        assert all(net("U14", n) == s for n, s in [(3, "K30"), (4, "K31"), (6, "+3V3"), (5, "+3V3")])

        # Shouhan drawing, page 4. Both inputs have pull-ups.
        def read(pins):
            return [
                tuple(
                    int("GND" not in [pins[1], pins[x]] or bit not in [pins[1], pins[x]])
                    for bit in ["K30", "K31"]
                )
                for x in [0, 2, 3]
            ]

        info["selector_high_levels"] = {
            "routed": read(connections),
            "pin_1_2_swap": read(["K30", "GND", None, "K31"]),
        }
        assert len(set(read(connections))) == 2
        assert net("U15", 21) == "GND"
        info["u15_center_pad_mm"] = mm(pad("U15", 21).GetSize())
        info["u15_unexpected_paste_apertures"] = sum(
            not p.GetNumber() and p.IsOnLayer(k.F_Paste) for p in fp["U15"].Pads()
        )
        assert info["u15_unexpected_paste_apertures"] == 4
        info["driver_to_cap_straight_mm"] = {
            ref: round(distance(pad("U1", n), pad(ref, 1)), 3) for n, ref in [(32, "C3"), (39, "C4")]
        }
        assert all(net("A1", n) == s for n, s in [(10, "Q0"), (15, "D14"), (39, "VIN5"), (40, "GND")])
        # The tube limits come from chassis.scad. The empty lid only allows 7.6 mm over the PCB.
        assert all(mm(fp["DS" + str(i)].GetPosition())[1] == 25 for i in (1, 2, 3))
        info["display_side_gap_at_max_body_mm"] = [
            round((hole - body - 0.25) / 2, 4) for hole, body in [(13.2, 12.6), (19.5, 19)]
        ]
        info["actual_seed_center_x_mm"] = sum(mm(pad("A1", n).GetPosition())[0] for n in (1, 40)) / 2
        info["bay_to_service_offset_x_mm"] = round(info["actual_seed_center_x_mm"] - 162, 3)
    if name == "A":
        info["relay_holes_mm"] = [mm(p.GetDrillSize().x) for p in fp["K1"].Pads()]
    if name == "W":
        assert fp["F1"].GetValue().startswith("0467")
        span = distance(pad("F1", 1), pad("F1", 2))
        gap = span - mm(pad("F1", 1).GetSize())[0]
        info["fuse"] = {
            "pad_gap_mm": round(gap, 3),
            "nominal_overlap_each_end_mm": round((1.6 - gap) / 2, 4),
            "min_length_overlap_each_end_mm": round((1.6 - 0.102 - gap) / 2, 4),
        }
        info["rail_trace_inventory"] = {}
        for n in ["USB5", "FUSED", "PROTECTED", "STAR5", "BOOST5", "RAW24", "MID24", "LINE24"]:
            seg = [t for t in lines if t.GetNetname() == "/" + n]
            info["rail_trace_inventory"][n] = dict(
                length_mm=round(sum(mm(t.GetLength()) for t in seg), 2),
                min_width_mm=min(mm(t.GetWidth()) for t in seg),
            )
        assert [net("J24", n) for n in (1, 3)] == ["LINE24", "GND"]
    return info


def fit(boards):
    """Envelope check using installed datums. Bounding boxes include rear leads but not cable routes."""
    loc = {}
    for line in (MODEL / "c10/mechanical/locations.scad").read_text().splitlines():
        if "=" in line:
            key, value = line.strip(";").split("=", 1)
            loc[key] = ast.literal_eval(value)
    fp = {name: {f.GetReference(): f for f in board.GetFootprints()} for name, board in boards.items()}

    def xy(board, ref, num):
        x, y = mm(fp[board][ref].FindPadByNumber(str(num)).GetPosition())
        a, b = {"W": (12, 2.7), "A": (222, 33), "P": (0, 0)}[board]
        return x + a, y + b

    def center(board, ref, n=2):
        x, y = xy(board, ref, 1)
        u, v = xy(board, ref, n)
        return (x + u) / 2, (y + v) / 2

    # Limits based on panel top at 31, underside at 29.4 and lower board tops at 8 mm.
    # For opposed solids measure the separating plane with the largest gap on any axis.
    lower = []
    upper = []

    def rect(name, xy, w, h, z0, z1):
        return name, (*xy, (z0 + z1) / 2), (w / 2, h / 2, (z1 - z0) / 2)

    def gap(a, b):
        return max(abs(x - y) - r - s for x, y, r, s in zip(a[1], b[1], a[2], b[2]))

    def closest(pairs):
        return min((round(gap(a, b), 4), a[0], b[0]) for a, b in pairs)

    for ref, obj in fp["A"].items():
        value = obj.GetValue()
        if ref.startswith("C") and "uF" in value and obj.FindPadByNumber("1").GetDrillSize().x:
            d = 5 if value.startswith("10uF") else 6.3
            lower.append(rect("A." + ref, center("A", ref), d, d, 8, 20))
        if ref.startswith("K"):
            if ref == "K1":
                lower.append(rect("A.K1", center("A", ref, 9), 10.1, 20.5, 8, 19.5))
            else:
                lower.append(rect("A." + ref, center("A", ref, 5), 6.7, 10.2, 8, 13.4))
    for ref, d, h in [("C8", 10, 16), ("C7", 5, 12)]:
        lower.append(rect("W." + ref, center("W", ref), d, d, 8, 8 + h))
    lower.append(rect("W.A1", (86.25, 23.25), 13.5, 8.5, 10.5, 14.5))
    for ref, n, w, h in [("J3", 2, 8, 7), ("J4", 4, 14, 7), ("J24", 3, 7, 10)]:
        lower.append(rect("W." + ref, center("W", ref, n), w, h, 8, 26))
    for n in [2, 4, 5, 6]:
        ref = "J" + str(n)
        w, h = 2.5 * (n - 1) + 6, 8
        if n > 4:
            w, h = h, w
        upper.append(rect("P." + ref, center("P", ref, n), w, h, 11.4, 29.4))
    upper.append(rect("P.Seed", center("P", "A1", 21), 18, 51, 15, 29.4))
    for ref, obj in fp["P"].items():
        if not ref.startswith(("P", "DS", "S3")):
            continue
        for p in obj.Pads():
            if p.GetDrillSize().x and p.GetNumber():
                upper.append(rect("P." + ref + "." + p.GetNumber(), mm(p.GetPosition()), 2, 2, 25.4, 29.4))

    def clearance(a, b, r):
        return min(math.dist(x, y) for x in a for y in b) - r

    mount = loc["mounts"]
    sweep = []
    for i in range(401):
        theta = math.radians(loc["leverLimit"] * (i / 200 - 1))
        end = (292 + 25.5 * math.cos(theta), 78 + 25.5 * math.sin(theta))
        for j, p in enumerate(loc["keys"]):
            u = max(0, min(1, ((p[0] - 292) * math.cos(theta) + (p[1] - 78) * math.sin(theta)) / 25.5))
            sweep.append(math.dist(p, (292 + u * (end[0] - 292), 78 + u * (end[1] - 78))) - 8 - 4.5)
    return dict(
        opposing_solids_min_gap_mm=closest((a, b) for a in lower for b in upper),
        installed_base_bodies=len(lower),
        lid_bodies_and_tails=len(upper),
        key_flange_to_LED_tube_mm=round(clearance(loc["keys"], loc["leds"], 5.7 + 1.975), 4),
        key_flange_to_boss_mm=round(clearance(loc["keys"], mount, 5.7 + 3.3), 4),
        lever_to_button_conservative_mm=round(min(sweep), 4),
        lid_above_power_cap_mm=5.4,
        keeper_to_roof_mm=round(38.6 - 34.3 - 4.1, 4),
        knob_to_lid_nominal_mm=1,
        minimum_nominal_slide_end_gap_mm=min(
            round((a[0] - w - travel) / 2, 4)
            for a, w, travel in zip(loc["slots"], [4, 4, 3.65, 4], [2, 2, 2, 4])
        ),
    )


def electrical():
    # Nominal model plus one adverse corner. No SPICE models for semiconductor protection.
    volts = 4.75
    a24 = 23.04 - 0.60 - 10.1 * (0.04 + 24.96 / 9900)

    def release(top, bottom):
        return 0.405 * 1.02 * 1.03 * (1 + top * 1.001 / (bottom * 0.999)) + 25e-9 * top * 1.001

    lower = 1 / (1 / (4700 * 0.999) + 1 / (250000 * 0.999))
    mid = a24 * lower / (4700 * 1.001 + lower) - 0.005
    vref = volts * 9990 / (9100 * 1.001 + 9990) - 1.725e-6 * 4800
    # Worst slow release of CLEAR_N, static input leakage allowance from HC132 data.
    r = 1.01 * 470e3
    floor = 0.18 + 1e-6 * (r + 2222)
    t = r * 1.1e-6 * math.log((volts - floor) / (0.20 * volts - floor))
    return dict(
        a24_screen_V=a24,
        u26_release_margin_V=volts - release(100000, 10000),
        u32_release_margin_V=vref - 2.33 * 1.015 * 1.025,
        u33_release_margin_at_mid_V=mid - release(240000, 10000),
        u2_direct_short_initial_W=5.1 * 0.565,
        continuous_fault_screen_s=t + 0.011,
        u2_normal_loss_W=0.16906**2 * 0.135,
        branch_energy_at_5V1_565mA_for_screen_J=5.1 * 0.565 * (t + 0.011),
        r7_line_short_peak_W=24.96**2 / 9.9,
        c8_stored_J=0.5 * 264e-6 * 24.96**2,
        c54_stored_J=0.5 * 56.4e-6 * 24.96**2,
        nominal_main_fault_ratio=3 / 2.5,
        nominal_drop_limit_ohm=(5.1 - 4.75) / 1.66906,
    )


def main(dest):
    dest.mkdir(exist_ok=True, parents=True)
    slots = []
    result = {name: inspect(name, path, slots) for name, path in BOARDS.items()}
    result["electrical_screen"] = {k: round(v, 6) for k, v in electrical().items()}
    result["mechanical"] = fit({n: k.LoadBoard(str(MODEL / (p + ".kicad_pcb"))) for n, p in BOARDS.items()})
    with (dest / "slots.csv").open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("board ref pad x_mm y_mm plated drill_x_mm drill_y_mm ratio screen".split())
        writer.writerows(slots)
    (dest / "screen.json").write_text(json.dumps(result, indent=2) + "\n")
    print("C11 snapshot recorded. Fabrication HOLD. See README.md for limitations.")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
