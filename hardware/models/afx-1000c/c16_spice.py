"""C16 adverse startup and loss/recovery timing with explicit output-capacitor leakage."""

import csv
import itertools
import tempfile
from pathlib import Path

import c14_spice
import c15_spice as previous

ROOT = Path(__file__).resolve().parent / "c16"
COLD_LIMIT = 1.745
EARLY_LIMIT = 1.638
# Use an effective small-signal resistance rounded up from 0.5 ohm x 4.65.
# No claim about transient behaviour outside regulation or reference stability.
BIAS = """R51 rail ref 4.32k
R52 ref vmid 3.3k
Bshunt ref 0 I=(v(ref)-11.6+sqrt((v(ref)-11.6)*(v(ref)-11.6)+1e-8))/4.8
Rset ref 0 46500
R53 vmid midsense 150k
R63 midsense 0 33k
R59 rail railsense 34k
R54 railsense 0 3.01k
Bsense sense 0 V=min(v(midsense),v(railsense))"""


def bias(template):
    return template.replace("R51 rail vmid 4700\nR52 vmid 0 4700", BIAS).replace("R54 sense 0 10k", "")


def network(sink, leak):
    return f"""B51leak vmid 0 I=35u*min(1,max(0,v(vmid)))
Isense railsense 0 {sink}u
Imid midsense 0 {sink}u
B414leak isolated wet I={leak}u*min(1,max(-1,v(isolated)-v(wet)))"""


def cold():
    return c14_spice.simulate(
        previous.COLD_HOLD, COLD_LIMIT, sense_cards=network(2, 0.30), bias=bias, reserve=3.0
    )


def cold_summary(rows):
    result = c14_spice.summarize(rows)
    latest = max(r["qualified_s"] for r in rows)
    # U34 has CT open. Its release precedes the long U33 delay.
    mid_release = 0.028
    slack = previous.COLD_HOLD - latest - mid_release - previous.MAX_HOLD
    assert slack > 0
    return dict(
        **result,
        upper_sense_screen_V=COLD_LIMIT,
        C51_leakage_screen_uA=35,
        latest_sense_s=latest,
        U34_release_max_s=mid_release,
        cold_hold_s=previous.COLD_HOLD,
        minimum_boot_slack_s=round(slack, 6),
    )


def simulate(transform=bias, leakage=network, reference="vmid"):
    template = (ROOT.parent / "c08/startup.cir").read_text()
    assert template.count("R54 sense 0 10k") == 1
    template = transform(template)
    # Add a dominant pole (approx 53 MHz gain bandwidth) for convergence
    # through clipping during the dry interval. No overload recovery claim.
    template = template.replace(
        "Bop line", "Gamp 0 stage vmid fb 1\nRp stage 0 100k\nCp stage 0 3n\nBop line"
    ).replace(f"1e5*(v({reference})-v(fb))", "v(stage)")
    template = template.replace("Gamp 0 stage vmid fb", f"Gamp 0 stage {reference} fb")
    assert "max(0.3,v(stage))" in template
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        for params in itertools.product(
            ("master", "send"), (22.1, 24.65), ("late", "dip", "outage"), *(3 * [(0.8, 1.2)])
        ):
            # Maximum positive leakage does not necessarily give the largest absolute step.
            cases = [
                previous.run(Path(tmp), template, *params, previous.MIN_HOLD, leakage(-2, i), EARLY_LIMIT)
                for i in (0, 0.30, 1)
            ]
            row = dict(
                zip(
                    ["mode", "rail_V", "profile", "C51_scale", "C413_scale", "C414_scale"],
                    params,
                    strict=True,
                )
            )
            row.update(
                sense_good_s=cases[0][1],
                ideal_peak_V=cases[0][0],
                screen_peak_V=cases[1][0],
                reject_peak_V=cases[2][0],
            )
            rows.append(row)
    return rows


def summarize(rows):
    assert len(rows) == 96 and all(
        0 <= float(r[k]) < 0.005 for r in rows for k in ("ideal_peak_V", "screen_peak_V")
    )
    negative = sum(float(r["reject_peak_V"]) > 0.005 for r in rows)
    assert negative > 0
    return dict(
        cases=len(rows),
        minimum_qualified_hold_s=previous.MIN_HOLD,
        maximum_qualified_hold_s=previous.MAX_HOLD,
        maximum_output_leakage_uA=0.30,
        worst_peak_V=max(max(float(r["ideal_peak_V"]), float(r["screen_peak_V"])) for r in rows),
        cases_over_limit_at_1uA=negative,
    )


def save(name, rows, folder=ROOT):
    with (folder / name).open("w") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    for name, model, summary in (("startup.csv", cold, cold_summary), ("recovery.csv", simulate, summarize)):
        data = model()
        print(summary(data))
        save(name, data)
