"""Reproduce the C53 initial charge study with both mesh resolutions and transient steps."""

from concurrent.futures import ThreadPoolExecutor
from itertools import product

from .network import matrix
from .ramp import simulate

PROFILES = ((1.7, 1.7), (1.7, 1.9), (1.9, 1.9), (3.3, 3.3))
CONTACTS = (0, 10, 20)
FOLDS = (0.4, 0.6)
EXTRA = 0.00015


def cases(data):
    for g, r, k, f, stress in product((0, 1), CONTACTS, PROFILES, FOLDS, (False, True)):
        z = matrix(data, g, r) / 1000
        for dt in (5.0, 2.0) if k == (1.7, 1.9) and f == 0.4 else (2.0, 0.5):
            yield g, r, z, k, f, EXTRA, stress, dt


def run(case):
    g, r, *inputs = case
    return dict(grid=g, contact_mOhm=r, **simulate(inputs))


def sweep(data):
    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(run, cases(data)))
