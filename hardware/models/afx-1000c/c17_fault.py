"""Explicit component fault and timing supply characterisation. No measured device models."""

import itertools
import re
import subprocess
import tempfile
from pathlib import Path

import c16_loss
import c16_spice
import c17_spice


def run(deck, params):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "case.cir"
        path.write_text(deck)
        proc = subprocess.run(["ngspice", "-n", "-b", path], text=True, capture_output=True)
        log = proc.stdout + proc.stderr
        results = {
            k: float(v) for k, v in re.findall(r"^(\w+)\s*=\s*([0-9.eE+-]+)", log, re.M) if k in params
        }
        if proc.returncode or "aborted" in log.lower() or set(results) != set(params):
            raise ValueError((deck, log[-700:]))
        return results


def fault():
    rows = []
    for profile, mode, initial, delay, scale, leak in itertools.product(
        ("direct", "filtered", "delayed_short", "short"),
        ("master", "send"),
        (22.1, 24.96),
        (3, 5),
        (0.8, 1.2),
        (0, 0.30),
    ):
        # Open U36 cathode after 1 ms at steady bias. R61 and R62 stay fitted.
        # Use the latest OV trip and include detection in the total contact delay.
        network = c17_spice.cards(1.67, 0.3945, 12.943 / 31.9)
        if profile.endswith("short"):
            # Reproduce the delayed-only detector, and compare with the
            # same three resistors sampling both sides of R52.
            network = c17_spice.cards(1.67, 0.385, 0.400)
            if profile == "delayed_short":
                network = network.replace("R71 ref midsense", "R71 vmid midsense")
            network += """
Vshort src 0 PWL(0 0 1m 0 1.010m 1)
Sshort ref 0 src 0 failure
.model failure SW(ron=0.1 roff=1e12 vt=0.5 vh=0.01)"""
        else:
            network = network.replace(
                "Bshunt ref 0 I=", "Vhealthy healthy 0 PWL(0 1 1m 1 1.010m 0)\nBshunt ref 0 I=v(healthy)*"
            )
        deck = c16_loss.deck("shunt", mode, initial, 0, leak, 0, delay, scale, lambda variant: network)
        deck = deck.split("Vinit")[0] + f"Vinit rail 0 {initial}\nR51 " + deck.split("R51 ", 1)[1]
        deck = deck.replace(".meas tran vmin FIND v(ref)", ".meas tran held FIND v(vmid)").replace(
            ".end", ".meas tran failed FIND v(ref) AT=0.065\n.end"
        )
        if profile != "direct":
            deck = c17_spice.filtered(deck, 90)
        # Resolve the contact handover with a 1 us maximum step and a
        # 10 us fault transition. Include the delay from crossing to opening.
        deck = (
            deck.split(".tran ")[0]
            + ".tran 1u 120m\n.meas tran cutoff "
            + deck.split(".meas tran cutoff ")[1]
        )
        # Give the amplifier the same finite-bandwidth model as the
        # recovery sweep to resolve sharp transients at the comparator.
        control = "vmid" if profile == "direct" else "quiet"
        deck = deck.replace(
            "Bop line", f"Gamp 0 stage {control} fb 1\nRp stage 0 100k\nCp stage 0 3n\nBop line"
        ).replace(f"1e5*(v({control})-v(fb))", "v(stage)")
        assert "max(0.3,v(stage))" in deck
        r = run(deck, ("cutoff", "transfer", "pos", "neg", "held", "failed"))
        assert 0.001 <= r["cutoff"] < (0.11 if profile == "delayed_short" else 0.001011)
        assert abs(r["transfer"] - r["cutoff"] - delay * 0.001) < 0.00001
        assert r["failed"] < 0.01 if profile.endswith("short") else r["failed"] > 12.943
        rows.append(
            dict(
                mode=mode,
                profile=profile,
                leak_uA=leak,
                rail_V=initial,
                delay_ms=delay,
                scale=scale,
                trip_s=r["cutoff"],
                transfer_s=r["transfer"],
                VMID_at_transfer_V=r["held"],
                SHUNT_at_65ms_V=r["failed"],
                peak_V=max(abs(r["pos"]), abs(r["neg"])),
            )
        )
    return rows


def fault_summary(rows):
    result = {}
    for profile in ("direct", "filtered", "delayed_short", "short"):
        group = [r for r in rows if r["profile"] == profile]
        assert len(group) == 32
        result[profile] = dict(
            cases=len(group),
            peak_V=max(r["peak_V"] for r in group),
            over_5mV=sum(r["peak_V"] > 0.005 for r in group),
            latest_trip_after_fault_ms=round((max(r["trip_s"] for r in group) - 0.001) * 1000, 6),
            min_SHUNT_at_65ms_V=min(r["SHUNT_at_65ms_V"] for r in group),
        )
    return result


def logic():
    rows = []
    # Start just above the lowest threshold to minimise the energy available.
    # No claim about actual discharge time. Measure available time for MR and CT.
    for cap, r, ramp in itertools.product((4, 12), (0.998, 1.002), (0.000001, 0.0001, 0.001, 0.010, 0.1, 1)):
        deck = f"""Timer reservoir from an initially qualified 3V3 rail
Vrail logic 0 PWL(0 3.025 1m 3.025 {ramp + 0.001} 0)
R67 logic held {2670 * r}
C57 held 0 {cap}u
Imax held 0 100u
.tran {min(0.00002, (ramp + 0.02) / 5000)} {ramp + 0.02}
.meas tran trip WHEN v(logic)=3.02395 FALL=1
.meas tran low WHEN v(held)=1.8 FALL=1
.end
"""
        result = run(deck, ("trip", "low"))
        rows.append(
            dict(
                cap_uF=cap,
                resistor_scale=r,
                fall_s=ramp,
                hold_ms=round(1000 * (result["low"] - result["trip"]), 6),
            )
        )
    return rows


def logic_summary(rows):
    assert len(rows) == 24
    minimum = min(r["hold_ms"] for r in rows)
    assert minimum > 4
    return dict(cases=len(rows), minimum_hold_ms=minimum)


runs = {"logic": (logic, logic_summary), "fault": (fault, fault_summary)}

if __name__ == "__main__":
    for name, (model, summary) in runs.items():
        rows = model()
        print(summary(rows))
        c16_spice.save(name + ".csv", rows, c17_spice.ROOT)
