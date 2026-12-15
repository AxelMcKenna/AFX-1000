"""Plan-view copper comparison for the two C47 insert layouts, in millimetres."""

import json
import sys
from pathlib import Path

import pcbnew as k
from c47_design import REFS, ROOT

BANK = {"GAIN_LOW", "BALLAST_A", "BALLAST_B", "K3_RETURN"}
PRIOR = ROOT / "prior-routing.json"


def extract(board):
    tracks = []
    for t in board.GetTracks():
        net = t.GetNetname().lstrip("/")
        if isinstance(t, k.PCB_VIA) or net not in BANK | {"FB_L", "IN_L"}:
            continue
        x, y = k.ToMM(t.GetStart())
        u, v = k.ToMM(t.GetEnd())
        if min(x, u) > 52 or max(x, u) < 41 or max(y, v) < 32 or min(y, v) > 46:
            continue
        assert t.GetLayer() == (k.B_Cu if net == "IN_L" else k.F_Cu)
        tracks.append([net, x, y, u, v, k.ToMM(t.GetWidth())])
    lands = []
    for ref in REFS:
        for pad in board.FindFootprintByReference(ref).Pads():
            assert pad.GetLayer() == k.F_Cu
            box = pad.GetBoundingBox()
            lands.append([ref + "." + pad.GetNumber(), *k.ToMM(box.GetOrigin()), *k.ToMM(box.GetEnd())])
    return {"tracks": sorted(tracks), "lands": sorted(lands)}


def measure(data):
    # Focus on the two long straight audio runs. Include the half-width of
    # each track when testing overlap. Use full rectangles for rounded lands.
    traces = data["tracks"]
    assert ["IN_L", 60.75, 36.5, 17.0, 36.5, 0.2] in traces
    assert ["FB_L", 50.25, 32.0, 50.25, 42.125, 0.2] in traces
    crossings = []
    beside = 0.0
    for net, x, y, u, v, w in traces:
        if net not in BANK:
            continue
        if x == u and abs(50.25 - x) <= 2:
            beside += max(0, min(42.125, max(y, v)) - max(32, min(y, v)))
        if max(x, u) + w / 2 < 16.9 or min(x, u) - w / 2 > 60.85:
            continue
        if min(y, v) - w / 2 <= 36.6 and max(y, v) + w / 2 >= 36.4:
            assert x == u and min(y, v) < 36.4 and max(y, v) > 36.6
            crossings.append([net, x, w])
    gap = min(max(y - 36.6, 36.4 - v) for _, x, y, u, v in data["lands"] if x < 60.85 and u > 16.9)
    overlaps = [
        ref for ref, x, y, u, v in data["lands"] if x < 60.85 and u > 16.9 and y <= 36.6 and v >= 36.4
    ]
    return dict(
        vertical_beside_FB_L_within_2mm=round(beside, 4),
        lands_over_IN_L=overlaps,
        land_clearance_to_IN_L_mm=round(max(0, gap), 4),
        perpendicular_crossings_over_IN_L_net_x_width_mm=crossings,
    )


def figure(old, new):
    """Overlay selected top copper and the back input, looking through from above."""
    ink, trace, feedback, signal = "#102d40", "#80e2d0", "#ffb951", "#eb83be"
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="810" viewBox="0 0 1080 810">',
        "<title>Relay bank routing relative to the left audio input and feedback</title>",
        '<rect width="1080" height="810" rx="16" fill="#f5f8fa"/>',
        '<g font-family="DejaVu Sans,sans-serif">',
    ]

    def label(x, y, text, size=21, color=ink, weight=400):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}">{text}</text>'
        )

    label(34, 51, "Relay wiring beside the left audio channel", 34, weight=700)
    label(34, 89, "Top view   /   Selected copper on both faces   /   Same scale", 22)
    for i, data in enumerate((old, new)):
        metrics = measure(data)
        left = 34 + 516 * i
        lines.append(f'<rect x="{left}" y="119" width="496" height="510" rx="12" fill="{ink}"/>')
        label(left + 20, 160, ("C47    /    Previous", "C47B    /    Revised")[i], 24, "white", 700)
        lines.append(
            f'<clipPath id="box{i}"><rect x="{left}" y="182" width="496" height="438"/></clipPath><g clip-path="url(#box{i})"><g transform="translate({left} 182) scale(32.2) translate(-39.25 -31.5)">'
        )
        for name, x, y, u, v in data["lands"]:
            lines.append(
                f'<rect x="{x}" y="{y}" width="{u - x:g}" height="{v - y:g}" rx=".12" fill="{trace}"/>'
            )
        for net, x, y, u, v, w in sorted(data["tracks"], key=lambda t: t[0] == "IN_L"):
            color = {"IN_L": signal, "FB_L": feedback}.get(net, trace)
            lines.append(
                f'<path d="M{x} {y} L{u} {v}" fill="none" stroke="{color}" stroke-linecap="round" stroke-width="{w}"/>'
            )
        lines.append("</g></g>")
        label(
            left + 6,
            672,
            f"{metrics['vertical_beside_FB_L_within_2mm']:.2f} mm beside feedback",
            24,
            weight=700,
        )
        label(left + 6, 707, f"{len(metrics['lands_over_IN_L'])} resistor pads over input", 22)
    lines.append(f'<rect x="34" y="739" width="1012" height="52" rx="9" fill="{ink}"/>')
    for x, c, name in [
        (58, trace, "Relay bank · front"),
        (380, feedback, "Feedback · front"),
        (686, signal, "Input · back"),
    ]:
        lines.append(f'<rect x="{x}" y="760" width="31" height="9" rx="3" fill="{c}"/>')
        label(x + 46, 772, name, 20, "white")
    return "\n".join(lines + ["</g></svg>"]) + "\n"


def check(board, save):
    old = json.loads(PRIOR.read_text())
    new = extract(board)
    a, b = measure(old), measure(new)
    assert a["vertical_beside_FB_L_within_2mm"] == 7.3375 and a["lands_over_IN_L"] == ["R541.2", "R544.2"]
    assert b["vertical_beside_FB_L_within_2mm"] == 0 and not b["lands_over_IN_L"]
    assert b["land_clearance_to_IN_L_mm"] >= 0.35
    assert b["perpendicular_crossings_over_IN_L_net_x_width_mm"] == [["GAIN_LOW", 43.5, 0.3]]
    svg = ROOT / "routing.svg"
    image = figure(old, new)
    if save:
        svg.write_text(image)
    assert image == svg.read_text()
    return {"C47": a, "C47B": b}


if __name__ == "__main__":
    # Recreate the comparison fixture from the insert at 249e8faa.
    source = Path(sys.argv[1])
    import hashlib

    assert (
        hashlib.sha256(source.read_bytes()).hexdigest()
        == "1cf084dd9ed56400bcbf8483b3984a96e56ebd171bb4251b996bef4acec38fac"
    )
    PRIOR.write_text(
        json.dumps(extract(k.LoadBoard(str(source))), sort_keys=True, separators=(",", ":")) + "\n"
    )
