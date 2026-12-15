"""C17. Reuse the C16 output and time-domain measurements with the actual new divider loads."""

import c14_spice
import c16_loss
import c16_spice as earlier
from c15_spice import COLD_HOLD, MAX_HOLD

ROOT = earlier.ROOT.parent / "c17"


def cards(threshold, low, high):
    # Scale the comparator voltages to the rail test voltage. Keep the real
    # impedance of both dividers on the reference and bias nodes.
    return (
        earlier.BIAS.replace("4.32k", "8.45k\nR72 rail ref 8.45k")
        .replace("150k", "309k\nR71 ref midsense 309k")
        .replace("33k", "6.19k")
        .split("Bsense")[0]
        + f"""R65 ref high 309k
R66 high 0 10k
Bsense sense 0 V=min(v(railsense),min(v(midsense)*{threshold / low},(2*{high}-v(high))*{threshold / high}))"""
    )


def filtered(text, cap=110):
    if "R65 ref high" not in text:
        return text
    # Worst slow bias settling at 110 nF. Use 90 nF for the fastest response to a fault.
    return text.replace("v(vmid)-v(fb)", "v(quiet)-v(fb)").replace(
        "Rdac dac",
        f"""R68 vmid first 499k
C59 first 0 {cap}n
R69 first last 1Meg
C60 last 0 {cap}n
R70 last quiet 1.5k
Rdac dac""",
    )


def transform(template, threshold, low, high):
    return filtered(earlier.bias(template).replace(earlier.BIAS, cards(threshold, low, high)))


def leakage(sink, leak):
    return earlier.network(sink, leak).replace(
        f"Imid midsense 0 {sink}u", f"Imid midsense 0 {sink * 12.5}n\nIhigh high 0 {-sink * 7.5}n"
    )


def cold(power_limit=1.579, *, extra_cards="", measurements=()):
    # Round outwards for divider ratio errors. Use the lower OV release threshold.
    return c14_spice.simulate(
        COLD_HOLD,
        earlier.COLD_LIMIT,
        sense_cards=leakage(2, 0.30),
        bias=lambda t: transform(t, earlier.COLD_LIMIT, 0.406, 0.385),
        reserve=3.0,
        power_limit=power_limit,
        extra_cards=extra_cards,
        measurements=measurements,
    )


def cold_summary(rows):
    result = c14_spice.summarize(rows)
    latest = max(r["qualified_s"] for r in rows)
    # Reserve 200 ms independently for logic filtering, U37 and U34 startup.
    slack = COLD_HOLD - latest - 0.200 - MAX_HOLD
    assert slack > 0
    return dict(
        **result,
        latest_sense_s=latest,
        cold_hold_s=COLD_HOLD,
        logic_allowance_s=0.2,
        minimum_boot_slack_s=round(slack, 6),
    )


def recovery():
    return earlier.simulate(lambda t: transform(t, earlier.EARLY_LIMIT, 0.394, 0.402), leakage, "quiet")


def loss():
    def network(variant):
        if variant == "divider":
            return c16_loss.bias(variant)
        return cards(1.67, 0.3945, 0.400)

    return c16_loss.simulate(network, lambda deck: filtered(deck, 90))


runs = {
    "startup": (cold, cold_summary),
    "recovery": (recovery, earlier.summarize),
    "loss": (loss, c16_loss.summarize),
}

if __name__ == "__main__":
    import sys

    for name in sys.argv[1:] or runs:
        test, summary = runs[name]
        rows = test()
        print(summary(rows))
        earlier.save(name + ".csv", rows, ROOT)
