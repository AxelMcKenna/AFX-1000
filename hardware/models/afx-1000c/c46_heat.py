"""K3 and R541 stress using local voltage at the ends of the assembled series pair."""

import csv
import itertools
import json

from c37_shop import table
from c45.screen import MEASURES
from c46_dc import BALLAST, K1_MAX, K3_LOW, K3_MAX, OTHER, ROOT, factor


def check(save=False):
    parts = {x["ref"]: x for x in json.loads((ROOT / "audio/components.json").read_text())}
    with (ROOT / "insert-bom.csv").open() as f:
        lines = list(csv.reader(f))
    for ref, mpn in (("K3", "IM21GR"), ("R541", "CRCW120682R0FKEAHP")):
        assert any(mpn in row and ref in row for row in lines)
    pins = {p: {int(t["number"]): t["net"] for t in parts[p]["pins"]} for p in ("K3", "R541")}
    assert pins["R541"] == {1: "K3_RETURN", 2: "GAIN_LOW"}
    assert (pins["K3"][1], pins["K3"][8]) == ("+5V", "K3_RETURN")
    with (ROOT / "current.csv").open() as f:
        routed = min(float(r["K3_series_min_mV"]) for r in csv.DictReader(f) if r["K3_series_min_mV"])
    # Every row contains independent extrema. All coil resistances exceed the
    # series resistance, so power extrema occur at endpoints, even with aging.
    hot = K3_LOW * factor(85)
    cold = K3_LOW * factor(0)
    upper = 198 * factor(85)
    required = 2550 * factor(85)
    rows = []
    candidates = [(v, 0.02) for v in (82, 86.6, 88.7, 91, 95.3, 100)]
    for ohms, drift in candidates + [(82, 0.06)]:
        lo, hi = ohms * (1 - drift), ohms * (1 + drift)
        assert 0 < lo < hi < cold
        current = 5250 / (cold + lo)
        rows.append(
            dict(
                ballast_ohm=ohms,
                variation_pct=round(100 * drift),
                K3_peak_mA=round(current, 3),
                K3_upper_mV=round(5250 * upper / (upper + lo), 3),
                coil_max_mW=round(current**2 * cold / 1000, 3),
                resistor_max_mW=round(5250**2 * hi / (cold + hi) ** 2 / 1000, 3),
                shorted_coil_resistor_mW=round(5250**2 / lo / 1000, 3),
                pickup_margin_routed_mV=round(routed * hot / (hot + hi) - required, 3),
                pickup_margin_4750_mV=round(4750 * hot / (hot + hi) - required, 3),
                pickup_margin_4700_mV=round(4700 * hot / (hot + hi) - required, 3),
            )
        )
    assert rows[0]["ballast_ohm"] == BALLAST and rows[0]["K3_peak_mA"] == round(K3_MAX, 3)
    assert rows[0]["pickup_margin_4750_mV"] > 150 and rows[-2]["pickup_margin_4750_mV"] < 0
    table(ROOT / "ballast.csv", rows, save)
    # K3 only. The TE catalogue gives <150 K/W. Self heating at 150 K/W
    # here excludes neighbour and contact heating. Ambient is local air.
    soak = []
    for air, voltage, r23, series in itertools.product(
        (23, 50, 70), (4750, 5250), (162, 198), (80.36, 83.64)
    ):
        temp = air
        for _ in range(30):
            resistance = r23 * factor(temp)
            current = voltage / (resistance + series)
            power = current**2 * resistance / 1000
            new = air + 0.15 * power
            if abs(new - temp) < 1e-8:
                break
            temp = new
        else:
            raise ArithmeticError("K3 temperature did not converge")
        assert 0 < temp - air < 12 and temp < 85
        soak.append(
            dict(
                local_air_C=air,
                series_supply_mV=voltage,
                R23_ohm=r23,
                ballast_ohm=series,
                winding_C=round(temp, 3),
                K3_mV=round(current * resistance, 3),
                K3_mW=round(power, 3),
                R541_mW=round(current**2 * series / 1000, 3),
                pickup_margin_mV=round(current * resistance - 2550 * factor(temp), 3),
            )
        )
    table(ROOT / "soak.csv", soak, save)
    # Single faults. A high-side bound below the minimum trip setting cannot
    # rely on the monitor. Overlap alone also gives no guaranteed shutdown.
    short_k3 = 5250 / (BALLAST * 0.98)
    total = short_k3 + K1_MAX + OTHER
    bypass = 5250 / cold
    assert MEASURES["trip_mA"][0] < total < MEASURES["trip_mA"][1]
    assert bypass + K1_MAX + OTHER < MEASURES["trip_mA"][0]
    return dict(
        comparisons=len(rows),
        self_heating_cases=len(soak),
        max_K3_self_rise_C=round(max(r["winding_C"] - r["local_air_C"] for r in soak), 3),
        max_K3_winding_C=max(r["winding_C"] for r in soak),
        short_K3_R541_mW=rows[0]["shorted_coil_resistor_mW"],
        short_K3_total_mA=round(total, 3),
        short_R541_K3_mW=round(bypass * 5.25, 3),
        short_R541_total_mA=round(bypass + K1_MAX + OTHER, 3),
    )
