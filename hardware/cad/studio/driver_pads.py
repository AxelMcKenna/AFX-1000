"""Illustrate the mechanical review of the four S06 LED driver pads."""

import json
import math
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "engineering-06"


def drawing():
    signal = SOURCE / "signal"
    lands = json.loads((signal / "lands.json").read_text())
    plot = json.loads((signal / "openings.json").read_text())
    payload = (SOURCE / "bench.html").read_text().split("const boards=", 1)[1].lstrip()
    board = json.JSONDecoder().raw_decode(payload)[0]["signal"]
    digest = sha256((signal / "signal_main.kicad_pcb").read_bytes()).hexdigest()
    if not digest == board["sha"] == plot["board_sha256"] == lands["sha256"]:
        raise ValueError("The locator, drill report and aperture plots must match S06")

    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 590" width="1120" height="590">',
        "<title>S06 LED drivers, top view of pad 33 with mask, paste and through drills</title>",
        '<rect width="1120" height="590" fill="#0d161e"/>',
        '<g fill="#eff7ff" font-family="DejaVu Sans, sans-serif">',
        '<text x="32" y="49" font-size="26" font-weight="bold">LED drivers · Thermal pads</text>',
        '<text x="1088" y="46" font-size="16" text-anchor="end" fill="#8ddace">S06  /  FRONT  /  mm</text>',
    ]
    colors = ["#447873", "#ddad67", "#ecf5fe", "#05090f"]
    for x, label, color in zip(
        [32, 297, 575, 835], ["Ground copper", "Mask opening", "Paste openings", "Ø 0.30 drill"], colors
    ):
        out.append(
            f'<rect x="{x}" y="81" width="16" height="16" fill="{color}" stroke="#b4d1dd"/>'
            f'<text x="{x + 28}" y="95" font-size="17">{label}</text>'
        )
    minimum = []
    drills = set()
    for index in range(4):
        ref = f"D_U300{index + 1}"
        part = board["parts"][ref]
        ox, oy = part["origin"]
        x = 152 + index * 272
        out.append(
            f'<rect x="{x - 120}" y="125" width="240" height="410" rx="8" fill="#192733"/>'
            f'<text x="{x}" y="160" text-anchor="middle" font-size="20" font-weight="bold">{ref}</text>'
            f'<g transform="translate({x} 325) scale(25)">'
        )
        pins = part["pins"]
        # This S06 footprint uses a separate mask opening and four unnumbered paste windows.
        (copper,) = [p for p in pins if p[0] == "33" and p[1] == "LINK_AGND"]
        (mask,) = [p for p in pins if not p[0] and p[4:6] == [3.04, 3.74]]
        paste = [p for p in pins if not p[0] and p[4:6] == [1.3, 1.6]]
        assert len(paste) == 4 and mask[2:4] == copper[2:4] == [ox, oy]
        leads = [p for p in pins if p[0] and p[0] != "33"]
        assert len(leads) == 32
        for pad in [copper, mask, *paste, *leads]:
            _, _, cx, cy, w, h, angle = pad
            assert not angle
            color = colors[0 if pad == copper else 1 if pad == mask else 2]
            out.append(
                f'<rect x="{cx - ox - w / 2:.3f}" y="{cy - oy - h / 2:.3f}" width="{w}" height="{h}" fill="{color}"/>'
            )
        gaps = []
        for via in lands["contacts"]:
            if not any(p["ref"] == ref and p["pin"] == "33" for p in via["lands"]):
                continue
            assert via["net"] == "LINK_AGND" and via["drill_mm"] == 0.3
            vx, vy = via["xy_mm"]
            dx, dy = vx - ox, vy - oy
            drills.add(via["via_uuid"])
            gaps.append(
                min(
                    math.hypot(max(abs(vx - cx) - w / 2, 0), max(abs(vy - cy) - h / 2, 0))
                    - via["drill_mm"] / 2
                    for _, _, cx, cy, w, h, _ in [mask, *leads]
                )
            )
            out.append(
                f'<circle cx="{dx:.3f}" cy="{dy:.3f}" r=".15" fill="{colors[3]}">'
                f"<title>Drill center ({vx}, {vy}) mm</title></circle>"
            )
        minimum.append(min(gaps))
        out.append(
            f'</g><text x="{x}" y="492" font-size="17" text-anchor="middle">{len(gaps)} drills</text>'
            f'<text x="{x}" y="518" font-size="15" text-anchor="middle" fill="#91e8db">Min. gap {min(gaps):.3f} mm</text>'
        )
    assert len(drills) == 21
    assert min(minimum) > 0 and math.isclose(
        min(minimum),
        plot["plotted_layer_check"]["F.Mask"]["minimum_gap_on_land_review_vias_mm"],
        abs_tol=1e-6,
    )
    out.append(
        '<text x="32" y="570" font-size="16" fill="#c1d1dd">Gap from drill edge to the nearest mask opening on each driver. Nominal geometry before registration tolerances.</text></g></svg>'
    )
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (HERE / "driver-pads.svg").write_text(drawing())
