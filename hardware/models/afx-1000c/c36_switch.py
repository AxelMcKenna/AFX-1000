"""Check the captured RUN slider on the exported power coupon and left tray."""

import argparse
import itertools
import json
import subprocess
import tempfile
from pathlib import Path

from c20_fit import M, box, clear, mesh, overlap, sweep, tray

BASE = Path(__file__).resolve().parent
KIT = BASE / "c36/mechanical"
PARTS = ("runFrame", "runPaddle", "runKeeper", "runGauge", "powerFit")


def solids(folder):
    frame, paddle, back, gauge, coupon = [mesh(folder / (name + ".stl")) for name in PARTS]
    return (
        frame.translate((0, 0, -2.9)).rotate((-90, 0, 0)),
        paddle.translate((0, 0, -1.5)),
        back.translate((0, 0, 0.7)).rotate((-90, 0, 0)),
        gauge.translate((12, -12.7, -8)).rotate((180, 0, 0)).translate((-63.5, 0, -10.2)),
        coupon.mirror((0, 1, 0)).translate((9 - 63.5, 14, -10.2)),
    )


def insertion(shell, board, boards, s2=False):
    # Check W separately, without plugs, screw heads, flying leads or lid.
    # At entry hold the underside 0.8 above its seats, offset 1.2 toward
    # the case front. Slide back before lowering onto all four posts.
    w = boards[1]
    assert (w["w"], w["h"]) == (94, 58)
    assert {p["face"] for p in w["parts"].values()} == {"F.Cu"}
    parts = w["parts"]
    assert parts["J1"]["value"] == ("USB4125-GF-A-0190" if s2 else "USB4125-GF-A")
    if s2:
        tabs = [(x, y) for pin, x, y, *_ in parts["J1"]["pads"] if pin == "S1"]
        assert sorted(tabs) == list(itertools.product((19.18, 27.82), (2.6, 6.4)))
        # Locate the printed floor beneath each joint. Verify a solid witness
        # just inside the floor, then clear the full gap under the joint.
        for x, y in tabs:
            x += 12 - 63.5
            y += 2.7

            def witness(bottom, top):
                return box(x - 1.2, x + 1.2, y - 1.2, y + 1.2, bottom - 10.2, top - 10.2)

            assert overlap(shell, witness(2.3, 2.4)) > 0.57
            clear(shell, witness(2.401, 6.4), "S2 tab to tray")
    assert (
        min(p[1] for part in boards[2]["parts"].values() if part["face"] == "B.Cu" for p in part["pads"])
        > 145
    )
    fin = box(-2.1, 2.1, 1.8, 4.1, -0.925, 1.525)
    usb = box(-33, -23, 2.45, 10, -2.2, 1.6)
    upper = box(-51.5, 42.5, 2.7, 60.7, -2.2, 13.8)
    # At most 2.5 mm of trimmed joints below W. Bound every header, lead,
    # reservoir, switch pin and shell stake with a 2.4 mm square.
    tails = []
    for ref in ("J3", "J4", "J24", "SW1", "C7", "C8", "A1", "J1"):
        for n, x, y, *_ in parts[ref]["pads"]:
            if ref == "J1" and n != "S1":
                continue
            x += 12 - 63.5
            y += 2.7
            tails.append(box(x - 1.2, x + 1.2, y - 1.2, y + 1.2, -6.3, -3.8))
    assert len(tails) == 26
    for part in [board, fin, usb, upper, *tails]:
        entry = part.translate((0, 1.2, 0.8))
        clear(shell, sweep(entry, (0, 0, 40)), "lower")
        clear(shell, sweep(entry, (0, -1.2, 0)), "slide")
        clear(shell, sweep(part, (0, 0, 0.8)), "seat")
    assert overlap(shell, sweep(fin, (0, 0, 40))) > 10
    # Check plug nose envelope against the rear wall, not the socket.
    clear(shell, box(-36, -20, -5, 2.7, -4.9, 4.1), "USB overmould")
    assert overlap(shell, box(-37, -19, -5, 2.7, -4.9, 4.1)) > 10

    # Two largest adjacent envelopes at the PH3 plug. Bend and plug
    # geometry are acceptance limits for physical measurement.
    def centre(ref):
        pads = parts[ref]["pads"]
        return tuple(round(sum(p[i] for p in pads) / len(pads), 4) for i in (1, 2))

    assert centre("C8") == (80.5, 36) and centre("J24") in {(89, 40), (90, 44)}
    assert centre("J3") == (52, 40.3)
    cap = M.cylinder(16, 5).translate((80.5, 36, 8))
    x, y = centre("J24")
    ph = box(x - 3, x + 3, y - 4.5, y + 4.5, 8, 26)
    gap = round(((x - 3 - 80.5) ** 2 + max(0, y - 4.5 - 36) ** 2) ** 0.5 - 5, 3)
    clear(ph, cap, "plug versus C8")
    assert overlap(ph.translate((-0.8, 0, 0) if x == 89 else (-4, 0, 0)), cap) > 1
    return dict(
        underside_joints=len(tails),
        joint_height_limit_mm=2.5,
        underside_floor_gap_mm=1.5,
        case_forward_offset_mm=1.2,
        seat_lift_mm=0.8,
        plug_to_C8_nominal_gap_mm=gap,
        maximum_plug_and_bend_height_mm=18,
        gap_to_panel_with_2_5mm_tails_mm=0.9,
        USB_overmould_test_mm=[16, 9],
    )


def display_capacitor(base, boards):
    """Room for a dressed P.J4 cable, in assembled case coordinates."""
    panel = boards[2]["parts"]
    rear = {k: p for k, p in panel.items() if p["face"] == "B.Cu"}
    assert set(rear) == {"A1", "J2", "J4", "J5", "J6"}
    # Bound every rear connector and module by an additional 5 mm from the
    # leftmost pad centre. Panel position is (4, 4) in the assembled case.
    left = min(p[1] + 4 for part in rear.values() for p in part["pads"]) - 5
    assert left == 151
    # Include 2 mm displacement on all six faces. Panel solder tails extend
    # up to 2.5 mm into the cavity. W ends at X 106 and A starts at X 222.
    pocket = box(115, 147, 34, 57, 6, 25)
    clear(base, sweep(pocket, (0, 0, 45)), "lower lid with cable")
    clear(box(0, 334, 0, 157, 26.9, 31), pocket, "panel tails")
    clear(box(left, 334, 0, 157, 0, 31), pocket, "panel rear components")
    clear(box(12, 106, 2.7, 60.7, 2.4, 26), pocket, "W")
    assert overlap(base, pocket.translate((0, 0, -5))) > 100
    assert overlap(box(0, 334, 0, 157, 26.9, 31), pocket.translate((0, 0, 3))) > 100
    return dict(
        P_J4_bundle_xyz_limits_mm=[[117, 145], [36, 55], [8, 23]],
        extra_motion_allowance_mm=2,
        remaining_panel_tail_gap_mm=1.9,
        exclusions="Flexible leads, splices and ties require physical fit and strain checks.",
    )


def check(folder, s2=False, *, model=None, kit=KIT):
    frame, slider, keeper, gauge, coupon = solids(kit)
    base = tray(folder / "baseL.stl")
    shell = base.translate((-63.5, 0, -10.2))
    # Translation of the actual PCB pad map into local frame coordinates.
    model = model or (BASE / "c37" if s2 else KIT.parent)
    boards = json.JSONDecoder().raw_decode((model / "assembly.html").read_text().split("const boards=")[1])[0]
    switch = boards[1]["parts"]["SW1"]
    assert switch["value"] == "JS202011AQN"
    assert [p[-1] for p in switch["pads"][:3]] == ["PROTECTED", "RUN", "GND"]
    for pin, x, y, *_ in switch["pads"]:
        x += 12 - 63.5
        y += 2.7
        lead = box(x - 0.30, x + 0.30, y - 0.175, y + 0.175, -5.3, -2.21)
        clear(gauge, lead, pin)
        clear(coupon, lead, pin)
        assert overlap(gauge, lead.translate((0.6, 0, 0))) > 0.05
    clear(gauge, coupon, "printed supports")
    # Pilot and clearance hole. Nominal M3 shank with no thread relief in gauge.
    screw = M.cylinder(5.9, 1.5).translate((16 - 63.5, 6.7, 2 - 10.2))
    clear(gauge, screw, "gauge hole")
    assert overlap(gauge, screw.translate((0.4, 0, 0))) > 0.1
    clear(frame, keeper, "retainer")
    assert overlap(frame, keeper.rotate((0, 180, 0))) > 5
    assert overlap(frame, keeper.translate((0.5, 0, 0))) > 1
    # Check the continuous service stroke against actual STLs. Sweeping the
    # convex hull alone would fill in shoulders and cause false collisions.
    for x0, x1, y0, y1 in [(-2, 2, -5.8, -1.2), (-6, 6, -1.2, 0.5), (-2.6, 2.6, 0.5, 3.35)]:
        swept = box(x0 - 1.65, x1 + 1.65, y0 - 0.15, y1 + 0.15, -1.75, 2.55)
        clear(frame, swept, "frame travel")
        clear(keeper, swept, "keeper travel")
        for x, z in itertools.product((-0.2, 0.2), repeat=2):
            clear(keeper.translate((x, 0, z)), swept, "key clearance")
        clear(gauge, swept, "gauge travel")
    # Test the walls at both stroke limits, including inserting the assembly
    # from outside. The rear of the fork can pass the inner wall.
    structure = frame + keeper
    # Separate shoulder, plug and fork envelopes preserve the locating rebate.
    for wall in (coupon, shell):
        for item in (
            box(-11, 11, -2.9, 0, -7, 7),
            box(-8.7, 8.7, 0, 2.1, -5.2, 5.2),
            box(-4.25, 4.25, 0, 3.5, -1.75, 2.55),
        ):
            clear(wall, sweep(item, (0, -10, 0)), "exterior insertion")
        assert overlap(wall, structure.translate((0.7, 0, 0))) > 1
    # Drive fork must still straddle the actuator after approaching from
    # either side. Use the actual printed slot and an enlarged fin envelope.
    # Delta x includes throw and registration error, delta y includes float.
    body = box(-4.6, 4.6, 3.80, 8.3, -2.2, 1.55)
    board = box(-51.5, 42.5, 2.7, 60.7, -3.8, -2.2)
    tests = 0
    for side, dx, dy, dz, width in itertools.product(
        (-1, 1), (-0.25, 0.25), (-0.15, 0.15), (-0.25, 0.25), (1.45, 1.55)
    ):
        x = side + dx
        # 0.01 mm free play before the theoretical driving face meets the fin.
        stop = x + side * ((2 - width) / 2 - 0.01)
        assert abs(stop) < 1.65
        paddle = slider.translate((stop, dy, dz))
        fin = box(x - width / 2, x + width / 2, 1.8, 4.05, -0.925, 1.525)
        clear(paddle, fin, "slot")
        clear(paddle, body, "body")
        clear(paddle, board, "laminate")
        clear(paddle, structure, "guide")
        # Deliberate overtravel, pull-out, push-through, and side stop.
        contact = box(x - width / 2, x + width / 2, 2.3, 3.8, -0.35, 0.95)
        assert overlap(paddle.translate((side * 0.06, 0, 0)), contact) > 0.04
        for direction in (-1, 1):
            assert overlap(paddle.translate((0, direction * 0.6, 0)), structure) > 1
        assert overlap(slider.translate((side * 2.2, 0, 0)), frame) > 1
        tests += 1
    # A vertical drop of the board with the cartridge in place is obstructed.
    assert overlap(board.translate((0, 0, 3)), slider) > 1
    masses = {name: round(mesh(kit / (name + ".stl")).volume() * 0.00124, 3) for name in PARTS}
    return dict(
        status="Unpowered trial only",
        insertion=insertion(shell, board, boards, s2),
        cable_fit=display_capacitor(base, boards),
        cases=tests,
        solid_PLA_g=masses,
        full_kit_g=round(sum(masses.values()), 2),
        verified_half_travel_mm=1.65,
        max_required_half_travel_mm=1.525,
        nominal_thumb_projection_mm=2.9,
        trial="powerFit with runGauge, one loose JS202011AQN and one M3 x 6",
        remove_before_board_service=True,
    )


def render(folder):
    for name in (*PARTS, "baseL"):
        source = KIT / "switch.scad" if name.startswith("run") else BASE / "c12/mechanical/chassis.scad"
        out = folder / (name + ".stl")
        subprocess.run(
            ["openscad", "-o", out, "-D", f'part="{name}"', source], check=True, capture_output=True
        )
        if name in PARTS:
            a, b = mesh(out), mesh(KIT / out.name)
            # Ignore triangle order and tessellation diagonals.
            assert (a - b).volume() + (b - a).volume() < 0.001, name


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", action="store_true")
    p.add_argument(
        "--s2", action="store_true", help="Use the C37C S2 pad map and check all four USB stake clearances"
    )
    a = p.parse_args()
    if not __debug__:
        raise RuntimeError("Enable assertions for the mechanical audit")
    with tempfile.TemporaryDirectory() as d:
        render(Path(d))
        report = check(Path(d), a.s2)
        path = KIT / "fit.json"
        if a.s2:
            assert report == json.loads(path.read_text())
            path = BASE / "c37/fit.json"
            report["S2"] = dict(
                part="USB4125-GF-A-0190",
                ground_tabs=4,
                underside_to_floor_mm=4.0,
                nominal_stake_projection_mm=0.30,
                maximum_finished_joint_height_mm=2.5,
                minimum_modelled_gap_mm=1.5,
                conditions="Nominal PCB and tray. Confirm stake tolerance, solder fillets, cable engagement and retention on hardware.",
            )
        if a.save:
            path.write_text(json.dumps(report, indent=2) + "\n")
        assert json.loads(path.read_text()) == report
        print(report)
