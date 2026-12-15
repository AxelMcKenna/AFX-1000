"""Check the unchanged C35 layout and regenerate the shop list and interactive locator."""

import json
import sys
import tempfile
from pathlib import Path

import pcbnew as k
from c11.inspect_pcb import audit
from c19_assembly import board
from c22_inspect import service
from c36_design import POWER, ROOT, VALUES
from c36_design import pcb as expected_pcb


def radial_fit(fp, boards):
    """Front coordinates in mm. Installation limits require a physical first article."""
    power = boards[1]["parts"]

    def pads(ref, drill, nets):
        part = power[ref]
        assert part["face"] == "F.Cu"
        assert [(p[0], p[-1]) for p in part["pads"]] == list(zip("1234", nets))
        for pad in fp[ref].Pads():
            assert k.ToMM(pad.GetDrillSize()) == (drill, drill)
        return [p[1:3] for p in part["pads"]]

    assert pads("A1", 1, ["BOOST5", "GND", "RAW24"]) == [[80, 18], [80, 20.54], [80, 23.08]]
    assert pads("C7", 0.8, ["BOOST5", "GND"]) == [[85, 17], [85, 19]]
    assert pads("C8", 1, ["MID24", "GND"]) == [[78, 36], [83, 36]]
    plug = pads("J24", 0.75, ["LINE24", "unconnected-(J24-NC-Pad2)", "GND"])
    assert plug == [[89, 42], [89, 40], [89, 38]]
    # JST PH top entry has an asymmetric outline 1.7 mm left, 2.8 right.
    walls = [
        k.ToMM(a.GetStart())[0]
        for a in fp["J24"].GraphicalItems()
        if a.GetLayer() == k.F_Fab
        and hasattr(a, "GetStart")
        and a.GetStart().x == a.GetEnd().x
        and abs(a.GetStart().y - a.GetEnd().y) == 7900000
    ]
    assert sorted(walls) == [87.3, 91.8]
    pads("J4", 0.95, ["STAR5", "GND", "STAR5", "GND"])
    p = boards[2]["parts"]["J4"]
    assert p["face"] == "B.Cu"
    assert [(i[0], i[-1]) for i in p["pads"]] == list(zip("1234", ["VIN5", "GND", "+5V", "GND"]))
    # Maximum sleeved diameters, 0.25 mm can shift toward the neighbour.
    # The two absolute boundaries include hardware and placement tolerances.
    c7_left = 85 - 5.5 / 2 - 0.25
    c8_right = 80.5 + 10.5 / 2 + 0.25
    module_right_limit = 81.5
    harness_left_limit = 86.75
    assert c7_left - module_right_limit >= 0.5 and harness_left_limit - c8_right >= 0.75
    return dict(
        C7_C8_holes_mm=[0.8, 1],
        C7_C8_max_body_mm=[[5.5, 10], [10.5, 14]],
        C7_to_A1_conditional_gap_mm=c7_left - module_right_limit,
        C8_to_PH_nominal_header_mm=round(min(walls) - 80.5 - 5, 2),
        C8_to_J24_conditional_gap_mm=harness_left_limit - c8_right,
        cable_capacitor="P.J4.3 (+) to P.J4.4 (-) after loose harness tests",
    )


def run(out, save, revision="C36", source=ROOT, power=POWER, values=VALUES, expected=expected_pcb):
    data = audit(power / "power", (0, 58), 2, out)
    pcb = k.LoadBoard(str(power / "power.kicad_pcb"))
    fp = {f.GetReference(): f for f in pcb.GetFootprints()}
    data["service_placements"] = service(fp, out, save, source, 100)
    prefix, body = (ROOT.parent / "c35/assembly.html").read_text().split("const boards=")
    boards, n = json.JSONDecoder().raw_decode(body)
    candidate = board(revision.lower() + "/power/power", 94, 58)
    assert (power / "power.kicad_pcb").read_text() == expected()
    for ref, (value, _) in values.items():
        assert fp[ref].GetValue() == value
    assert set(candidate["parts"]) == set(boards[1]["parts"])
    boards[1] = candidate
    data["radial_fit"] = radial_fit(fp, boards)
    for ref, note in {
        "C7": "Ymin LKMB0901V470MF / 35 V. Check clearance to A1 ≥0.5 mm.",
        "C8": "Rubycon 50PX220MEFC10X12.5. Check clearance to mated J24 and wires ≥0.75 mm.",
        "J24": "Leave pin 2 empty. Dress wires away from C8.",
    }.items():
        part = candidate["parts"][ref]
        part["note"] = (part["note"] + " " + note).strip()
    boards[2]["parts"]["J4"]["note"] = (
        "Test loose wires first. Cable capacitor 470 µF 16 V on 3 (+) and 4 (−). Keep leads out of crimps."
    )
    from c11.inspect_pcb import rows

    for row in rows(source / "service.csv"):
        part = boards[1]["parts"][row["ref"]]
        part["mode"] = "Factory"
        if row["process"] != "SMT":
            part["note"] = row["process"] + ". " + part["note"]
    assert sum(p["mode"] == "Owner" for p in boards[1]["parts"].values()) == 7
    prefix = prefix.replace("C35", revision)
    if revision == "C37":
        import c37_design

        assert (source / "audio/insert.kicad_pcb").read_text() == c37_design.insert()
        data["insert"] = audit(source / "audio/insert", (0, 0), 2, out)
        boards[0] = board("c37/audio/insert", 100, 100)
        prefix = prefix.replace("C34 audio", "C37 audio").replace("C37 power", "C37D S2 power")
    page = (
        prefix
        + "const boards="
        + json.dumps(boards, separators=(",", ":")).replace("<", "\\u003c")
        + body[n:]
    )
    if save:
        (source / "assembly.html").write_text(page)
    assert (source / "assembly.html").read_text() == page
    return data


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        save = sys.argv[1:] == ["--save"]
        print(json.dumps(run(Path(tmp if save else sys.argv[1]), save)))
