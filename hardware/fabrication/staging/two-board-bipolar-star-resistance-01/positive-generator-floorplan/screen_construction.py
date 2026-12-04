"""Evaluate native +19 V copper against explicit foil, barrel and stack scenarios."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

import pcbnew


AUDIT = Path(__file__).resolve().parents[1] / "verify_star.py"
SPEC = importlib.util.spec_from_file_location("bipolar_star", AUDIT)
star = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(star)

LEGS = {
    "regulator_to_first_drain": ("PWR_P19_SRC", ("P_U7", "1+2+3+9"), ("E_Q1", "3")),
    "common_source_bridge": star.P19["common"],
    "protected_drain_to_takeoff": star.P19["output"],
}
HISTORICAL_MIXED_FOIL = [80, 80, 80, 35, 35, 80, 80, 80]
HISTORICAL_DIELECTRIC = [.10, .23, .10, .19, .10, .23, .10]
MIXED_CENTROIDS = [
    gap + (top + bottom) / 2000
    for gap, top, bottom in zip(HISTORICAL_DIELECTRIC, HISTORICAL_MIXED_FOIL, HISTORICAL_MIXED_FOIL[1:])
]


def case(foil, wall, *, offsets=None, height=1.6, sheet=.01724, barrel=.01724,
         alpha=.00393, diameter_offset=0.0):
    return dict(
        layer_copper_um=foil,
        wall_um=wall,
        interlayer_mm=offsets if offsets is not None else [height / 7] * 7,
        sheet_rho20_ohm_mm2_per_m=sheet,
        barrel_rho20_ohm_mm2_per_m=barrel,
        alpha_per_C=alpha,
        temperature_C=85,
        barrel_mean_diameter_minus_native_mm=diameter_offset,
    )


CASES = {
    "carrier_reference": case([70] * 8, 25),
    "foil_only_minus_10_percent": case([63] * 8, 25),
    "wall_only_20um": case([70] * 8, 20),
    "combined_63um_20um": case([63] * 8, 20),
    "historic_material_maxima_uniform_70um": case(
        [70] * 8, 25, height=1.7, sheet=.018, barrel=.020, alpha=.0041, diameter_offset=-.025
    ),
    "historic_mixed_80_35_geometry": case(HISTORICAL_MIXED_FOIL, 25, offsets=MIXED_CENTROIDS),
    "conditional_mixed_process_stress": case(
        [70, 70, 70, 31.5, 31.5, 70, 70, 70], 20,
        offsets=[spacing * 1.7 / sum(MIXED_CENTROIDS) for spacing in MIXED_CENTROIDS],
        sheet=.018, barrel=.020, alpha=.0041, diameter_offset=-.045,
    ),
}


def measure(path, output, pitches, selected):
    board = pcbnew.LoadBoard(str(path))
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    report = dict(
        board_sha256=sha, kicad=pcbnew.GetBuildVersion(), layer_order=star.LAYERS,
        manufacturing_envelope_accepted=False, cases=CASES, meshes={}
    )
    if output.exists():
        prior = json.loads(output.read_text())
        if prior["board_sha256"] != sha or prior["cases"] != CASES:
            raise ValueError("The existing report belongs to another board or case definition")
        report["meshes"] = prior["meshes"]
    for name, (net, source, sink) in LEGS.items():
        bounds, copper, barrels, terminals = star.board_geometry(board, net, source, sink)
        for pitch in pitches:
            rows = report["meshes"].setdefault(str(pitch), {}).setdefault(name, {})
            missing = [label for label in selected if label not in rows]
            if not missing:
                continue
            network = star.mesh_network(bounds, copper, barrels, terminals, source, sink, pitch)
            for label in missing:
                item = CASES[label]
                temp_factor = 1 + item["alpha_per_C"] * (item["temperature_C"] - 20)
                resistance = star.solve_construction(
                    network, item["layer_copper_um"],
                    item["sheet_rho20_ohm_mm2_per_m"] * temp_factor,
                    item["barrel_rho20_ohm_mm2_per_m"] * temp_factor,
                    item["wall_um"] / 1000, item["interlayer_mm"],
                    item["barrel_mean_diameter_minus_native_mm"],
                )
                rows[label] = resistance
                report["total_mohm_by_mesh"] = {
                    key: {
                        c: sum(values[leg][c] for leg in LEGS)
                        for c in CASES if all(c in values.get(leg, {}) for leg in LEGS)
                    } for key, values in report["meshes"].items()
                }
                tmp = output.with_name(output.name + ".tmp")
                tmp.write_text(json.dumps(report, indent=2) + "\n")
                tmp.replace(output)
                print(name, pitch, label, round(resistance, 7), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mesh", type=float, nargs="+", default=[.075])
    parser.add_argument("--case", nargs="+", choices=CASES, default=list(CASES))
    args = parser.parse_args()
    measure(args.board, args.output, args.mesh, args.case)
