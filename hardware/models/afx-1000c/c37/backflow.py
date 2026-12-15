"""C37D S2 reverse conduction sensitivity. No powered tests and no protection credit."""

import argparse
import csv
import json
import math
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

if __package__:
    from . import recharge as rc
else:
    import recharge as rc

PATH = Path(__file__).with_suffix(".csv")
KEYS = "bank_uF direct_uF switch_mOhm loop_mOhm active_mA sink_mS".split()
RESULTS = "window_us switch_rev_mA shunt_rev_mA switch_rev_uC shunt_rev_uC max_diff_mV above95_us".split()


def population():
    rc.population()
    for board, checks in [
        (
            "power",
            {
                "U15": ("TPS2553DBVR-1", "REG5 GND REG5 - INSERT_ILIM LIMITED5"),
                "U4": ("TPS63000DRCR", "REG5 SW_B GND SW_A STAR5 REG_EN VANA VANA GND FB5 GND"),
                "R17": ("22.1k", "REG5 FB5"),
                "R18": ("2.43k", "FB5 GND"),
                "R22": ("12.6k", "REG5 OV_IN"),
                "R23": ("11.3k", "OV_IN GND"),
                "R24": ("100k", "INSERT5 UV_IN"),
                "R25": ("100k", "UV_IN GND"),
                "R26": ("1M", "PROTECTED UV_IN"),
            },
        ),
        (
            "audio",
            {
                "R57": ("4.99k", "+5V SENSE5"),
                "R58": ("3.01k", "SENSE5 GND"),
                "R60": ("2.67k", "VREF_2V5 REF_SENSE"),
                "R501": ("7.32k", "REF_SENSE GND"),
            },
        ),
    ]:
        parts = {p["ref"]: p for p in json.loads((rc.ROOT / board / "components.json").read_text())}
        nets = {r: " ".join(x["net"] or "-" for x in p["pins"]) for r, p in parts.items()}
        if board == "power":
            bank = {r for r, n in nets.items() if r.startswith("C") and "REG5" in n.split()}
            assert bank == {f"C{i}" for i in [14, 15, 16, 18, *range(25, 31)]}
            checks.update({r: ("10u", "REG5 GND") for r in bank - {"C18"}})
            checks["C18"] = ("100pF", "REG5 FB5")
        for r, (part, net) in checks.items():
            assert parts[r]["part"].split()[0] == part and nets[r] == net, (board, r, nets[r])


def cases():
    return product((50, 108), (80, 125), (85, 135), (100, 320, 500), (0, 5, 124), (0, 100, 400))


def coast(cw, ca):
    """Light load after the two banks reach a common slope. Currents in mA."""
    v = rc.RAIL
    carrier = v / 24.53 + v / 23.9 + 0.170
    uv = (v + 0.1 * 5) / 2.1
    insert = v / 8 + v / (9.1 + 9.99) + (v - uv) / 100
    return max(0, carrier - cw * (carrier + insert) / (cw + ca + 0.12))


def deck(case, step):
    cw, ca, sw, loop, load, sink = case
    return f"""C37D S2 conducting-channel sensitivity only
Voff off 0 pwl(0 0 10u 0 10.01u 1)
Breg 0 reg I=3*(5.17-v(reg))*(1-v(off))
Bsink reg 0 I={sink}m*v(reg)*v(off)
Cbank reg 0 {cw}u
Rfb reg 0 24.53k
Rov reg 0 23.9k
Iidle reg 0 170u
Rsw reg limited {sw}m
C35 limited 0 120n
Rpath limited post 55m
R24 post uv 100k
R25 uv 0 100k
R26 uv protected 1meg
Vaux protected 0 5
Rloop post cable {loop}m
Lwire cable rail 0.5u
Crail rail 0 {ca}u
Rsense rail 0 8k
R500 rail ref 9.1k
Cref ref 0 100.1u
Rref ref 0 9.99k
Iactive rail 0 {load}m
.options reltol=1e-7 method=gear maxord=2
.tran {step}u 5010u 0 {step}u
.control
set wr_singlescale
set numdgt=12
run
wrdata data v(reg) v(limited) v(post) v(rail) v(ref) v(uv)
quit
.endc
.end
"""


def read(lines, case):
    """Integrate reverse current only and independently check net charge at three nodes."""
    cw, ca, sw, loop, load, sink = case
    peak_sw = peak_sh = rev_sw = rev_sh = above = 0.0
    q_reg = q_lim = q_rail = 0.0
    prev = None
    for line in lines:
        t, reg, lim, post, rail, ref, uv = map(float, line.split())
        us = t * 1e6 - 10
        if us < -1e-8:
            continue
        if reg < 2.5:
            break
        i_sw = (lim - reg) * 1e6 / sw
        i_sh = (post - lim) * 1e3 / 0.055
        assert -362 < i_sw and 0 < rail <= rc.RAIL and math.isfinite(i_sh)
        peak_sw = max(peak_sw, i_sw)
        peak_sh = max(peak_sh, i_sh)
        # Positive i_sw and i_sh point upstream. Units mA, µs and µC.
        ramp = min(1, max(0, us / 0.01))
        bank = (
            i_sw + (1 - ramp) * 3000 * (5.17 - reg) - ramp * sink * reg - reg / 24.53 - reg / 23.9 - 0.170
        )
        bypass = i_sh - i_sw
        local = -i_sh - (post - uv) / 100 - load - rail / 8 - (rail - ref) / 9.1
        diff = (lim - reg) * 1000
        if prev is None:
            assert abs(us) < 1e-7 and -126 < i_sw < 0
            initial = reg, lim, rail
        else:
            start, a, b, c, d, e, f = prev
            dt = us - start
            assert 0 < dt < 0.501
            factor = dt / 2000
            rev_sw += factor * (max(0, a) + max(0, i_sw))
            rev_sh += factor * (max(0, b) + max(0, i_sh))
            q_reg += factor * (c + bank)
            q_lim += factor * (d + bypass)
            q_rail += factor * (e + local)
            if min(diff, f) >= 95:
                above += dt
            elif max(diff, f) > 95:
                above += dt * (max(diff, f) - 95) / abs(diff - f)
        prev = us, i_sw, i_sh, bank, bypass, local, diff
        last = reg, lim, rail
    assert prev and (prev[0] >= 4999.99 or 2.5 <= last[0] < 2.51)
    for cap, v0, v1, q in zip((cw, 0.12, ca), initial, last, (q_reg, q_lim, q_rail), strict=True):
        assert abs(cap * (v1 - v0) - q) < 0.01, (case, cap, cap * (v1 - v0), q)
    return [round(x, 6) for x in (prev[0], peak_sw, peak_sh, rev_sw, rev_sh, peak_sw * sw / 1000, above)]


def simulate(case, step=0.5):
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        (p / "test.cir").write_text(deck(case, step))
        run = subprocess.run(
            ["ngspice", "-b", "test.cir"], cwd=p, capture_output=True, text=True, timeout=30
        )
        if run.returncode or "aborted" in (run.stdout + run.stderr).lower():
            raise RuntimeError(run.stdout[-500:] + run.stderr[-500:])
        with (p / "data").open() as f:
            return read(f, case)


def check(spice=False, save=False):
    population()
    grid = list(cases())
    if spice:
        with ThreadPoolExecutor(4) as pool:
            live = list(pool.map(simulate, grid))
        if save:
            with PATH.open("w", newline="") as f:
                writer = csv.writer(f, lineterminator="\n")
                writer.writerow(KEYS + RESULTS)
                for params, row in zip(grid, live, strict=True):
                    writer.writerow([*params, *row])
    with PATH.open() as f:
        rows = csv.reader(f)
        assert next(rows) == KEYS + RESULTS
        data = []
        for idx, (params, row) in enumerate(zip(grid, rows, strict=True)):
            assert tuple(map(int, row[: len(KEYS)])) == params
            values = list(map(float, row[len(KEYS) :]))
            assert len(values) == len(RESULTS) and all(math.isfinite(x) and x >= 0 for x in values)
            window, peak, shunt, charge, down, mv, duration = values
            assert 100 < window <= 5000 and abs(peak * params[2] / 1000 - mv) < 1e-5
            assert charge <= (rc.CAP + 0.12) * rc.RAIL and down <= rc.CAP * rc.RAIL
            assert duration <= window and (duration > 0) == (mv > 95)
            assert duration * 95 / params[2] <= charge + 0.01
            if params[-2:] == (0, 0):
                assert abs(peak - coast(*params[:2])) < 0.003
            if spice:
                for a, b in zip(live[idx], values, strict=True):
                    assert math.isclose(a, b, rel_tol=0.001, abs_tol=0.002), (params, a, b)
            data.append((params, values))
    groups = {}
    for sink in (0, 100, 400):
        group = [(p, v) for p, v in data if p[-1] == sink]
        maxima = [max(col) for col in zip(*(v for _, v in group), strict=True)]
        if sink == 0:
            assert maxima[1] < 1 and all(v[1] == 0 for p, v in group if p[-2])
        elif sink == 100:
            assert 100 < maxima[1] < 500 and maxima[-1] == 0
        else:
            assert maxima[1] > 1000 and 0 < maxima[-1] < 1000
        if spice:
            for index in (1, 3, 6):
                p, v = max(group, key=lambda x: x[1][index])
                fine = simulate(p, 0.1)
                assert math.isclose(v[index], fine[index], rel_tol=0.002, abs_tol=0.002), (p, v, fine)
        groups[str(sink)] = dict(
            cases=len(group),
            over_95mV=sum(v[-1] > 0 for _, v in group),
            maxima=dict(zip(RESULTS[1:], maxima[1:], strict=True)),
        )
    return dict(
        scope="Conducting-channel sensitivity only. No reverse cutoff credited. HOLD.",
        single_discharge_95mV_us=round((rc.CAP + 0.12) * rc.RAIL * 135 / 95, 4),
        sink_mS=groups,
    )


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spice", action="store_true")
    parser.add_argument("--save", action="store_true")
    opts = parser.parse_args()
    if opts.save and not opts.spice:
        parser.error("--save requires --spice")
    print(json.dumps(check(opts.spice, opts.save), indent=2))
