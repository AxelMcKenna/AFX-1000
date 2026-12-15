"""Start wet and include the time before detection and before contact transfer."""

import itertools
import re
import subprocess
import tempfile
from pathlib import Path

import c16_spice as recovery


# The reference candidate is a behavioural operating-region experiment only.
# 11.6 V shunt. 2.4 ohm slope at 4.65x gain. No AC stability or noise model.
def bias(variant):
    if variant == "divider":
        return """R51 rail vmid 4700
R52 vmid 0 4700
R53 vmid sense 84.5k
R59 rail sense 113k
R54 sense 0 6.19k"""
    assert variant in ("shunt", "late_trip")
    return recovery.BIAS


def deck(variant, mode, rail, load, leak, ramp, delay, scale, network=bias):
    output = (recovery.ROOT.parent / "c08/startup.cir").read_text().split("Rdac dac")[1].split("Vrelay")[0]
    if mode == "send":
        output = output.replace("36.5k", "18.25k")
    if ramp:
        source = f"Vinit rail 0 PWL(0 {rail} 1m {rail} {ramp + 0.001} 18)"
        stop = ramp + 0.010
    else:
        source = f"""Vinit top 0 {rail}
Vctrl cs 0 PWL(0 1 1m 1 1.0001m 0)
Ssrc top rail cs 0 src
.model src SW(ron=0.00001 roff=1e12 vt=.5 vh=.1)
C54 rail 0 {100 * scale}u
Bfloor 0 rail I=max(0,17.5-v(rail))
Iload rail 0 {load}m"""
        stop = 0.07
    if variant == "late_trip":
        # Conservative detection threshold referred to the nominal divider.
        # Increase both coupling caps and use the minimum 80 uF reservoirs.
        output = output.replace("47u", "56.4u")
    circuit = f"""Zero-input wet transfer, logic present, ideal muted DAC
.param cout=47u
{source}
{network(variant)}
C51 vmid 0 {100 * scale}u
C52 vmid 0 100n
Rdac dac{output}
B414leak isolated wet I={leak}u*min(1,max(-1,v(isolated)-v(wet)))
Bclock 0 clock I=min(1,max(0,(1.67-v(sense))*1e7))
Cclock clock 0 1
Rclock clock 0 1g
S1 wet out 0 clock contact
.model contact SW(ron=.1 roff=1e12 vt=-{delay}m vh=1u)
Rload out 0 10k
.options method=gear reltol=0.000001 itl4=1000
.tran {min(stop / 10000, 0.0001)} {stop}
.meas tran cutoff WHEN v(sense)=1.67 FALL=1
.meas tran wettrip FIND v(out) WHEN v(sense)=1.67 FALL=1
.meas tran transfer WHEN v(clock)={delay}m RISE=1
.meas tran pos MAX v(out)
.meas tran neg MIN v(out)
{".meas tran vmin FIND v(ref) WHEN v(clock)=" + str(delay) + "m RISE=1" if variant != "divider" else ""}
.end
"""

    if variant == "late_trip":
        circuit = circuit.replace("cout=47u", "cout=56.4u").replace("1.67", str(20.083 * 3.01 / 37.01))
        circuit = circuit.replace("11.6", "12.116").replace("Rdac dac 0", "I51 vmid 0 35u\nRdac dac 0")
    return circuit


def simulate(network=bias, transform=lambda text: text):
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "wet.cir"
        profiles = [(load, 0) for load in (10, 23.7)] + [(0, t) for t in (0.05, 0.25, 1, 3)]
        for variant, mode, rail, (load, ramp), leak, (delay, scale) in itertools.product(
            ("divider", "shunt", "late_trip"),
            ("master", "send"),
            (22.1, 24.65),
            profiles,
            (0, 0.30),
            ((3, 1), (5, 0.8)),
        ):
            if variant == "late_trip" and delay != 5:
                continue
            path.write_text(transform(deck(variant, mode, rail, load, leak, ramp, delay, scale, network)))
            proc = subprocess.run(["ngspice", "-n", "-b", path], text=True, capture_output=True)
            log = proc.stdout + proc.stderr
            res = {
                k: float(v)
                for k, v in re.findall(
                    r"^(cutoff|wettrip|transfer|pos|neg|vmin)\s*=\s*([0-9.eE+-]+)", log, re.M
                )
            }
            if proc.returncode or len(res) != 5 + (variant != "divider") or "aborted" in log.lower():
                raise RuntimeError((path.read_text(), log[-1000:]))
            assert abs(res["transfer"] - res["cutoff"] - delay * 0.001) < 0.00002, res
            if variant != "divider":
                assert res["vmin"] > (12.116 if variant == "late_trip" else 11.6) + 0.0024
            rows.append(
                dict(
                    mode=mode,
                    profile=variant,
                    rail_V=rail,
                    residual_mA=load,
                    ramp_s=ramp,
                    leak_uA=leak,
                    delay_ms=delay,
                    scale=scale,
                    trip_s=res["cutoff"],
                    trip_output_V=res["wettrip"],
                    peak_V=max(abs(res["neg"]), abs(res["pos"])),
                )
            )
    return rows


def summarize(rows):
    result = {}
    for variant in ("divider", "shunt", "late_trip"):
        tests = [row for row in rows if row["profile"] == variant]
        assert len(tests) == (48 if variant == "late_trip" else 96)
        result[variant] = dict(
            cases=len(tests),
            worst_V=max(r["peak_V"] for r in tests),
            over_5mV=sum(r["peak_V"] > 0.005 for r in tests),
        )
    return result


if __name__ == "__main__":
    rows = simulate()
    recovery.save("loss.csv", rows)
    print(summarize(rows))
