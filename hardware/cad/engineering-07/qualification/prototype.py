"""Offline stimuli and scope CSV measurements. No connection to powered equipment."""

import argparse
import json
from pathlib import Path

import numpy as np
from scipy.io import wavfile


def stimuli(folder):
    folder.mkdir(parents=True, exist_ok=False)
    t = np.arange(48000) / 48000
    tone = np.rint(2147483647 * 10 ** (-12 / 20) * np.sin(2 * np.pi * 997 * t)).astype(np.int32)
    for name in ("left", "right", "silence"):
        frame = np.zeros((48000, 2), dtype=np.int32)
        if name != "silence":
            frame[:, int(name == "right")] = tone
        wavfile.write(folder / (name + ".wav"), 48000, np.tile(frame, (10, 1)))


def read_csv(path, columns):
    if path.read_text().splitlines()[0].strip() != columns:
        raise ValueError("Required CSV header " + columns)
    samples = np.loadtxt(path, delimiter=",", skiprows=1, ndmin=2)
    if (
        samples.shape[1] != len(columns.split(","))
        or len(samples) < 3
        or not np.isfinite(samples).all()
        or np.any(np.diff(samples[:, 0]) <= 0)
    ):
        raise ValueError("Expected finite samples in strictly increasing time order")
    return samples.T


def power(path):
    time, amps, source, load = read_csv(path, "time_s,feed_A,source_V,load_V")
    if min(amps) <= 0:
        raise ValueError("Use positive measured branch current during a settled capture")
    r = (source - load) * 1000 / amps
    return dict(
        duration_s=float(time[-1] - time[0]),
        samples=len(time),
        current_A=[min(amps), max(amps)],
        load_V=[min(load), max(load)],
        milliohms=[min(r), float(np.median(r)), max(r)],
        negative_drop=bool(min(r) < 0),
    )


def crossings(t, x, level, rising):
    use = ((x[:-1] < level) & (x[1:] >= level)) if rising else ((x[:-1] >= level) & (x[1:] < level))
    i = np.flatnonzero(use)
    return t[i] + (level - x[i]) * (t[i + 1] - t[i]) / (x[i + 1] - x[i])


def clock(path, threshold, edge):
    t, clk, data = read_csv(path, "time_ns,clock_V,data_V")
    if not np.isfinite(threshold):
        raise ValueError("Supply a finite threshold")
    active = crossings(t, clk, threshold, edge == "rising")
    transitions = np.sort(np.r_[crossings(t, data, threshold, True), crossings(t, data, threshold, False)])
    if len(active) < 3 or len(transitions) < 2:
        raise ValueError("Insufficient toggling")
    slot = np.searchsorted(transitions, active)
    good = (slot > 0) & (slot < len(transitions))
    if not good.any():
        raise ValueError("No active clock edge bracketed by data")
    setup = active[good] - transitions[slot[good] - 1]
    hold = transitions[slot[good]] - active[good]
    periods = np.diff(active)
    return dict(
        edge=edge,
        threshold_V=threshold,
        clock_V=[min(clk), max(clk)],
        data_V=[min(data), max(data)],
        max_sample_interval_ns=max(np.diff(t)),
        clock_edges=len(active),
        bracketed_edges=int(good.sum()),
        frequency_MHz=1000 / float(np.median(periods)),
        period_ns=[min(periods), max(periods)],
        min_setup_ns=min(setup),
        min_hold_ns=min(hold),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for name in ("stimuli", "power", "clock"):
        command = commands.add_parser(name)
        command.add_argument("path", type=Path)
        if name == "clock":
            command.add_argument("--threshold", type=float, required=True)
            command.add_argument("--edge", choices=["rising", "falling"], required=True)
    args = parser.parse_args()
    if args.mode == "stimuli":
        stimuli(args.path)
    else:
        result = power(args.path) if args.mode == "power" else clock(args.path, args.threshold, args.edge)
        print(json.dumps(result, indent=2, allow_nan=False))
