"""A4 current paths and one calculated scan, using the C48B reference case."""

import csv

import numpy as np
from c47_plug_card import AMBER, BLUE, GREEN, GREY, INK, PALE, sheet
from c48_power import ROOT, copper, patterns, transfer


def drawing():
    s, text, line, rect, _ = sheet("AFX-1000C C48B • Display current paths")
    text(12, 14, "AFX–1000C    /    C48B     •     POWER REVIEW", 3.5, BLUE, True)
    text(198, 14, "MODEL ONLY", 3.5, AMBER, True, "end")
    text(12, 26, "Where the display pulses go", 7, INK, True)
    text(12, 34, "Same 470 µF capacitor, same 170 mm leads. Only the new layout belongs on C48B.", 3.6)
    rect(12, 41, 186, 29, PALE)
    for y, label, colour, order in [
        (51, "Earlier", AMBER, ["Cable", "470 µF tap", "J4", "LED driver"]),
        (64, "C48B", GREEN, ["Cable", "J4", "P.C26 tap", "LED driver"]),
    ]:
        text(17, y, label, 3.7, colour, True)
        line([(45, y - 1.5), (190, y - 1.5)], colour, 0.6)
        for i, part in enumerate(order):
            x = 60 + 38 * i
            rect(x - 14, y - 6, 28, 9, "white", colour)
            text(x, y - 0.3, part, 3.15, colour, True, "middle")
    frames, currents = patterns()
    (j,) = [i for i, r in enumerate(frames) if r["controls"] == "basic" and r["selection"] == "max_scan"]
    assert frames[j]["bpm"] == "71"
    with (ROOT / "scan-reference.csv").open() as f:
        refs = {
            r["layout"]: r
            for r in csv.DictReader(f)
            if r["controls"] == "basic" and r["selection"] == "max_scan"
        }
    waves = {}
    for name, folder, key in [("inline", "c21", "N"), ("C48B", "c48", "P")]:
        spec = currents[j] * transfer(name, copper(folder, key, 1), 20, 300, 470, 56, 10, 12, 60)
        assert abs(abs(spec[0, 0]) - float(refs[name]["J4_scan_mA"])) < 1e-5
        waves[name] = np.fft.irfft(np.pad(spec, ((0, 0), (1, 0))), n=1024) * 1024 / np.sqrt(2)
    text(12, 81, "One scan at 71 BPM   /   20 input bars, 11 output bars", 4.25, INK, True)
    text(12, 88, "AC relative to the mean. The right column shows just the 19.61 kHz component.", 3.5)
    for k, (y, lo, hi, title, field, unit) in enumerate(
        [
            (101, -100, 150, "Through the J4 contact pair", "J4_scan_mA", "mA"),
            (156, -20, 30, "Voltage drop at the LED driver", "VLED_scan_mV", "mV"),
        ]
    ):
        text(12, y, title, 3.7, BLUE, True)
        text(196, y, unit + " RMS", 3.4, BLUE, True, "end")

        def py(a, y=y, lo=lo, hi=hi):
            return y + 5 + 33 * (hi - a) / (hi - lo)

        for a in (hi, 0, lo):
            text(24, py(a) + 1.1, f"{a:g}", 3.1, INK, False, "end")
            line([(27, py(a)), (156, py(a))], GREY if a else INK, 0.27)
        for row in range(7):
            x = 27 + 129 * row / 6
            line([(x, y + 5), (x, y + 38)], GREY, 0.22)
            text(x, y + 43, f"{row * 8.5:g}", 2.9, INK, False, "middle")
        for ix, (name, colour) in enumerate([("inline", AMBER), ("C48B", GREEN)]):
            samples = waves[name][k]
            assert lo < min(samples) and max(samples) < hi
            line([(27 + 129 * i / 1024, py(samples[i % 1024])) for i in range(1025)], colour, 0.57)
            text(196, y + 11 + 17 * ix, ["Earlier", "C48B"][ix], 3.4, colour, True, "end")
            text(196, y + 18 + 17 * ix, f"{float(refs[name][field]):.2f}", 5.4, colour, True, "end")
    text(12, 207, "Time in µs. Traces include 51 harmonics through 1 MHz. Edge peaks are unresolved.", 3.3)
    rect(12, 215, 186, 44, PALE)
    text(17, 224, "Checks for a separately cleared prototype", 4.1, GREEN, True)
    text(17, 232, "Measure J4.3 current, C26 voltage and local VLED. Repeat at 88 and 211 BPM.", 3.45)
    text(17, 239, "The power board can see more ripple even when the plug sees less. Record both", 3.45)
    text(17, 246, "audio channels with the display blank and active. On loss, log unplug and fault", 3.45)
    text(17, 253, "crossing separately. Check both contacts, gate voltage and any reclosures.", 3.45)
    text(
        12,
        269,
        "Never hot-plug J4. Disconnect both USB leads and confirm discharge before service.",
        3.5,
        INK,
        True,
    )
    text(12, 277, "See c48/POWER.md for assumptions and bench limits. No powered test is authorised.", 3.4)
    text(12, 287, "AFX–1000C    /    C48B", 3.2, BLUE, True)
    text(198, 287, "ENGINEERING HOLD", 3.2, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]) + "\n"
