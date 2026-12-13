"""Map the physical LED driver outputs to one illustrative panel state."""

import csv
from pathlib import Path

BUTTONS = ["scene_1", "isolate_2", "source_input", "pad_1", "quantize", "auto", "hold"]
SEGMENTS = ["abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg"]
METERS = [16, 12]
BPM = 128
BANK = 0


def example(path):
    with Path(path).open() as f:
        rows = list(csv.DictReader(f))
    mapping = {row["Function"]: int(row["Logical_channel"]) for row in rows}
    if len(mapping) != 96 or sorted(mapping.values()) != list(range(96)):
        raise ValueError("Expected all 96 sink channels exactly once")
    values = {k: 0 for k in mapping}
    active = BUTTONS + [f"bank_{BANK}"]
    for digit, n in enumerate(str(BPM)):
        active.extend(f"digit_{digit}_{s}" for s in SEGMENTS[int(n)])
    for kind, count in zip(["input", "output"], METERS):
        active.extend(f"meter_{kind}_{i}" for i in range(count))
    for key in active:
        if key not in values:
            raise ValueError(key)
        values[key] = 1
    # All eight physical sources share these three channels.
    values.update(ring_r=0.01, ring_g=0.56, ring_b=1)
    return values


def check_wiring(rows, panel):
    """Resolve driver-board aliases, then check S06 pads and panel wire endpoints."""
    import json
    from hashlib import sha256

    source = Path(__file__).resolve().parents[1] / "engineering-06"
    payload = (source / "bench.html").read_text().split("const boards=", 1)[1].lstrip()
    board = json.JSONDecoder().raw_decode(payload)[0]["signal"]
    pcb = source / "signal/signal_main.kicad_pcb"
    if board["sha"] != sha256(pcb.read_bytes()).hexdigest():
        raise ValueError("Refresh the S06 pad locator first")
    pins = {(ref, num): net for ref, part in board["parts"].items() for num, net, *_ in part["pins"]}
    ends = {}
    for file in [
        "display-wiring.csv",
        "button_follow_on/wiring.csv",
        "led_follow_on/wiring.csv",
        "ring_follow_on/wiring.csv",
    ]:
        with (panel / file).open() as f:
            for row in csv.DictReader(f):
                ch = row.get("channel", row.get("logical_channel"))
                plug = row.get("main_connector", row.get("connector"))
                pin = row["main_pin"]
                if pins[plug, pin] != row["net"]:
                    raise ValueError((file, plug, pin, row["net"]))
                if not ch:
                    if row["net"] != "D__5V_DIG":
                        raise ValueError(row)
                    continue
                if ch in ends:
                    raise ValueError(f"Duplicate panel channel {ch}")
                if "button" in row:
                    name = row["button"]
                elif "display" in row:
                    name = "digit_" + row["display"][-1] + "_" + row["function"]
                elif "ring_pad" in row:
                    name = "ring_" + row["function"][0]
                else:
                    name = row["function"]
                ends[ch] = (name, plug, pin)
    if len(ends) != 96:
        raise ValueError("Missing LED connections")
    for row in rows:
        ch = row["Logical_channel"]
        driver = "D_U300" + row["IC"][1:]
        header = "D_J300" + row["Header"][1:]
        expected = f"/D_LED/LED_{int(ch):02d}"
        if (
            pins[driver, row["DAP_pin"]] != expected
            or pins[header, row["Pin"]] != expected
            or ends[ch] != (row["Function"], header, row["Pin"])
            or int(row["OUT"]) + 5 != int(row["DAP_pin"])
        ):
            raise ValueError(f"Incorrect LED assignment {ch}")
        row.update(IC=driver, Header=header)
    return rows
