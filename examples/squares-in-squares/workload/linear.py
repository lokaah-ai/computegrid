"""Linear programming search adapted from Rogue Scientist. See LICENSE-MIT."""

import numpy as np
import scipy.sparse as ss
import scipy.spatial as sp
from scipy.optimize._highspy._core import _Highs

q = np.pi / 2


def table(x, reach=0.025):
    i, j = sp.cKDTree(x[:, :2]).query_pairs(1.415 + reach, output_type="ndarray").T
    d = x[j, :2] - x[i, :2]
    a, b = x[i, 2], x[j, 2]
    U = np.stack([a, b, a + q, b + q], axis=1)
    C = np.cos(U)
    D = np.sin(U)
    T = C * d[:, 0, None] + D * d[:, 1, None]
    diff = b - a
    r = 0.5 * (1 + abs(np.sin(diff)) + abs(np.cos(diff)))
    gap = abs(T) - r[:, None]
    keep = np.max(gap, axis=1) < reach
    return i[keep], j[keep], U[keep], T[keep], gap[keep]


def pairs(x, t, select):
    i, j, U, T, gap = t
    d = x[j, :2] - x[i, :2]
    a, b = x[i, 2], x[j, 2]
    p = np.arange(len(select))
    theta = U[p, select]
    sx = np.sign(T[p, select])
    c = sx * np.cos(theta)
    s = sx * np.sin(theta)
    skew = c * d[:, 1] - s * d[:, 0]
    diff = b - a
    cd = np.cos(diff)
    sd = np.sin(diff)
    sc = np.sign(cd)
    sn = np.sign(sd)
    deriv = 0.5 * (sn * cd - sc * sd)
    gi = (select % 2 == 0) * skew + deriv
    gj = skew - gi
    m = np.flatnonzero(abs(sd) < 0.03)
    B = np.column_stack((3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2))
    vals = np.column_stack((c, s, -gi, -c, -s, -gj))
    v = gap[p, select].copy()
    # Exact branches at nearly parallel faces. At positive relative angle, the
    # larger support uses frame j for positive transverse projection, and i otherwise.
    theta = (a[m] + b[m]) / 2 + (select[m] // 2) * q
    tau = sx[m] * (np.cos(theta) * d[m, 1] - np.sin(theta) * d[m, 0])

    def member(sign):
        usej = sign * tau > 0
        angle = np.where(usej, b[m], a[m]) + (select[m] // 2) * q
        c2 = sx[m] * np.cos(angle)
        s2 = sx[m] * np.sin(angle)
        sk = c2 * d[m, 1] - s2 * d[m, 0]
        di2 = (~usej) * sk + 0.5 * (sign * cd[m] - sd[m])
        val = np.column_stack((c2, s2, -di2, -c2, -s2, di2 - sk))
        limit = c2 * d[m, 0] + s2 * d[m, 1] - 0.5 * (1 + cd[m] + sign * sd[m])
        return val, limit

    p1, b1 = member(1)
    p2, b2 = member(-1)
    dual = abs(tau) <= np.cos(diff[m] * 0.5) + 1e-8
    vals[m[dual]] = p1[dual]
    v[m[dual]] = b1[dual]
    p2[~dual] = vals[m[~dual]]
    b2[~dual] = v[m[~dual]]
    return np.vstack((B, B[m])), np.vstack((vals, p2)), np.r_[v, b2], m


def matrix(x, L, delta=0.01, forced=(), analyze=False):
    n = len(x)
    t = table(x, 3.9 * delta)
    i, j, _U, _T, g = t
    sel = np.argmax(g, axis=1)
    for a, b, k in forced:
        sel[(i == a) & (j == b)] = k
    inds, vals, rhs, near = pairs(x, t, sel)
    m = len(rhs)
    a = x[:, 2]
    c = np.cos(a)
    s = np.sin(a)
    r = 0.5 * (abs(c) + abs(s))
    y = x[:, :2]
    w = np.c_[y[:, 0], y[:, 1], L - y[:, 0], L - y[:, 1]] - r[:, None]
    b, f = np.where(w < 3.7 * delta)
    u = np.sign(s[b])
    k = abs(s[b]) < delta * 1.05
    u[k] = 1
    b = np.r_[b, b[k]]
    f = np.r_[f, f[k]]
    u = np.r_[u, -u[k]]
    h = 0.5 * (c[b] + u * s[b])
    dh = 0.5 * (u * c[b] - s[b])
    boundary = np.where(f < 2, y[b, f % 2], L - y[b, f % 2]) - h
    ia = np.r_[inds.ravel(), 3 * b + f % 2, 3 * b + 2, np.full(len(b), 3 * n)]
    z = np.arange(len(b)) + m
    ra = np.r_[np.repeat(np.arange(m), 6), z, z, z]
    val = np.r_[
        vals.ravel(), np.where(f < 2, -1.0, 1.0), dh, np.where(f < 2, 0.0, -1.0)
    ]
    A = ss.csc_matrix((val, (ra, ia)), shape=(m + len(b), 3 * n + 1))
    obj = np.zeros(3 * n + 1)
    obj[-1] = 1.0
    return A, np.r_[rhs, boundary], obj, t, sel, near


def getlp(A, rhs, obj, delta):
    h = _Highs()
    for k, v in (
        ("output_flag", False),
        ("threads", 1),
        ("primal_feasibility_tolerance", 1e-10),
        ("dual_feasibility_tolerance", 1e-10),
        ("simplex_iteration_limit", 30000),
    ):
        h.setOptionValue(k, v)
    n = len(obj)
    m = len(rhs)
    lim = np.full(n, delta)
    h.addCols(n, obj, -lim, lim, 0, [], [], [])
    A = A.tocsr()
    h.addRows(m, np.full(m, -1e30), rhs, A.nnz, A.indptr, A.indices, A.data)
    return h


def solve(h):
    h.run()
    if int(h.getModelStatus()) != 7:
        return None
    return h.getSolution()


def evaluate(x, L):
    _i, _j, _U, T, g = table(x, 1e-5)
    sep = (
        1.0 if not len(g) else max(1.0, np.max((abs(T) - g)[:, 0] / abs(T).max(axis=1)))
    )
    y = x[:, :2] * sep
    u = 0.5 * (np.abs(np.sin(x[:, 2])) + np.abs(np.cos(x[:, 2])))
    measured = np.max(np.max(y + u[:, None], axis=0) - np.min(y - u[:, None], axis=0))
    return measured, sep


def lp(A, b, obj, r, timeout=0.25, eta=2.0e-5):
    na = A.shape[1] - 1
    # soft L1 for stable motion of free pieces
    if eta:
        C = ss.hstack((A, -A[:, :-1]), format="csr")
        h = getlp(C, b, np.r_[np.full(na, eta), 1.0, np.full(na, eta)], r)
        lo = np.zeros(2 * na + 1)
        lo[na] = -r
        h.changeColsBounds(
            2 * na + 1,
            np.arange(2 * na + 1, dtype=np.int32),
            lo,
            np.full(2 * na + 1, r),
        )
    else:
        h = getlp(A, b, obj, r)
    h.setOptionValue("time_limit", timeout)
    h.setOptionValue("presolve", "off")
    h.setOptionValue("primal_feasibility_tolerance", 1.0e-9)
    h.setOptionValue("dual_feasibility_tolerance", 1.0e-9)
    return h


def read(h, n):
    sol = solve(h)
    if not sol:
        return None, None
    x = np.asarray(sol.col_value)
    d = x[: 3 * n].copy().reshape(n, 3)
    if len(x) > 3 * n + 1:
        d -= x[3 * n + 1 :].reshape(n, 3)
    return d, x[3 * n]


def refit(x, s, delta, trial):
    n = len(x)
    r = delta
    best = trial.best
    norm = 1.0e-5
    for i in range(14):
        A, b, o, *_ = matrix(x, s, r)
        h = lp(A, b, o, r, timeout=0.72, eta=norm)
        h.setOptionValue("primal_feasibility_tolerance", 1.0e-10)
        h.setOptionValue("dual_feasibility_tolerance", 1.0e-10)
        h.setOptionValue("simplex_strategy", 4)
        d, t = read(h, n)
        if d is None:
            break
        x = x + d
        s += t
        val, sep = evaluate(x, s)
        if val < best - 2.0e-10:
            best = val
            q = x.copy()
            q[:, :2] *= sep
            trial.save(q)
            if trial.gain:
                trial.best = best
                trial.x = q
        if t > -1.0e-10 and sep < 1.0 + 1.0e-10:
            break
        if t > -0.1 * r or i > 5:
            r = max(1e-7, r * 0.21)
        if t > -1.0e-9 and i >= 4:
            break
        if i >= 2:
            norm = 1.0e-6


def tighten(trial, delta, eta, threshold):
    n = trial.n
    x = trial.x
    s = trial.best
    a = x[:, 2]
    if a.max() > 0.76 and a.min() < -0.76:
        a[a < -0.7] += np.pi / 2
    A, rhs, obj, t, sel, near = matrix(x, s, delta)
    i, j, _U, _T, g = t
    m = len(i)
    avail = g > -delta * 2.1
    avail &= (np.arange(4)[None, :] // 2 != sel[:, None] // 2) | (
        abs(a[i] - a[j])[:, None] > 0.003
    )
    avail[np.arange(m), sel] = False
    # don't let flat contacts lure LP into a region where no angular change could work
    can = avail.any(axis=1)
    if not can.any():
        return
    ids = np.flatnonzero(can)
    alt = rhs.copy()
    alt[ids] = 1e30
    alt[m + np.flatnonzero(can[near])] = 1e30
    h = lp(A, alt, obj, delta, timeout=0.85, eta=eta)
    h.setOptionValue("simplex_strategy", 4)
    sol = read(h, n)
    if sol[0] is None or sol[1] > -5e-9:
        return
    local = tuple(v[ids] for v in t)
    options = [pairs(x, local, np.full(len(ids), k)) for k in range(4)]
    pend = np.ones(len(ids), dtype=bool)
    for iteration in range(24):
        d, dL = sol
        if d is None or dL >= -5.0e-9:
            return
        step = d.ravel()
        scores = []
        for k, (ind, val, b, pr) in enumerate(options):
            target = b - (step[ind] * val).sum(axis=1)
            score = target[: len(ids)].copy()
            score[pr] = np.minimum(score[pr], target[len(ids) :])
            scores.append(score)
        score = np.array(scores).T
        best = score.argmax(axis=1)
        violation = score.max(axis=1)
        active = np.flatnonzero(pend & (violation < -1.5e-9))
        if not len(active):
            refit(x + d, s + dL, delta, trial)
            return
        cutoff = min(-1.5e-9, violation[active].min() * threshold)
        for a1 in active[violation[active] <= cutoff]:
            pend[a1] = False
            k = best[a1]
            ind, val, b, pr = options[k]
            for z in [a1] + [len(ids) + idx for idx in np.flatnonzero(pr == a1)]:
                if eta:
                    h.addRow(
                        -1e30,
                        b[z],
                        12,
                        np.r_[ind[z], ind[z] + 3 * n + 1],
                        np.r_[val[z], -val[z]],
                    )
                else:
                    h.addRow(-1e30, b[z], 6, ind[z], val[z])
        sol = read(h, n)
