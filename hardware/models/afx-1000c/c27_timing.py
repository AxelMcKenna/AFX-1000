"""C27 arming and discharge bounds with a charged capacitor and leakage."""

import itertools
import math

from c27_design import contract


def check():
    parts = {p["ref"]: p for p in contract()}
    assert parts["R34"]["part"] == "28.7k 1%" and parts["C34"]["part"] == "10u 25V X5R"
    assert parts["U13"]["part"] == "SN74LVC2G14DCKR"
    # Transition ratios enclose the listed 4.5 V and 5.5 V limits.
    # Interpolation, leakage during the ramp, capacitance and swing need qualification.
    charge = []
    clear = []
    residual = []
    for v, r, c, leak in itertools.product((4.5, 5.5), (28269.5, 29130.5), (5e-6, 12e-6), (-6e-6, 6e-6)):
        end = v - leak * r
        off = -leak * r
        residual.append(off + (5.5 - off) * math.exp(-2.5 / (r * c)))
        for t, x in itertools.product((0.4, 0.69), (-0.18, 0.18)):
            charge.append(1000 * r * c * math.log((end - x) / (end - t * v)))
        for t in (0.24, 0.46):
            clear.append(1000 * r * c * math.log((5.5 - off) / (t * v - off)))
    assert max(residual) < 0.18 and max(clear) < 1000
    assert 60 < min(charge) < max(charge) < 480
    return dict(
        corners=len(charge),
        arm_ms=[round(min(charge), 4), round(max(charge), 4)],
        reset_max_ms=round(max(clear), 4),
        residual_after_2500ms_V=round(max(residual), 6),
        minimum_margin_to_60ms=round(min(charge) - 60, 4),
    )


if __name__ == "__main__":
    print(check())
