"""Unpowered design check. Compare low-frequency rail and mute behaviour in ngspice."""

import csv
import itertools
import math
import re
import subprocess
import tempfile
from pathlib import Path

from c14_design import ROOT

# C08's muted left channel includes R51/R52. Trim the residual load so the
# rail sees the selected load near 22 V. The source is a one-way power limit.
SUPPLY = """Vcmd cmd 0 PWL(0 0 {delay} 0 {delay+ramp} {target})
Bboost 0 raw I=min(1.579/max(5,v(raw)),max(0,(v(cmd)-v(raw))*5))
Cmodule raw 0 1u
Rfirst raw mid 8.32341
Creservoir mid 0 {220u*scale}
Rbleed mid 0 9850.5
Rsecond mid plug 6.90234
Rloom plug anode 0.50
Bdiode anode rail I=max(0,(v(anode)-v(rail)-vf)*10)
Cinsert rail 0 {100u*scale}
Bload rail 0 I={(load_ma-2.3)/1000}*min(1,max(0,v(rail)/3))
Bflag flag 0 V=u((v(cmd)-v(raw))*5-1.579/max(5,v(raw)))
.meas tran limited INTEG v(flag) FROM=0 TO=1.5
.meas tran settled FIND v(rail) AT=7
.meas tran rise WHEN v(rail)=21 RISE=1
.meas tran peak MAX v(rail)
.meas tran surge MAX par('abs((v(mid)-v(plug))/6.90234)')
"""


def simulate(
    connect=7.5,
    sense_limit=None,
    extra_cards="",
    sense_cards="R53 vmid sense 604k\nR59 rail sense 845k",
    bias=None,
    reserve=2.3,
    power_limit=1.579,
    measurements=(),
):
    template = (ROOT.parent / "c08/startup.cir").read_text()
    assert template.count("R54 sense 0 10k") == 1
    if bias is not None:
        template = bias(template)
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "startup.cir"
        for mode, scale, target, delay, ramp, vf, load in itertools.product(
            ("master", "send"),
            (0.8, 1.2),
            (23.04, 24.96),
            (0.125, 0.630),
            (0.020, 0.500),
            (0.1, 0.44),
            (12, 20, 26),
        ):
            deck = (
                template.replace("connect=6", f"connect={connect}")
                .replace("R53 vmid sense 240k", sense_cards)
                .replace("47u", f"{47 * scale:g}u")
                .replace("100u", f"{100 * scale:g}u")
            )
            if sense_limit is not None:
                deck = deck.replace(".end", f".meas tran qualified WHEN v(sense)={sense_limit} RISE=1\n.end")
            if mode == "send":
                deck = deck.replace("36.5k", "18.25k")
            marker = "Vrail rail 0 PWL(0 0 20m 23.5)"
            assert marker in deck
            path.write_text(
                deck.replace(
                    marker,
                    f".param scale={scale} target={target} delay={delay} ramp={ramp} vf={vf} load_ma={load}\n"
                    + SUPPLY.replace("1.579", str(power_limit)).replace("load_ma-2.3", f"load_ma-{reserve}")
                    + extra_cards,
                )
            )
            log = subprocess.check_output(["ngspice", "-b", path], text=True, stderr=subprocess.STDOUT)
            result = dict(
                mode=mode,
                cap_scale=scale,
                source_V=target,
                delay_s=delay,
                ramp_s=ramp,
                diode_offset_V=vf,
                load_mA=load,
            )
            for field, key in [
                *([("qualified_s", "qualified")] if sense_limit is not None else []),
                ("settled_V", "settled"),
                ("peak_V", "peak"),
                ("power_limited_s", "limited"),
                ("cross_21V_s", "rise"),
                ("peak_D24_A", "surge"),
                ("step_V", "step_v"),
                ("after_100ms_V", "after_100ms"),
                *measurements,
            ]:
                value = re.search("^" + key + r"\s*=\s*([0-9.eE+-]+)", log, re.M)
                if not value:
                    raise RuntimeError(log[-1200:])
                result[field] = float(value[1])
            rows.append(result)
    return rows


def summarize(rows):
    assert len(rows) == 192
    assert all(math.isfinite(float(x)) for r in rows for key, x in r.items() if key != "mode")
    assert all(
        r["settled_V"] >= 22.1 and r["peak_V"] <= 25 and r["cross_21V_s"] < 1.5 and abs(r["step_V"]) < 0.005
        for r in rows
    )
    return dict(
        corners=len(rows),
        max_power_limited_s=max(r["power_limited_s"] for r in rows),
        minimum_settled_V=min(r["settled_V"] for r in rows),
        maximum_V=max(r["peak_V"] for r in rows),
        latest_cross_21V_s=max(r["cross_21V_s"] for r in rows),
        peak_diode_A=max(r["peak_D24_A"] for r in rows),
        max_abs_step_V=max(abs(r["step_V"]) for r in rows),
    )


if __name__ == "__main__":
    runs = simulate()
    print(summarize(runs))
    with (ROOT / "startup.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=runs[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(runs)
