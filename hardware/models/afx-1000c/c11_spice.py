"""Low-frequency screen only. Ideal current-limited source and left C08 line stage."""

import csv
import itertools
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent / "c11"
# Pessimistic headroom and an idealised clamp, no converter control loop.
SUPPLY = """Vcmd cmd 0 PWL(0 0 {delay} 0 {delay+ramp} {target})
Bboost 0 raw I=min(1.579/max(5,v(raw)),max(0,(v(cmd)-v(raw))*5))
Cmodule raw 0 1u
Rfirst raw mid 10
Creservoir mid 0 {220u*scale}
Rbleed mid 0 10k
Rsecond mid plug 10
Bdiode plug rail I=max(0,(v(plug)-v(rail)-0.6)*5)
Cinsert rail 0 {47u*scale}
Bload rail 0 I=0.017*min(1,max(0,v(rail)/3))
Bpower pr 0 V=(v(raw)-v(mid))^2/10
.meas tran pr_peak MAX v(pr)
.meas tran pr_j INTEG v(pr) FROM=0 TO=1.5
.meas tran settled FIND v(rail) AT=7
.meas tran rise WHEN v(rail)=21 RISE=1"""


def run():
    deck = (ROOT.parent / "c08/startup.cir").read_text()
    output = []
    with tempfile.TemporaryDirectory() as td:
        path = Path(td) / "test.cir"
        for mode, scale, target, delay, ramp in itertools.product(
            ("master", "send"), (0.8, 1, 1.2), (23.04, 24.96), (0.125, 0.630), (0.020, 0.500)
        ):
            card = (
                deck.replace("connect=6", "connect=7.5")
                .replace("47u", f"{47 * scale:g}u")
                .replace("100u", f"{100 * scale:g}u")
            )
            if mode == "send":
                card = card.replace("36.5k", "18.25k")
            marker = "Vrail rail 0 PWL(0 0 20m 23.5)"
            assert marker in card
            card = card.replace(
                marker, f".param target={target} scale={scale} delay={delay} ramp={ramp}\n" + SUPPLY
            )
            path.write_text(card)
            log = subprocess.check_output(["ngspice", "-b", path], text=True)
            result = {}
            for k in ["pr_peak", "pr_j", "rise", "settled", "step_v", "after_100ms"]:
                value = re.search("^" + k + r"\s*=\s*([0-9eE+.-]+)", log, re.M)
                if not value:
                    raise ValueError(log[-1300:])
                result[k] = float(value[1])
            output.append(dict(mode=mode, scale=scale, target_V=target, delay_s=delay, ramp_s=ramp, **result))
    return output


if __name__ == "__main__":
    data = run()
    with (ROOT / "startup.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=data[0], lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    for k in ["pr_peak", "pr_j", "rise", "settled", "step_v"]:
        print(k, min(r[k] for r in data), max(r[k] for r in data))
    assert len(data) == 48 and all(
        r["settled"] > 21.9 and r["rise"] < 1.5 and abs(r["step_v"]) < 0.005 for r in data
    )
