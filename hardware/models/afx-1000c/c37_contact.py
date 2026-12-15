"""Sensitivity of the C37 current pickup to a distributed solder contact."""

import itertools


def scenarios():
    for dx, dy in itertools.product((-0.10, 0, 0.10), repeat=2):
        yield dx, dy, 2.03, 1.27, 0.381, 0.080
    for length, width, terminal, thickness in itertools.product(
        (1.776, 2.284), (1.016, 1.524), (0.127, 0.635), (0.050, 0.120)
    ):
        yield 0, 0, length, width, terminal, thickness


def solve(net, mask, pitch, x0, y0, mat, components, pins):
    """Unit current from the feed to an equipotential termination on each net.

    Linear resistance permits reversing the right side. This is an incremental
    load at J3, so no incremental current is injected at the divider tap.
    """
    import numpy as np
    from cvxopt import cholmod, matrix, spmatrix

    left = net == "LIMITED5"
    feed, sense = ("U15.6", "U16.4") if left else ("J3.1", "U16.5")
    live = components == components[pins[feed]]
    ids = np.cumsum(live) - 1
    a = mat[live][:, live]
    a = a + a.T
    diag = np.asarray(a.sum(axis=1)).ravel()
    a = -a.tocsc()
    a.setdiag(diag)
    coo = a.tocoo()
    base = spmatrix(coo.data, coo.row, coo.col, a.shape)
    factor = cholmod.symbolic(base)
    y, x = np.unravel_index(np.flatnonzero(live[: mask[0].size]), mask[0].shape)
    # Only copper within the opening in the solder mask can contact the part.
    x = (x + 0.5) / pitch + x0 - 46
    y = (y + 0.5) / pitch + y0 - 41.2
    result = []
    for dx, dy, length, width, terminal, thickness in scenarios():
        # Fractional cell area at land and terminal boundaries.
        outer = dx + (-1 if left else 1) * length / 2
        inner = outer + (1 if left else -1) * terminal
        xlo = max(min(inner, outer), -1.27 if left else 0.25)
        xhi = min(max(inner, outer), -0.25 if left else 1.27)
        ylo = max(dy - width / 2, -0.635)
        yhi = min(dy + width / 2, 0.635)
        assert xhi > xlo and yhi > ylo
        half = 0.5 / pitch

        def overlap(q, lo, hi):
            return np.maximum(0, np.minimum(hi, q + half) - np.maximum(lo, q - half))

        area = overlap(x, xlo, xhi) * overlap(y, ylo, yhi)
        # Assumed solder resistivity 0.13 milliohm mm, vertical conduction.
        contact = area / (0.13 * thickness)
        assert abs(area.sum() - (xhi - xlo) * (yhi - ylo)) < 0.025
        idx = np.flatnonzero(contact)
        g = spmatrix(contact[idx], idx, idx, a.shape)
        cholmod.numeric(base + g, factor)
        rhs = matrix(0.0, (a.shape[0], 1))
        rhs[int(ids[pins[feed]])] = 1.0
        cholmod.solve(factor, rhs)
        v = np.asarray(rhs).ravel()
        assert abs(contact @ v[: len(x)] - 1) < 1e-7
        err = a @ v
        err[: len(x)] += contact * v[: len(x)]
        err[ids[pins[feed]]] -= 1
        assert np.max(np.abs(err)) < 1e-7
        sensed = v[ids[pins[sense]]]
        path = v[ids[pins[feed]]]
        assert 0 < sensed < path
        result.append(
            dict(
                dx=dx,
                dy=dy,
                length=length,
                width=width,
                terminal=terminal,
                thickness=thickness,
                area_mm2=round(float(area.sum()), 6),
                sensed_mOhm=round(float(sensed), 6),
                path_mOhm=round(float(path), 6),
            )
        )
    return result
