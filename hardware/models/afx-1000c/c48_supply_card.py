"""A4 adapter fixture and startup review card. All values are screens or predictions."""

from c47_plug_card import AMBER, BLUE, GREEN, GREY, INK, PALE, sheet
from c48.adapter import WINDOWS


def drawing(report, revision="C48B"):
    s, text, line, rect, _ = sheet("AFX-1000C C48B • USB supply review")
    text(12, 14, "AFX–1000C    /    C48B    •    ADAPTER & STARTUP", 3.5, BLUE, True)
    text(198, 14, "ENGINEERING HOLD", 3.5, AMBER, True, "end")
    text(12, 27, "1    Check the adapter separately", 6, INK, True)
    text(
        12,
        36,
        "Qualified bench only. Sealed supply, captive cable and rated USB-C sink. No AFX boards.",
        3.55,
    )
    rect(12, 42, 186, 17, PALE)
    text(16, 49, "4.845–5.355 V", 4.1, GREEN, True)
    text(16, 55, "Across the sink pads", 3.1)
    text(79, 49, "3 A maximum", 4.1, INK, True)
    text(79, 55, "Confirm CC advertisement", 3.1)
    text(143, 49, "0–40 °C", 4.1, INK, True)
    text(143, 55, "Adapter ambient", 3.1)
    text(12, 68, "Fixture load in amperes", 3.65, BLUE, True)
    text(198, 68, "Illustrative command sequence", 3.3, INK, False, "end")

    def x(t):
        return 25 + (t + 3000) * 169 / 18000

    def y(i):
        return 112 - i * 0.012

    for amps in (0, 1, 2, 3):
        line([(25, y(amps * 1000)), (194, y(amps * 1000))], GREY, 0.22)
        text(21, y(amps * 1000) + 1, str(amps), 3.1, INK, False, "end")
    trace = []
    for j, (a, b, lo, hi) in enumerate(WINDOWS):
        load = (lo + hi) / 2
        left, right = a - 500, b + 500
        trace.extend([(x(left), y(load)), (x(right), y(load))])
        text(x((a + b) / 2), y(load) - 2.5, f"{load / 1000:.2f}", 3.2, BLUE, True, "middle")
        text(x(left), 118, str(left // 1000), 3, INK, False, "middle")
        line([(x(a), 123), (x(b), 123)], GREEN, 1.6)
    line(trace, BLUE, 0.68)
    text(194, 118, "15", 3, INK, False, "middle")
    text(
        12,
        131,
        "Time in ms from the first step. Green marks the current checks. Check voltage throughout.",
        3.45,
    )
    text(
        12,
        138,
        "Repeat cold and warm. Include uncertainty. Retain raw edge and long-duration captures.",
        3.45,
    )
    text(12, 153, "2    Review power sequencing", 6, INK, True)
    text(
        12,
        161,
        "Model at 4.845 V on W.J1 with equal leads. These are separate static load combinations.",
        3.45,
    )
    text(12, 170, "State", 3.35, BLUE, True)
    text(96, 170, "Input", 3.35, BLUE, True, "end")
    text(146, 170, "U1 headroom", 3.35, BLUE, True, "end")
    text(196, 170, "Boost input", 3.35, BLUE, True, "end")
    names = [
        "Steady, display lit",
        "Recovery, display lit",
        "Boost start, display dark",
        "Both limits, display dark",
        "Both limits, display lit",
    ]
    for j, (row, label) in enumerate(zip(report["worst_at_floor"], names, strict=True)):
        pos = 179 + j * 9
        alert = row["breaker_headroom_mA"] < 0
        color = AMBER if alert else INK
        rect(12, pos - 6, 186, 8.8, "#fff0e3" if alert else PALE if j % 2 == 0 else "white")
        text(14, pos, label, 3.35, color, alert)
        text(96, pos, f"{row['input_mA'] / 1000:.3f} A", 3.5, color, alert, "end")
        text(146, pos, f"{row['breaker_headroom_mA']:+.0f} mA", 3.5, color, alert, "end")
        text(196, pos, f"{row['boost_mV'] / 1000:.3f} V", 3.5, color, alert, "end")
    text(12, 226, "U1 estimated low trip 2.252 A    /    W.A1 input minimum 4.450 V", 3.6, BLUE, True)
    warning = (
        "A lit overlap can exceed the breaker estimate and miss the boost floor."
        if report["worst_at_floor"][-1]["breaker_headroom_mA"] < 0
        else "Small overlap margin. Check actual trip, boost voltage and transient sag."
    )
    text(12, 235, warning, 3.8, AMBER, True)
    text(12, 242, "Capture STAR5, REG5, READY, BOOST_EN, U2 and U15 currents and the display load.", 3.5)
    text(12, 249, "Check startup slew and latch behaviour separately. Stop on unintended retries.", 3.5)
    rect(12, 258, 186, 20, PALE)
    text(16, 266, "Record adapter ID, ambient, load settings, error bounds and trace IDs.", 3.5, INK, True)
    text(16, 273, "See c48/SUPPLY.md for the fixture procedure, model limits and release checks.", 3.4)
    text(12, 287, "AFX–1000C    /    C48B", 3.3, BLUE, True)
    text(198, 287, "NO POWER AUTHORISATION", 3.3, AMBER, True, "end")
    return "\n".join(s + ["</g></svg>"]).replace("C48B", revision) + "\n"
