"""C02 extension of E13's corner model with separate ratio and series budgets."""

import itertools

from hardware.electronics.rail_monitor.analyze import pair, path_sum

# Budget includes temperature shift over 65 C and remaining drift after assembly.
# Each row gives initial error, ppm/C and residual allowance, all in ppm.
BUDGETS = {
    "0.05% 5ppm": (500, 5, 175),
    "0.1% 10ppm": (1000, 10, 350),
    "0.1% 25ppm": (1000, 25, 375),
    "0.1% 50ppm": (1000, 50, 750),
    "1% 100ppm": (10000, 100, 3500),
}


def total_error(grade):
    initial, temp, other = BUDGETS[grade]
    return (initial + 65 * temp + other) / 1e6


def grades(mapping):
    table = {}
    for row in mapping["comparators"]:
        window = row["window"]
        grade = {
            "P19": "0.1% 10ppm",
            "V5_REG": "0.1% 25ppm",
            "5V_DIG": "0.1% 50ppm",
            "NBIAS_L": "0.1% 50ppm",
            "NBIAS_R": "0.1% 50ppm",
        }.get(window, "0.05% 5ppm")
        for ref in row["threshold_parts"] + row["sense_parts"]:
            table[ref] = grade
        amp = next((a for a in mapping["amplifiers"] if a["window"] == window), None)
        if amp:
            table[amp["input_ref"]] = table[amp["feedback_ref"]] = grade
            table[row["sense_parts"][0]] = "1% 100ppm"
        if row["threshold_series"]:
            table[row["threshold_series"]] = "1% 100ppm"
    return table


def screen(parts, pins, mapping, number):
    table = grades(mapping)
    for ref, grade in table.items():
        assert parts[ref].findtext("value").split(" ", 1)[1] == grade, ref

    windows = {w["name"]: w for w in mapping["windows"]}
    amps = {a["window"]: a for a in mapping["amplifiers"]}
    rows = []
    used = set()
    minimum_hysteresis = 1e9
    # Required total errors include initial tolerance, temperature and aging.
    series_error = total_error("1% 100ppm")
    feedback_error = 0.05
    reference_error = 0.001
    for row in mapping["comparators"]:
        w = windows[row["window"]]
        name = row["name"]
        precision_error = total_error(table[row["threshold_parts"][0]])

        sense = name + "_SENSE"
        threshold = name + "_REF"
        srefs = row["sense_parts"]
        trefs = row["threshold_parts"]
        assert pair(pins, row["feedback"]) == (row["output"], row["positive"])
        assert pair(pins, row["pull"]) == ("V3V3_IO", row["output"])
        base = threshold + "_BASE" if row["mode"] == "OV" else threshold
        rt = path_sum(parts, pins, trefs[:-1], "REF_2V5", base, number)
        assert pair(pins, trefs[-1]) == (base, "AGND")
        rb = number(parts[trefs[-1]].findtext("value"))
        rh = number(parts[row["feedback"]].findtext("value"))
        assert rb == 10000 and rh == 20e6 and number(parts[row["pull"]].findtext("value")) == 10000
        used.update(srefs + trefs + [row["feedback"], row["pull"]])
        series = 0
        if row["mode"] == "OV":
            r = row["threshold_series"]
            assert pair(pins, r) == (base, threshold)
            series = number(parts[r].findtext("value"))
            assert series == 10000
            used.add(r)
        if w["kind"] == "positive":
            st = path_sum(parts, pins, srefs[:-1], w["rail"], sense, number)
            assert pair(pins, srefs[-1]) == (sense, "AGND")
            sb = number(parts[srefs[-1]].findtext("value"))
            gain_options = None
        else:
            assert len(srefs) == 1 and pair(pins, srefs[0]) == (w["name"] + "_INV", sense)
            sr = number(parts[srefs[0]].findtext("value"))
            a = amps[w["name"]]
            assert pair(pins, a["input_ref"]) == (w["rail"], w["name"] + "_FB")
            assert pair(pins, a["feedback_ref"]) == (w["name"] + "_INV", w["name"] + "_FB")
            rin = number(parts[a["input_ref"]].findtext("value"))
            rf = number(parts[a["feedback_ref"]].findtext("value"))
            gmin = rf * (1 - precision_error) / (rin * (1 + precision_error))
            gmax = rf * (1 + precision_error) / (rin * (1 - precision_error))
            amp_error = (1 + gmax) * 150e-6 + 5e-9 * rf * (1 + precision_error)
            gain_options = list(itertools.product((gmin, gmax), (-amp_error, amp_error)))
            used.update((a["input_ref"], a["feedback_ref"]))
        trip = []
        recover = []
        hysteresis = []
        corners = 0
        resistor_cases = itertools.product(
            (-1, 1), repeat=(5 if w["kind"] == "positive" else 4) + (1 if series else 0)
        )
        for rs in resistor_cases:
            tr = rt * (1 + rs[0] * precision_error)
            br = rb * (1 + rs[1] * precision_error)
            hr = rh * (1 + rs[2] * feedback_error)
            rr = 1 / (1 / tr + 1 / br)
            rr_with_series = rr + (series * (1 + rs[-1] * series_error) if series else 0)
            if w["kind"] == "positive":
                ts = st * (1 + rs[3] * precision_error)
                bs = sb * (1 + rs[4] * precision_error)
                resistance = 1 / (1 / ts + 1 / bs)
                signals = [(bs / (ts + bs), 0)]
            else:
                resistance = sr * (1 + rs[3] * series_error)
                signals = gain_options
            for ref, offset, ip, im, (gain, error) in itertools.product(
                (2.5 * (1 - reference_error), 2.5 * (1 + reference_error)),
                (-0.005, 0.005),
                (-1.2e-9, 1.2e-9),
                (-1.2e-9, 1.2e-9),
                signals,
            ):

                def at(out):
                    if row["mode"] == "UV":
                        m = gain / (1 + resistance / hr)
                        c = (error / resistance + out / hr - ip) / (1 / resistance + 1 / hr)
                        n = ref * br / (tr + br) - im * rr
                        return (n - c - offset) / m
                    positive = (ref * br / (tr + br) / rr_with_series + out / hr - ip) / (
                        1 / rr_with_series + 1 / hr
                    )
                    return (positive - error + im * resistance + offset) / gain

                lo = [at(v) for v in (0, 0.25)]
                hi = [at(v) for v in (3.04, 3.55)]
                trip.extend(hi)
                recover.extend(lo)
                corners += 4
                h = (min(lo) - max(hi)) if row["mode"] == "UV" else (min(hi) - max(lo))
                assert h > 0, (name, h)
                hysteresis.append(h)
        if row["mode"] == "UV":
            assert min(trip) > w["valid"][0], (name, "late UV", min(trip), w["valid"])
            assert max(recover) < w["normal"][0], (name, "normal low rejected", max(recover), w["normal"])
        else:
            assert max(trip) < w["valid"][1], (name, "late OV", max(trip), w["valid"])
            assert min(recover) > w["normal"][1], (name, "normal high rejected", min(recover), w["normal"])
        minimum_hysteresis = min(minimum_hysteresis, min(hysteresis))
        rows.append(
            dict(
                name=name,
                mode=row["mode"],
                ratio_error=precision_error,
                rail=w["rail"],
                polarity="magnitude" if w["kind"] == "inverted" else "positive",
                corners=corners,
                trip_with_healthy_output_v=[min(trip), max(trip)],
                recover_with_fault_output_v=[min(recover), max(recover)],
                minimum_hysteresis_v=min(hysteresis),
                normal_generation_magnitude_v=w["normal"],
                accepted_safety_envelope_magnitude_v=w["valid"],
            )
        )
    return dict(
        threshold_corners=sum(r["corners"] for r in rows),
        thresholds=rows,
        minimum_rail_referred_hysteresis_v=minimum_hysteresis,
    )
