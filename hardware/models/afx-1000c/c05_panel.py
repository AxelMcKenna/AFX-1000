"""Turn the logical front-panel nets into point-to-point terminations and junctions."""

import json
import re
from collections import Counter, defaultdict

from panel import CAD
from procurement import read, signal_parts, write


def normal(net):
    return re.sub(r"^/(D_LED|D_CONTROLS|D_PROCESSOR)/", r"\1__", net)


def make_loom():
    data = json.loads((CAD / "panel_electrical/assembly-manifest.json").read_text())
    signal = signal_parts()
    pins = {(r, p[0]): p for r, c in signal.items() for p in c["pins"] if p[0]}
    ends = {(c["ref"], p["number"]): p["net"] for c in data["components"] for p in c["pins"]}
    installed = {inst["instance"]: inst for inst in data["passive_board_instances"]}
    targets = defaultdict(list)
    visited = set()

    def connect(source, pin, loc, ref, terminal):
        pin = str(pin)
        terminal = str(terminal)
        net = normal(pins[source, pin][1])
        assert net == ends[ref, terminal], (ref, terminal, net)
        assert (ref, terminal) not in visited
        visited.add((ref, terminal))
        targets[source, pin].append((loc, ref, terminal))

    # The old logical assembly groups every +5 V branch under pin 25.
    # Use BOTH existing supply contacts. Keep both common pins of a display
    # on the same junction to avoid bridging separate looms.
    anodes = defaultdict(lambda: defaultdict(list))
    for row in data["connections"]:
        source, pin, loc, pad = (row[k] for k in ("main_reference", "main_pin", "instance", "pad"))
        assert pins[source, pin][1] == row["main_net"]
        if loc.startswith("DIGIT"):
            ref = "DS" + str(int(loc[5:]) + 1)
            terminal = pad
        else:
            local, terminal = pad.split(".")
            ref = installed[loc]["ref_map"][local]
        if row["main_net"] == "D__5V_DIG":
            anodes[source][loc].append((loc, ref, terminal))
        else:
            connect(source, pin, loc, ref, terminal)
    for source, branches in anodes.items():
        assert all(pins[source, n][1] == "D__5V_DIG" for n in ("25", "26"))
        for branch in sorted(branches.values(), key=lambda b: (-len(b), b[0][0])):
            n = min(("25", "26"), key=lambda pin: len(targets[source, pin]))
            for end in branch:
                connect(source, n, *end)

    # Keep the original 2x8 switch connector pin assignments.
    for source in ("D_J2001", "D_J2002", "D_J2003"):
        for p in signal[source]["pins"]:
            net = normal(p[1])
            if "CONTROL_" not in net:
                continue
            index = int(net.split("_")[-1])
            if index >= 29:
                continue  # settings and release already mapped
            switch = f"SW{900 + index}"
            assert ends[switch, "1"] == ends[switch, "2"] and ends[switch, "3"] == ends[switch, "4"]
            connect(source, p[0], switch, switch, 1)
            ground = 1 if source == "D_J2003" else 15 + (int(p[0]) - 1) // 7
            connect(source, ground, switch, switch, 3)
    for i in range(10):
        ref = f"RV{i + 1}"
        for pin in (1, 2, 3):
            connect(f"D_J{1020 + i}", pin, ref, ref, pin)

    expected = {
        (r, p[0])
        for r, c in signal.items()
        if r in {b["reference"] for b in data["main_boundary"]}
        for p in c["pins"]
    }
    assert set(targets) == expected and len(targets) == 171
    rows = []
    for (source, pin), group in sorted(targets.items(), key=lambda item: (item[0][0], int(item[0][1]))):
        net, x, y = pins[source, pin][1:4]
        assert len(group) == 1 or net in ("D__5V_DIG", "LINK_AGND")
        splice = f"S-{source}-{pin}" if len(group) > 1 else ""
        for loc, ref, terminal in group:
            rows.append(
                dict(
                    header=source,
                    pin=pin,
                    x_mm=x,
                    y_mm=y,
                    net=net,
                    junction=splice,
                    installed_at=loc,
                    destination=ref,
                    terminal=terminal,
                )
            )
    expected = {(c["installed_ref"], c["pin"], c["net"]) for c in read("panels/lot-channels.csv")}
    assert {
        (c["destination"], c["terminal"], normal(c["net"])) for c in rows if c["net"].startswith("/D_LED/")
    } == expected
    assert len(expected) == 96
    assert sum("CONTROL_" in row["net"] for row in rows) == 32
    assert len(rows) == 227
    write("c05/loom.csv", rows)
    counts = Counter(row["junction"] for row in rows if row["junction"])
    write(
        "c05/junctions.csv",
        [
            dict(junction=j, feed_count=1, branches=n, net=next(r["net"] for r in rows if r["junction"] == j))
            for j, n in sorted(counts.items())
        ],
    )
    return dict(
        pins=len(targets),
        destinations=len(rows),
        junctions=len(counts),
        led_channels=96,
        controls=32,
        potentiometers=10,
    )


if __name__ == "__main__":
    print(make_loom())
