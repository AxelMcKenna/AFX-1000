"""C29 protected connector. Include negative controls beside the qualification cases."""

import itertools

import c22_dc
import c28_timing
from c29_design import contract


def check(data):
    p = {p["ref"]: p["part"] for p in contract()}
    assert p["U15"] == "TPS2553DBVR-1" and p["U2"] == "TPS2553DBVR"
    assert p["R38"] == "64.9k 0.1%" and p["C35"] == "100nF X7R 25V"
    # TPS2553-1 DBV, equations 1 and 3, with 0.2% total R38 uncertainty.
    low = 25.230 / (64.9 * 1.002) ** 1.016
    high = 22.980 / (64.9 * 0.998) ** 0.94
    assert 0.362 < low < high < 0.456
    # Charge alone, assuming full limit is available and coils stay off.
    # The datasheet timing uses a 1 uF load. These are test targets only.
    charge_ms = 0.125 * 5.17 / (0.362 - 0.125 - 0.00003)
    assert charge_ms < 3 < 0.220 * 5.17 / (0.362 - 0.125)
    reserve = c28_timing.check()["reserve_ms"] - 3 - charge_ms
    assert reserve > 14
    # Cross-check both warm fuse screens at the adverse input, feedback,
    # contact, converter efficiency and shared path. Keep 290 mOhm as a
    # negative control even though 200 mOhm is the incoming inspection limit.
    target = c22_dc.feedback()[0]
    rows = []
    for fuse, grid, limit in itertools.product((200, 290), (0, 1), (None, 0.420, 0.545)):
        case = c22_dc.scenario(data, 4845, target, grid=grid, limit=limit, fuse=fuse)
        rows.append((fuse, case["insert_margin_mV"]))

    def minimum(r):
        return min(v for f, v in rows if f == r)

    assert minimum(200) > 20 and minimum(290) < 0
    # A resistance to ground replacing the entire load. Excludes fault paths
    # before U15, current supplied by other sources, and stored energy.
    rmin = (target / 1000 - 0.010) / 0.456 - 0.135
    rmax = 5.17 / 0.362
    assert 10 < rmin < 12 < rmax < 15
    return dict(
        limit_A=[round(low, 6), round(high, 6)],
        hot_switch_drop_mV=round(135 * 0.30003, 4),
        charge_only_ms=round(charge_ms, 4),
        headroom_to_3ms_us=round(1000 * (3 - charge_ms), 2),
        startup_reserve_ms=round(reserve, 3),
        downstream_cap_limit_uF=125,
        assumed_upper_steady_W=round(5.17 * 0.456, 4),
        ideal_limited_interval_mJ=round(5.5 * 0.456 * 11, 3),
        reservoir_mJ=round(0.5 * 0.125 * 5.5**2, 3),
        J3_conditional_transition_ohm=[round(rmin, 3), round(rmax, 3)],
        insert_margin_with_200_mOhm_mV=round(minimum(200), 3),
        insert_margin_with_290_mOhm_mV=round(minimum(290), 3),
        fuse_stress_cases=len(rows),
    )
