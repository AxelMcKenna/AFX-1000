"""Run the two-resolution copper comparison or check the archived results."""

import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def calculate(folder):
    board = folder / "audio/insert.kicad_pcb"
    results = {"board_sha256": hashlib.sha256(board.read_bytes()).hexdigest()}
    for pitch in (10, 12):
        for net in ("GND", "+5V"):
            data = json.loads(
                subprocess.check_output(
                    ["/usr/bin/python3", ROOT / "c19_mesh.py", board, str(pitch), "/" + net],
                    env={**os.environ, "OPENBLAS_NUM_THREADS": "1"},
                )
            )
            results[f"{net}_{pitch}"] = data
    return results


def check(rerun=False, write=False):
    target = ROOT / "c19/copper-mV.json"
    if rerun:
        data = {model: calculate(ROOT / model) for model in ("c17", "c19")}
        if write:
            target.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        assert data == json.loads(target.read_text())
    data = json.loads(target.read_text())
    summaries = {}
    for model in ("c17", "c19"):
        measurements = data[model]
        assert (
            measurements["board_sha256"]
            == hashlib.sha256((ROOT / model / "audio/insert.kicad_pcb").read_bytes()).hexdigest()
        )
        for pitch in (10, 12):
            ground, supply = [measurements[f"{net}_{pitch}"] for net in ("GND", "+5V")]
            for runs in (ground, supply):
                assert set(runs) == {"K1", "K23", "both"}
                for key, v in runs["both"].items():
                    assert 0 <= v and abs(runs["K1"][key] + runs["K23"][key] - v) < 2e-7
            g, v = ground["both"], supply["both"]
            metrics = dict(
                coil_max=max(v[f"K{i}.1"] for i in (1, 2, 3)),
                reference_feed=v["R500.1"],
                audio_5V_local=v["U28.8"] + g["U28.4"],
                control_5V_local=v["U35.14"] + g["U35.7"],
                audio_connector_ground=g["J_AUD1.5"],
                max_jack_to_connector=max(
                    abs(g[f"J_{side}{n}.2"] - g["J_AUD1.5"]) for side in ("IN", "OUT") for n in (1, 2)
                ),
                max_input_to_output=max(abs(g[f"J_IN{n}.2"] - g[f"J_OUT{n}.2"]) for n in (1, 2)),
            )
            if model == "c19":
                assert metrics["coil_max"] < 6 and metrics["reference_feed"] < 0.1
                assert metrics["max_input_to_output"] < 0.1 and metrics["control_5V_local"] < 3
            summaries[f"{model}_{pitch}"] = {k: round(x, 4) for k, x in metrics.items()}
    return summaries


if __name__ == "__main__":
    print(check(True, True))
