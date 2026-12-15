"""Offline C48B sustained insert-feed loss. Zero is physical disconnection in each trace."""

import argparse
import csv
import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from c32.dropout import finite, records, timed  # noqa: E402

COMMON = "time_us serial trial entry_mV local_mV logic_mV".split()
CONTACTS = COMMON + ["pg_mV", "gate_mV", "left", "right"]
AUDIO = COMMON + ["left_mV", "right_mV"]


@dataclass
class Falling:
    name: str
    # TPS3808G18 falling threshold 1.67 V ±1.5%. Rising hysteresis is irrelevant here.
    high: float = 1695.05
    low: float = 1644.95
    possible: float | None = None
    definite: float | None = None
    previous: float | None = None

    def sample(self, t, mv, err):
        if mv - err < -100 or mv + err > 3600:
            raise ValueError(f"{self.name} outside the digitiser screen. Verify scaling and extremes")
        if self.possible is None and mv - err <= self.high:
            if self.previous is None:
                raise ValueError(f"{self.name} missing initial high level")
            # The true edge can be anywhere since the last definitely high sample.
            self.possible = self.previous
        if self.definite is None and mv + err <= self.low:
            self.definite = t
        if self.definite is not None and mv + err > self.low:
            raise ValueError(f"{self.name} ambiguous rebound after crossing. Review raw trace")
        self.previous = t

    def interval(self, skew):
        if self.definite is None:
            raise ValueError(f"{self.name} never conclusively low")
        return [self.possible - skew, self.definite + skew]


def analyse(rows, contacts, skew, voltage, audio):
    entry, local = Falling("U32"), Falling("U26")
    pg = Falling("PG_OK", 2000, 800)
    key = None
    settled = dict.fromkeys(["left", "right", "gate"])
    excursions = dict.fromkeys(settled, 0)
    peaks = {"left": 0, "right": 0}
    for t, (serial, trial, a, b, vdd, *data) in timed(rows, skew):
        if key is None:
            key = (serial.strip(), trial.strip())
        if not all(key) or key != (serial.strip(), trial.strip()):
            raise ValueError("Missing or mixed serial or trial")
        logic = finite(vdd)
        if logic - voltage < 3200 or logic + voltage > 3600:
            raise ValueError("Logic supply outside isolated insert-loss conditions")
        entry.sample(t, finite(a), voltage)
        local.sample(t, finite(b), voltage)
        if t < -skew and (entry.possible is not None or local.possible is not None):
            raise ValueError("Sense input already falling before source removal")
        if not contacts:
            for k, mv in zip(peaks, data, strict=True):
                peaks[k] = max(peaks[k], abs(finite(mv)) + audio)
            continue
        power_good, raw, left, right = data
        pg.sample(t, finite(power_good), voltage)
        gate = finite(raw)
        if gate - voltage < -100 or gate + voltage > 3600:
            raise ValueError("Gate excursion outside -100 to 3600 mV")
        if any(p not in ("wet", "open", "dry") for p in (left, right)):
            raise ValueError("Expected wet, open or dry on each pole")
        if entry.possible is None and local.possible is None:
            if pg.possible is not None or left != "wet" or right != "wet" or gate - voltage < 2500:
                raise ValueError("Loss of wet state before either insert threshold")
        for k, ok in (("left", left == "dry"), ("right", right == "dry"), ("gate", gate + voltage <= 400)):
            if not ok:
                excursions[k] += int(settled[k] is not None)
                settled[k] = None
            elif settled[k] is None:
                settled[k] = t
    entry_range, local_range = entry.interval(skew), local.interval(skew)
    # One bound covers relative channel skew, timebase and reference errors for any pair.
    start = min(entry.possible, local.possible)
    end = min(entry.definite, local.definite)
    if t < end + 15000 + skew:
        raise ValueError("Need at least 15 ms after the first confirmed threshold plus timing error")
    result = dict(
        serial=key[0],
        trial=key[1],
        U32_us=entry_range,
        U26_us=local_range,
        first_trip_us=[start - skew, end + skew],
    )
    flags = []
    if contacts:
        result["PG_OK_us"] = pg.interval(skew)
        # U32 drives EXT_RAILS_OK, so a PG_OK fall before U26 can indicate a second fault.
        if pg.definite + skew < local.possible:
            flags.append("PG_OK fell before the local threshold. Check U25, manual reset and timing")
        result["departures_after_first_settle"] = excursions
        times = {}
        for k, value in settled.items():
            times[k] = None if value is None else value - start + skew
            if times[k] is None or times[k] > 5000:
                flags.append(f"{k} not settled within 5 ms")
        result["settled_from_fault_max_us"] = times
        result["both_dry_from_disconnect_max_us"] = (
            None
            if None in (settled["left"], settled["right"])
            else max(settled["left"], settled["right"]) + skew
        )
        if settled["gate"] is not None:
            delay = max(0, settled["gate"] - pg.possible + skew)
            result["gate_after_PG_OK_max_us"] = delay
            if delay > 250:
                flags.append("Gate exceeds 250 us PG_OK allocation")
    else:
        result["peak_including_error_mV"] = peaks
        for channel, peak in peaks.items():
            if peak > 5:
                flags.append(f"{channel} silent transient exceeds 5 mV")
    return result, flags


def screen(contacts, outputs, skew_us, voltage_mV, audio_mV):
    errors = tuple(map(finite, (skew_us, voltage_mV, audio_mV)))
    if min(errors) <= 0:
        raise ValueError("Require positive uncertainty bounds")
    poles, flags = analyse(contacts, True, *errors)
    sound, more = analyse(outputs, False, *errors)
    if any(poles[k] != sound[k] for k in ("serial", "trial")):
        raise ValueError("Contact and output recordings must match serial and trial")
    for name in ("U32_us", "U26_us"):
        a, b = poles[name], sound[name]
        if max(a[0], b[0]) > min(a[1], b[1]):
            flags.append(f"{name} crossing intervals do not overlap. Review stimulus matching")
    return dict(
        contacts=poles,
        audio=sound,
        flags=flags + more,
        error_bounds=dict(zip(["pair_us", "control_mV", "audio_mV"], errors)),
        status="HOLD for raw trace, bounce, matching and independent fixture review",
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--contacts", type=Path, required=True)
    p.add_argument("--audio", type=Path, required=True)
    p.add_argument("--skew-us", type=float, required=True)
    p.add_argument("--control-error-mv", type=float, required=True)
    p.add_argument("--audio-error-mv", type=float, required=True)
    args = p.parse_args()
    try:
        report = screen(
            records(args.contacts, CONTACTS),
            records(args.audio, AUDIO),
            args.skew_us,
            args.control_error_mv,
            args.audio_error_mv,
        )
    except (ValueError, OSError, csv.Error) as e:
        p.error(str(e))
    print(json.dumps(report, indent=2, allow_nan=False))
    sys.exit(int(bool(report["flags"])))


if __name__ == "__main__":
    main()
