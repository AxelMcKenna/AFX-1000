"""Bound C34 readback levels at the loaded cable, independent of the relay gate."""

import math

import c31_probes
import c32_gate
from c34_design import ROOT


def probes(save=False):
    for name in ("relay", "gates", "feedback"):
        path = ROOT / (name + ".svg")
        s = c31_probes.draw(ROOT, "C34", name == "gates", name == "feedback")
        if save:
            path.write_text(s)
        assert path.read_text() == s


def check(parts, pins, *, h1=False):
    result = c32_gate.check(parts, pins, buffered=True, h1=h1)
    assert parts["U38"].findtext("value") == "SN74AUP1G17DBVR"
    assert parts["U38"].findtext("footprint") == parts["U35"].findtext("footprint")
    assert pins["U38"]["1"].startswith("unconnected-")
    assert pins["U38"] == pins["U35"] | {"1": pins["U38"]["1"], "4": "D28_DRIVE"}
    assert pins["R73"] == {"1": "D28_DRIVE", "2": "D28"}
    assert pins["C36"] == {"1": "+3V3", "2": "GND"}
    assert parts["R73"].findtext("value") == "1.5k 0.1%"
    assert parts["C36"].findtext("value") == "100nF X7R >=10V"
    for net, expected in {
        "D28": {"R73.2", "R74.1", "J_BP2.3"},
        "D28_DRIVE": {"U38.4", "R73.1"},
        "CONTACTS_DRIVE": {"U35.4", "R30.1"},
    }.items():
        assert {f"{r}.{n}" for r in pins for n, v in pins[r].items() if v == net} == expected

    assert pins["R74"] == {"1": "D28", "2": "GND"}
    assert parts["R74"].findtext("value") == "22.1k 0.1%"
    # TI SCES579J at 3 V, -40 to 85 C. Require these levels over the
    # measured 3.2-3.6 V range. ST DS12556 rev 8, tables 48 and 145,
    # non-BOOT0 design threshold, conditional on the fitted MCU.
    rmin, rmax = 1500 * 0.998, 1500 * 1.002 + 1
    shmin, shmax = 22100 * 0.998, 22100 * 1.002
    pull_min = 30000
    ground, leak, cap = 0.10, 2e-6, 150e-12
    vih, vil = 0.47 * 3.60 + 0.25, 0.30 * 3.20
    drive, voh = 2.7e-3, 2.67
    assert 2.70 - ground > 2.29 and 0.20 + ground < 0.88
    # Bound shunt and Seed currents separately at their own maximum
    # voltages. Budget one ohm between R74 and the Seed as well.
    load = 3.6 / shmin + 3.70 / pull_min + leak
    assert load < drive
    high = voh - ground - rmax * load
    assert ground / pull_min + leak < 20e-6
    low = 0.10 + ground + (ground / pull_min + leak) * rmax
    assert high > 2.10 > vih and low < vil
    # RC approximation using the loaded limits as asymptotes. Fall uses
    # the weaker 2.7 mA VOL guarantee (0.33 V). Verify real switching.
    tau = rmax * cap
    rise = tau * math.log((high + 0.1) / (high - 2.10))
    fall_floor = low + 0.23
    fall = tau * math.log((3.70 - fall_floor) / (vil - fall_floor))
    # Do not depend on the MCU pull at reset. Allow both Ioff and delta
    # Ioff through 0.2 V, plus external leakage. Include series resistance
    # for the higher of the two points. No claim for intermediate VCC.
    floating = ground + (1.2e-6 + leak) * (shmax + rmax)
    decay = (shmax + rmax) * cap * math.log((3.7 - floating) / (0.4 - floating))
    assert max(rise, fall, decay) < 35e-6 and floating < 0.4
    assert ground + (10e-6 + leak) * 50000 > 0.4  # old LVC with only MCU pull
    fault = 3.7 / rmin
    assert fault < 0.0025 and fault**2 * rmin < 0.010 and fault < 0.004
    return result | dict(
        readback=dict(
            ti_sces579j_sha256="b59bfa5c4d9d6b4cd91efd46edec046b94670ebe894f3a46ce8089801ac3f36a",
            st_ds12556_rev8_sha256="40d31484a7c50adc849c455f7b80f29d6a99dc11e3913f2fd92ef346ece7bb53",
            requires="Confirm STM32H750 PA2, thresholds, buffer drive, leakage and rail transitions on hardware",
            settled_load_uA=round(load * 1e6, 3),
            high_min_V=round(high, 5),
            low_max_V=round(low, 5),
            high_margin_V=round(high - vih, 5),
            low_margin_V=round(vil - low, 5),
            rise_to_2V1_us=round(rise * 1e6, 3),
            fall_us=round(fall * 1e6, 3),
            high_Z_limit_V=round(floating, 5),
            high_Z_to_400mV_us=round(decay * 1e6, 3),
            short_mA=round(1000 * fault, 4),
            short_mW=round(1000 * fault**2 * rmin, 4),
            short_scope="Cable side of R73 only. Logic rail or ground. Review partial power and local faults separately.",
        )
    )


if __name__ == "__main__":
    probes(True)
