"""3D cell-centred conduction in a stepped AlN post with an insulated perimeter."""

import numpy as np
from design import BOND, centered, sections
from scipy import sparse
from scipy.sparse.linalg import cg


def post_resistance(
    name,
    tip,
    gap,
    k_gel,
    k_ceramic,
    k_bond,
    dx=0.1,
    interface=None,
    profile_fn=sections,
    base_offset=centered,
):
    # Unit power prescribed uniformly across tip. Distributed bond to isothermal base.
    # Report maximum interface temperature rise, not a junction resistance.
    profile = profile_fn(name, tip)
    ox, oy = base_offset(name)
    w, h, _ = profile[0]
    nx, ny = round(w / dx), round(h / dx)
    planes = []
    dz = []
    z = BOND
    for layer, (a, b, t) in enumerate(profile):
        i, j = round(a / dx), round(b / dx)
        assert abs(i * dx - a) < 1e-6 and abs(j * dx - b) < 1e-6
        mask = np.zeros((ny, nx), bool)
        # Only the base may be offset. Upper levels share the tip centre.
        x0 = (nx - i) / 2 - (ox / dx if layer else 0)
        y0 = (ny - j) / 2 - (oy / dx if layer else 0)
        assert abs(x0 - round(x0)) < 1e-6 and abs(y0 - round(y0)) < 1e-6
        x0, y0 = round(x0), round(y0)
        assert 0 <= x0 <= nx - i and 0 <= y0 <= ny - j
        mask[y0 : y0 + j, x0 : x0 + i] = True
        count = round((t - z) / dx)
        planes.extend([mask] * count)
        dz.extend([(t - z) / count] * count)
        z = t
    active = np.stack(planes)
    ids = np.full(active.shape, -1)
    ids[active] = np.arange(active.sum())
    heights = np.broadcast_to(np.array(dz)[:, None, None], ids.shape)[active]
    n = len(heights)
    links = sparse.csr_matrix((n, n))
    for axis in range(3):
        v = ids.swapaxes(0, axis)
        i, j = v[1:], v[:-1]
        ok = (i >= 0) & (j >= 0)
        i, j = i[ok], j[ok]
        ratio = 2 * dx**2 / (heights[i] + heights[j]) if axis == 0 else heights[i]
        links += sparse.coo_matrix((k_ceramic * 0.001 * ratio, (i, j)), shape=(n, n)).tocsr()
    links += links.T
    g = np.zeros(n)
    g[ids[0]] = dx**2 * 0.001 / (BOND / k_bond + dz[0] / 2 / k_ceramic)
    matrix = sparse.diags(g + np.asarray(links.sum(axis=1)).ravel()) - links
    q = np.zeros(n)
    top = ids[-1][active[-1]]
    if interface is not None:
        # A 1 K isothermal copper surface supplies the top cells through the
        # spatially varying gel and film stack. Copper spreading is external.
        i, j = round(tip[0] / dx), round(tip[1] / dx)
        xx, yy = np.meshgrid((np.arange(i) + 0.5) * dx - tip[0] / 2, (np.arange(j) + 0.5) * dx - tip[1] / 2)
        conductance = interface(xx, yy, dx, gap, k_gel, dz[-1] / 2 / k_ceramic)
        assert conductance.size == len(top) and np.all(conductance >= 0) and conductance.sum() > 0
        q[top] = conductance.ravel()
        temp, info = cg(matrix + sparse.diags(q), q, rtol=1e-9, maxiter=3000)
        rejected = g @ temp
        assert info == 0 and rejected > 0 and abs(q @ (1 - temp) - rejected) < 1e-7 * rejected
        return float(1 / rejected)
    q[top] = 1 / len(top)
    temp, info = cg(matrix, q, rtol=1e-9, maxiter=3000)
    assert info == 0 and abs(g @ temp - 1) < 1e-6
    return float(temp[top].max() + 1000 * (gap / k_gel + dz[-1] / 2 / k_ceramic) / np.prod(tip))
