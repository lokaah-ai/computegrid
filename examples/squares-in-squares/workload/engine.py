"""Packing geometry and contact hopping, excerpted for the 15 cases."""

import math
import time

import numpy as np
from numba import njit

# Ross Wade, Growing Packings Code and Data, CC BY 4.0
# https://www.kaggle.com/datasets/rosswade/growing-packings-code-and-data
# Adapted for local trials: use SciPy's bundled HiGHS, no installer, cache JIT, single thread.
from scipy.optimize._highspy import _core as highspy

HALF_PI = math.pi / 2

INF = highspy.kHighsInf


@njit(cache=True)
def pair_gap(xi, yi, ti, xj, yj, tj):
    # G_ij of Theorem 6
    dx = xj - xi
    dy = yj - yi
    d = tj - ti
    r = 0.5 * (abs(math.cos(d)) + abs(math.sin(d)))
    ci = math.cos(ti)
    si = math.sin(ti)
    cj = math.cos(tj)
    sj = math.sin(tj)
    best = max(
        abs(dx * ci + dy * si),
        abs(-dx * si + dy * ci),
        abs(dx * cj + dy * sj),
        abs(-dx * sj + dy * cj),
    )
    return best - 0.5 - r


@njit(cache=True)
def corners(P):
    n = P.shape[0]
    C = np.empty((n, 4, 2))
    for i in range(n):
        c = math.cos(P[i, 2])
        s = math.sin(P[i, 2])
        hx = 0.5 * (c - s)
        hy = 0.5 * (s + c)
        C[i, 0, 0] = P[i, 0] + hx
        C[i, 0, 1] = P[i, 1] + hy
        C[i, 1, 0] = P[i, 0] - hy
        C[i, 1, 1] = P[i, 1] + hx
        C[i, 2, 0] = P[i, 0] - hx
        C[i, 2, 1] = P[i, 1] - hy
        C[i, 3, 0] = P[i, 0] + hy
        C[i, 3, 1] = P[i, 1] - hx
    return C


@njit(cache=True)
def extent(P):
    # lowest and highest coordinate reached by any square, x and y together (Lemma 5)
    lo = 1e18
    hi = -1e18
    for i in range(P.shape[0]):
        w = 0.5 * (abs(math.cos(P[i, 2])) + abs(math.sin(P[i, 2])))
        for a in range(2):
            lo = min(lo, P[i, a] - w)
            hi = max(hi, P[i, a] + w)
    return lo, hi


@njit(cache=True)
def side(P):
    xl = 1e18
    xh = -1e18
    yl = 1e18
    yh = -1e18
    for i in range(P.shape[0]):
        w = 0.5 * (abs(math.cos(P[i, 2])) + abs(math.sin(P[i, 2])))
        xl = min(xl, P[i, 0] - w)
        xh = max(xh, P[i, 0] + w)
        yl = min(yl, P[i, 1] - w)
        yh = max(yh, P[i, 1] + w)
    return max(xh - xl, yh - yl)


@njit(cache=True)
def neighbour_pairs(P, cut):
    # all index pairs with centre distance below cut, by a uniform cell list
    n = P.shape[0]
    xs = P[:, 0]
    ys = P[:, 1]
    x0 = xs.min()
    y0 = ys.min()
    nx = int((xs.max() - x0) / cut) + 1
    ny = int((ys.max() - y0) / cut) + 1
    head = -np.ones(nx * ny, np.int64)
    nxt = -np.ones(n, np.int64)
    for i in range(n):
        c = int((xs[i] - x0) / cut) + nx * int((ys[i] - y0) / cut)
        nxt[i] = head[c]
        head[c] = i
    cap = n * 12 + 16
    out = np.empty((cap, 2), np.int64)
    k = 0
    c2 = cut * cut
    for i in range(n):
        ci = int((xs[i] - x0) / cut)
        cj = int((ys[i] - y0) / cut)
        for a in range(max(0, ci - 1), min(nx, ci + 2)):
            for b in range(max(0, cj - 1), min(ny, cj + 2)):
                j = head[a + nx * b]
                while j >= 0:
                    if j > i:
                        dx = xs[j] - xs[i]
                        dy = ys[j] - ys[i]
                        if dx * dx + dy * dy < c2:
                            if k == cap:
                                cap *= 2
                                bigger = np.empty((cap, 2), np.int64)
                                bigger[:k] = out[:k]
                                out = bigger
                            out[k, 0] = i
                            out[k, 1] = j
                            k += 1
                    j = nxt[j]
    return out[:k].copy()


@njit(cache=True)
def min_gap_over(P, pairs):
    m = 1e9
    for p in range(pairs.shape[0]):
        i = pairs[p, 0]
        j = pairs[p, 1]
        dx = P[j, 0] - P[i, 0]
        dy = P[j, 1] - P[i, 1]
        if dx * dx + dy * dy < 2.0000001:
            m = min(m, pair_gap(P[i, 0], P[i, 1], P[i, 2], P[j, 0], P[j, 1], P[j, 2]))
    return m


def to_origin(P):
    P = np.array(P, dtype=np.float64)
    w = 0.5 * (np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2])))
    P[:, 0] -= (P[:, 0] - w).min()
    P[:, 1] -= (P[:, 1] - w).min()
    return P


def fold(t):
    # a square is unchanged by quarter turns: reduce an angle to (-45, 45] degrees
    return np.asarray(t) - HALF_PI * np.round(np.asarray(t) / HALF_PI)


@njit(cache=True)
def _find(par, i):
    while par[i] != i:
        par[i] = par[par[i]]
        i = par[i]
    return i


@njit(cache=True)
def _weld(P, pairs, tol):
    n = P.shape[0]
    par = np.arange(n)
    for p in range(pairs.shape[0]):
        i = pairs[p, 0]
        j = pairs[p, 1]
        d = P[j, 2] - P[i, 2]
        d = d - HALF_PI * round(d / HALF_PI)
        if abs(d) > tol:
            continue
        c = math.cos(P[i, 2])
        s = math.sin(P[i, 2])
        dx = P[j, 0] - P[i, 0]
        dy = P[j, 1] - P[i, 1]
        u = dx * c + dy * s
        v = -dx * s + dy * c
        if (abs(abs(u) - 1.0) < tol and abs(v) < tol) or (
            abs(abs(v) - 1.0) < tol and abs(u) < tol
        ):
            a = _find(par, i)
            b = _find(par, j)
            if a != b:
                par[a] = b
    out = np.empty(n, np.int64)
    for i in range(n):
        out[i] = _find(par, i)
    return out


def find_bodies(P, tol=1e-3, singles=None):
    # body of every square; kind 2 = translations only (upright blocks), 3 = translations and a rotation
    P = np.ascontiguousarray(P, dtype=np.float64)
    n = P.shape[0]
    root = _weld(P, neighbour_pairs(P, 1.2), tol) if n > 1 else np.zeros(n, np.int64)
    if singles is not None and len(singles):
        root = root.copy()
        root[np.asarray(singles)] = n + np.arange(len(singles))
    _, body = np.unique(root, return_inverse=True)
    size = np.bincount(body)
    upright = np.zeros(len(size), bool)
    np.logical_or.at(upright, body, np.abs(fold(P[:, 2])) < 1e-9)
    kind = np.where(upright & (size > 1), 2, 3).astype(np.int64)
    start = np.zeros(len(size), np.int64)
    start[1:] = np.cumsum(kind)[:-1]
    return body.astype(np.int64), kind, start, size


def body_centres(P, body, size):
    c = np.zeros((len(size), 2))
    np.add.at(c[:, 0], body, P[:, 0])
    np.add.at(c[:, 1], body, P[:, 1])
    return c / size[:, None]


@njit(cache=True)
def move_bodies(P, body, ref, start, kind, x):
    Q = P.copy()
    for i in range(P.shape[0]):
        A = body[i]
        s = start[A]
        if kind[A] == 3:
            ph = x[s + 2]
            rx = P[i, 0] - ref[A, 0]
            ry = P[i, 1] - ref[A, 1]
            c = math.cos(ph)
            sn = math.sin(ph)
            Q[i, 0] = ref[A, 0] + x[s] + c * rx - sn * ry
            Q[i, 1] = ref[A, 1] + x[s + 1] + sn * rx + c * ry
            Q[i, 2] = P[i, 2] + ph
        else:
            Q[i, 0] = P[i, 0] + x[s]
            Q[i, 1] = P[i, 1] + x[s + 1]
    return Q


@njit(cache=True)
def _branches(c, s):
    # slope of the active branch of rho, slope of the next one, and how far below it sits (Lemma 11)
    s1 = 1.0 if c >= 0 else -1.0
    s2 = 1.0 if s >= 0 else -1.0
    da = 0.5 * (-s1 * s + s2 * c)
    if abs(s) <= abs(c):
        return da, 0.5 * (-s1 * s - s2 * c), abs(s)
    return da, 0.5 * (s1 * s + s2 * c), abs(c)


@njit(cache=True)
def lp_rows(P, body, ref, start, kind, pairs, walls, nv, r, S, fixed):
    # Rows  A z <= b  in z = (p, q, sigma), body motion x = p - q.
    # Two rows per candidate contact or wall, one per branch of rho.  With fixed=True a row is kept
    # for every candidate (zeros, b = inf when out of reach) so the sparsity pattern never changes.
    KINK = 0.12
    npair = pairs.shape[0]
    nwall = walls.shape[0]
    maxrow = 2 * npair + 4 * nwall
    rstart = np.empty(maxrow + 1, np.int32)
    rhs = np.empty(maxrow)
    ri = np.empty(maxrow, np.int64)
    rj = np.empty(maxrow, np.int64)
    idx = np.empty(maxrow * 13, np.int32)
    val = np.empty(maxrow * 13)
    cut = 6.0 * r + 1e-6
    k = 0
    row = 0
    for p in range(npair):
        i = pairs[p, 0]
        j = pairs[p, 1]
        dx = P[j, 0] - P[i, 0]
        dy = P[j, 1] - P[i, 1]
        ti = P[i, 2]
        tj = P[j, 2]
        ci = math.cos(ti)
        si = math.sin(ti)
        cj = math.cos(tj)
        sj = math.sin(tj)
        d = tj - ti
        cd = math.cos(d)
        sd = math.sin(d)
        rho = 0.5 * (abs(cd) + abs(sd))
        best = -1e9
        kb = 0
        pb = 0.0
        for q in range(4):
            if q == 0:
                ax = ci
                ay = si
            elif q == 1:
                ax = -si
                ay = ci
            elif q == 2:
                ax = cj
                ay = sj
            else:
                ax = -sj
                ay = cj
            pr = dx * ax + dy * ay
            g = abs(pr) - 0.5 - rho
            if g > best:
                best = g
                kb = q
                pb = pr
        reach = best <= cut
        if (not reach) and (not fixed):
            continue
        if kb == 0:
            ax = ci
            ay = si
            apx = -si
            apy = ci
        elif kb == 1:
            ax = -si
            ay = ci
            apx = -ci
            apy = -si
        elif kb == 2:
            ax = cj
            ay = sj
            apx = -sj
            apy = cj
        else:
            ax = -sj
            ay = cj
            apx = -cj
            apy = -sj
        sg = 1.0 if pb >= 0 else -1.0
        gth = sg * (dx * apx + dy * apy)  # effect of turning the axis with its owner
        da, db, slack = _branches(cd, sd)
        for ver in range(2):
            on = reach and (ver == 0 or slack < KINK)
            if (not on) and (not fixed):
                continue
            drho = da if ver == 0 else db
            rstart[row] = k
            for which in range(2):
                sq = i if which == 0 else j
                B = body[sq]
                sgn = 1.0 if which == 0 else -1.0
                s0 = start[B]
                c0 = sgn * sg * ax if on else 0.0
                c1 = sgn * sg * ay if on else 0.0
                idx[k] = s0
                val[k] = c0
                k += 1
                idx[k] = s0 + nv
                val[k] = -c0
                k += 1
                idx[k] = s0 + 1
                val[k] = c1
                k += 1
                idx[k] = s0 + 1 + nv
                val[k] = -c1
                k += 1
                if kind[B] == 3:
                    rx = P[sq, 0] - ref[B, 0]
                    ry = P[sq, 1] - ref[B, 1]
                    v = sgn * (sg * ax * (-ry) + sg * ay * rx - drho)
                    if (which == 0 and kb < 2) or (which == 1 and kb >= 2):
                        v -= gth
                    if not on:
                        v = 0.0
                    idx[k] = s0 + 2
                    val[k] = v
                    k += 1
                    idx[k] = s0 + 2 + nv
                    val[k] = -v
                    k += 1
            rhs[row] = (best if ver == 0 else best + slack) if on else 1e30
            ri[row] = i
            rj[row] = j
            row += 1
    for w in range(nwall):
        i = walls[w, 0]
        a = walls[w, 1]
        A = body[i]
        t = P[i, 2]
        c = math.cos(t)
        s = math.sin(t)
        hw = 0.5 * (abs(c) + abs(s))
        da, db, slack = _branches(c, s)
        x = P[i, a]
        for far in range(2):
            reach = (x + hw >= S - 14.0 * r) if far == 1 else (x - hw <= cut)
            if (not reach) and (not fixed):
                continue
            for ver in range(2):
                on = reach and (ver == 0 or slack < KINK)
                if (not on) and (not fixed):
                    continue
                dw = da if ver == 0 else db
                rstart[row] = k
                s0 = start[A]
                sgn = 1.0 if far == 1 else -1.0
                c0 = (sgn if a == 0 else 0.0) if on else 0.0
                c1 = (sgn if a == 1 else 0.0) if on else 0.0
                idx[k] = s0
                val[k] = c0
                k += 1
                idx[k] = s0 + nv
                val[k] = -c0
                k += 1
                idx[k] = s0 + 1
                val[k] = c1
                k += 1
                idx[k] = s0 + 1 + nv
                val[k] = -c1
                k += 1
                if kind[A] == 3:
                    rx = P[i, 0] - ref[A, 0]
                    ry = P[i, 1] - ref[A, 1]
                    if far == 1:
                        lever = -ry if a == 0 else rx
                    else:
                        lever = ry if a == 0 else -rx
                    v = (lever + dw) if on else 0.0
                    idx[k] = s0 + 2
                    val[k] = v
                    k += 1
                    idx[k] = s0 + 2 + nv
                    val[k] = -v
                    k += 1
                if far == 1:
                    idx[k] = 2 * nv
                    val[k] = -1.0 if on else 0.0
                    k += 1
                    b = -(x + hw)
                else:
                    b = x - hw
                rhs[row] = (b if ver == 0 else b + slack) if on else 1e30
                ri[row] = i
                rj[row] = -1 - a - 2 * far
                row += 1
    rstart[row] = k
    return (
        rstart[: row + 1].copy(),
        idx[:k].copy(),
        val[:k].copy(),
        rhs[:row].copy(),
        ri[:row].copy(),
        rj[:row].copy(),
    )


def new_solver():
    h = highspy._Highs()
    h.setOptionValue("threads", 1)
    h.setOptionValue("output_flag", False)
    h.setOptionValue("primal_feasibility_tolerance", 1e-10)
    h.setOptionValue("dual_feasibility_tolerance", 1e-10)
    h.setOptionValue("presolve", "off")
    return h


class Compactor:
    MU = 1e-4  # price of movement
    REACH = 0.14  # candidate contacts are collected this far beyond touching

    def __init__(self, P, tol=1e-3, singles=None, r=0.02):
        self.tol = tol
        self.r = r
        self.free = new_solver()
        self.fix = new_solver()
        self.nsolve = 0
        self.build(P, singles)

    def build(self, P, singles=None):
        P = to_origin(P)
        self.P = P
        self.singles = singles
        self.body, self.kind, self.start, self.size = find_bodies(P, self.tol, singles)
        nb = len(self.kind)
        nv = int(self.kind.sum())
        self.nv = nv
        cand = (
            neighbour_pairs(P, 1.4143 + 2 * self.REACH + 0.05)
            if len(P) > 1
            else np.zeros((0, 2), np.int64)
        )
        self.near = cand
        self.pairs = np.ascontiguousarray(
            cand[self.body[cand[:, 0]] != self.body[cand[:, 1]]]
        )
        S = extent(P)[1]
        w = 0.5 * (np.abs(np.cos(P[:, 2])) + np.abs(np.sin(P[:, 2])))
        m = self.REACH + 0.25
        near_wall = (P[:, :2] - w[:, None] < m) | (P[:, :2] + w[:, None] > S - m)
        self.walls = np.array(
            [(q, a) for a in (0, 1) for q in np.where(near_wall[:, a])[0]], np.int64
        ).reshape(-1, 2)
        ref = body_centres(P, self.body, self.size)
        self.rad = np.zeros(nb)
        np.maximum.at(
            self.rad,
            self.body,
            np.hypot(P[:, 0] - ref[self.body, 0], P[:, 1] - ref[self.body, 1]),
        )
        self.trust = np.empty(nv)
        self.trust_fixed = np.empty(nv)
        weight = np.ones(nv)
        for b in range(nb):
            s = self.start[b]
            self.trust[s] = self.trust[s + 1] = self.r
            self.trust_fixed[s] = self.trust_fixed[s + 1] = 2 * self.r
            if self.kind[b] == 3:
                self.trust[s + 2] = self.r / max(1.0, self.rad[b])
                self.trust_fixed[s + 2] = 0.0
                weight[s + 2] = max(1.0, self.rad[b])
        self.cost = np.concatenate([self.MU * weight, self.MU * weight, [1.0]])
        self.basis = {id(self.free): None, id(self.fix): None}
        self.anchor = P[:, :2].copy()

    def stale(self, P):
        return bool(np.abs(P[:, :2] - self.anchor).max() > 0.85 * self.REACH)

    def _solve(self, h, P, trust, S, width, duals=False):
        ref = body_centres(P, self.body, self.size)
        st, idx, val, rhs, ri, rj = lp_rows(
            P,
            self.body,
            ref,
            self.start,
            self.kind,
            self.pairs,
            self.walls,
            self.nv,
            self.r,
            S,
            True,
        )
        nv = self.nv
        m = highspy.HighsLp()
        m.num_col_ = 2 * nv + 1
        m.num_row_ = len(rhs)
        m.col_cost_ = self.cost
        m.col_lower_ = np.concatenate([np.zeros(2 * nv), [S - width]])
        m.col_upper_ = np.concatenate([trust, trust, [S + width]])
        m.row_lower_ = np.full(len(rhs), -INF)
        m.row_upper_ = np.minimum(rhs, INF)
        m.a_matrix_.format_ = highspy.MatrixFormat.kRowwise
        m.a_matrix_.start_ = st
        m.a_matrix_.index_ = idx
        m.a_matrix_.value_ = val
        self.nsolve += 1
        key = id(h)
        for attempt in range(2):
            h.passModel(m)
            warm = attempt == 0 and self.basis[key] is not None
            if warm:
                h.setBasis(self.basis[key])
            h.setOptionValue("simplex_iteration_limit", 3000 if warm else 2000000)
            h.setOptionValue("time_limit", 1.0 if warm else 60.0)
            h.run()
            if h.getModelStatus() == highspy.HighsModelStatus.kOptimal:
                break
            h.clearSolver()
            self.basis[key] = (
                None  # a stale basis can stall the simplex: one cold retry
            )
        else:
            return None
        self.basis[key] = h.getBasis()
        sol = h.getSolution()
        z = np.array(sol.col_value)
        return (
            z[:nv] - z[nv : 2 * nv],
            z[2 * nv],
            ref,
            (-np.array(sol.row_dual) if duals else None),
            ri,
            rj,
        )

    def direction(self, P, S, scale=1.0, duals=False):
        return self._solve(
            self.free, P, self.trust * scale, S, 8 * self.r * scale, duals
        )

    def repair(self, Q, scale=1.0):
        S = extent(Q)[1]
        out = self._solve(self.fix, Q, self.trust_fixed * scale, S, 16 * self.r * scale)
        if out is None:
            return None
        Q2 = move_bodies(Q, self.body, out[2], self.start, self.kind, out[0])
        lo, hi = extent(Q2)
        return Q2, hi, max(-min_gap_over(Q2, self.near), -lo)

    def improve(self, P, S, alpha, scale, tol=1e-11):
        d = self.direction(P, S, scale)
        if d is None:
            return None
        x, pred, ref = d[0], d[1], d[2]
        if S - pred < tol:
            return "stationary"
        while alpha > 2e-3:
            out = self.repair(
                move_bodies(P, self.body, ref, self.start, self.kind, alpha * x), scale
            )
            if out is not None and out[2] < 2e-9 and out[1] < S - tol:
                return out[0], out[1], alpha
            alpha *= 0.4
        return None

    def compact(self, P=None, max_iter=400, patience=6, trace=None):
        P = self.P if P is None else to_origin(P)
        if P.shape[0] != self.P.shape[0]:
            self.build(P)
        elif self.stale(P):
            self.build(P, self.singles)
        S = extent(P)[1]
        alpha = 1.0
        scale = 1.0
        fails = 0
        for it in range(max_iter):
            out = self.improve(P, S, alpha, scale)
            if isinstance(out, str):
                break
            if out is None:
                if alpha < 1.0:
                    alpha = 1.0
                else:
                    scale *= 0.2
                    fails += 1
                    if fails >= patience:
                        break
                continue
            P, S, a = out
            if trace is not None:
                trace.append(S)
            alpha = min(1.0, a * 2.5)
            scale = min(1.0, scale * 2.0)
            if self.stale(P):
                self.build(P, self.singles)
        self.P = P
        lo, _hi = extent(P)
        return P, S, max(-min_gap_over(P, self.near), -lo)


@njit(cache=True)
def _energy(X, pairs, S, G, free):
    # sum of squared overlap depths over pairs with a free member, plus wall terms; gradient in G
    n = X.shape[0] // 3
    E = 0.0
    for i in range(3 * n):
        G[i] = 0.0
    for p in range(pairs.shape[0]):
        i = pairs[p, 0]
        j = pairs[p, 1]
        dx = X[3 * j] - X[3 * i]
        dy = X[3 * j + 1] - X[3 * i + 1]
        if dx * dx + dy * dy > 2.0:
            continue
        ti = X[3 * i + 2]
        tj = X[3 * j + 2]
        ci = math.cos(ti)
        si = math.sin(ti)
        cj = math.cos(tj)
        sj = math.sin(tj)
        d = tj - ti
        cd = math.cos(d)
        sd = math.sin(d)
        r = 0.5 * (abs(cd) + abs(sd))
        best = -1e9
        kb = 0
        pb = 0.0
        for k in range(4):
            if k == 0:
                ax = ci
                ay = si
            elif k == 1:
                ax = -si
                ay = ci
            elif k == 2:
                ax = cj
                ay = sj
            else:
                ax = -sj
                ay = cj
            pr = dx * ax + dy * ay
            g = abs(pr) - 0.5 - r
            if g > best:
                best = g
                kb = k
                pb = pr
        if best >= 0:
            continue
        v = -best
        E += v * v
        if kb == 0:
            ax = ci
            ay = si
            apx = -si
            apy = ci
        elif kb == 1:
            ax = -si
            ay = ci
            apx = -ci
            apy = -si
        elif kb == 2:
            ax = cj
            ay = sj
            apx = -sj
            apy = cj
        else:
            ax = -sj
            ay = cj
            apx = -cj
            apy = -sj
        sg = 1.0 if pb >= 0 else -1.0
        drd = 0.5 * (-sd * (1.0 if cd >= 0 else -1.0) + cd * (1.0 if sd >= 0 else -1.0))
        f = -2 * v
        G[3 * j] += f * sg * ax
        G[3 * j + 1] += f * sg * ay
        G[3 * i] -= f * sg * ax
        G[3 * i + 1] -= f * sg * ay
        gth = sg * (dx * apx + dy * apy)
        if kb < 2:
            G[3 * i + 2] += f * gth
        else:
            G[3 * j + 2] += f * gth
        G[3 * j + 2] -= f * drd
        G[3 * i + 2] += f * drd
    for i in range(n):
        if not free[i]:
            continue
        t = X[3 * i + 2]
        c = math.cos(t)
        s = math.sin(t)
        w = 0.5 * (abs(c) + abs(s))
        dw = 0.5 * (-s * (1.0 if c >= 0 else -1.0) + c * (1.0 if s >= 0 else -1.0))
        for a in range(2):
            x = X[3 * i + a]
            v = w - x
            if v > 0:
                E += v * v
                G[3 * i + a] -= 2 * v
                G[3 * i + 2] += 2 * v * dw
            v = x + w - S
            if v > 0:
                E += v * v
                G[3 * i + a] += 2 * v
                G[3 * i + 2] += 2 * v * dw
    for i in range(n):
        if not free[i]:
            G[3 * i] = 0.0
            G[3 * i + 1] = 0.0
            G[3 * i + 2] = 0.0
    return E


@njit(cache=True)
def _pairs_with_free(P, free, cut):
    n = P.shape[0]
    out = np.empty((n * 40 + 8, 2), np.int64)
    k = 0
    for i in range(n):
        for j in range(i + 1, n):
            if not (free[i] or free[j]):
                continue
            dx = P[j, 0] - P[i, 0]
            dy = P[j, 1] - P[i, 1]
            if dx * dx + dy * dy < cut * cut and k < out.shape[0]:
                out[k, 0] = i
                out[k, 1] = j
                k += 1
    return out[:k].copy()


@njit(cache=True)
def relax(P, free, S, maxiter=400, etol=1e-19, m=8):
    # L-BFGS with backtracking, compiled end to end.  Frozen squares never move, and pairs of
    # frozen squares are ignored, so a jammed surrounding cannot keep the energy from reaching zero.
    n = P.shape[0]
    pairs = _pairs_with_free(P, free, 2.3)
    N = 3 * n
    X = P.copy().reshape(-1)
    G = np.zeros(N)
    Gn = np.zeros(N)
    Xn = np.zeros(N)
    D = np.zeros(N)
    Sh = np.zeros((m, N))
    Yh = np.zeros((m, N))
    rho = np.zeros(m)
    al = np.zeros(m)
    E = _energy(X, pairs, S, G, free)
    hist = 0
    head = 0
    for it in range(maxiter):
        if E < etol:
            break
        for k in range(N):
            D[k] = -G[k]
        for q in range(hist):
            idx = (head - 1 - q) % m
            a = 0.0
            for k in range(N):
                a += Sh[idx, k] * D[k]
            a *= rho[idx]
            al[idx] = a
            for k in range(N):
                D[k] -= a * Yh[idx, k]
        if hist > 0:
            idx = (head - 1) % m
            yy = 0.0
            sy = 0.0
            for k in range(N):
                yy += Yh[idx, k] * Yh[idx, k]
                sy += Sh[idx, k] * Yh[idx, k]
            if yy > 0:
                for k in range(N):
                    D[k] *= sy / yy
        else:
            for k in range(N):
                D[k] *= 0.5
        for q in range(hist - 1, -1, -1):
            idx = (head - 1 - q) % m
            b = 0.0
            for k in range(N):
                b += Yh[idx, k] * D[k]
            b *= rho[idx]
            for k in range(N):
                D[k] += Sh[idx, k] * (al[idx] - b)
        gd = 0.0
        for k in range(N):
            gd += G[k] * D[k]
        if gd >= 0:
            for k in range(N):
                D[k] = -G[k]
            gd = 0.0
            for k in range(N):
                gd -= G[k] * G[k]
            hist = 0
            if gd == 0:
                break
        dm = 0.0
        for k in range(N):
            dm = max(dm, abs(D[k]))
        t = 1.0 if dm <= 0.2 else 0.2 / dm
        ok = False
        for ls in range(25):
            for k in range(N):
                Xn[k] = X[k] + t * D[k]
            En = _energy(Xn, pairs, S, Gn, free)
            if En <= E + 1e-4 * t * gd:
                ok = True
                break
            t *= 0.5
        if not ok:
            break
        sy = 0.0
        for k in range(N):
            Sh[head, k] = Xn[k] - X[k]
            Yh[head, k] = Gn[k] - G[k]
            sy += Sh[head, k] * Yh[head, k]
        if sy > 1e-30:
            rho[head] = 1.0 / sy
            head = (head + 1) % m
            hist = min(hist + 1, m)
        for k in range(N):
            X[k] = Xn[k]
            G[k] = Gn[k]
        E = En
    return X.reshape(n, 3).copy(), E


@njit(cache=True)
def _pairs_of(P, moved, is_moved, reach):
    n = P.shape[0]
    out = np.empty((moved.shape[0] * 48 + 8, 2), np.int64)
    k = 0
    for a in range(moved.shape[0]):
        i = moved[a]
        for j in range(n):
            if j == i or (is_moved[j] and j < i):
                continue
            dx = P[j, 0] - P[i, 0]
            dy = P[j, 1] - P[i, 1]
            if dx * dx + dy * dy < reach * reach and k < out.shape[0]:
                out[k, 0] = i
                out[k, 1] = j
                k += 1
    return out[:k].copy()


class LocalLP:
    # the min-side LP of one jammed packing, kept loaded; evaluate() swaps only the rows of moved squares
    def __init__(self, C):
        self.C = C
        P = C.P
        nv = C.nv
        self.P = P
        self.S = extent(P)[1]
        self.nv = nv
        n = P.shape[0]
        self.ref = body_centres(P, C.body, C.size)
        every = np.array([(q, a) for a in (0, 1) for q in range(n)], np.int64)
        st, idx, val, rhs, ri, rj = lp_rows(
            P, C.body, self.ref, C.start, C.kind, C.pairs, every, nv, C.r, self.S, False
        )
        self.nrow = len(rhs)
        self.rhs = rhs
        self.ri = ri
        self.rj = rj
        rows_of = [[] for _ in range(n)]
        for q in range(self.nrow):
            rows_of[ri[q]].append(q)
            if rj[q] >= 0:
                rows_of[rj[q]].append(q)
        self.rows_of = [np.array(v, np.int32) for v in rows_of]
        h = new_solver()
        m = highspy.HighsLp()
        m.num_col_ = 2 * nv + 1
        m.num_row_ = self.nrow
        m.col_cost_ = C.cost
        m.col_lower_ = np.concatenate([np.zeros(2 * nv), [self.S - 8 * C.r]])
        m.col_upper_ = np.concatenate([C.trust, C.trust, [self.S + 8 * C.r]])
        m.row_lower_ = np.full(self.nrow, -INF)
        m.row_upper_ = rhs
        m.a_matrix_.format_ = highspy.MatrixFormat.kRowwise
        m.a_matrix_.start_ = st
        m.a_matrix_.index_ = idx
        m.a_matrix_.value_ = val
        h.passModel(m)
        h.run()
        self.h = h
        self.ok = h.getModelStatus() == highspy.HighsModelStatus.kOptimal
        self.base = h.getBasis() if self.ok else None
        sol = h.getSolution()
        self.lam = -np.array(sol.row_dual) if self.ok else np.zeros(self.nrow)
        self.is_moved = np.zeros(n, np.bool_)

    def loads(self):
        load = np.zeros(self.P.shape[0])
        for q in np.where(self.lam > 1e-9)[0]:
            load[self.ri[q]] += self.lam[q]
            if self.rj[q] >= 0:
                load[self.rj[q]] += self.lam[q]
        return load

    def evaluate(self, Q, moved):
        C = self.C
        h = self.h
        nv = self.nv
        moved = np.asarray(moved, np.int64)
        old = np.unique(np.concatenate([self.rows_of[i] for i in moved])).astype(
            np.int32
        )
        self.is_moved[:] = False
        self.is_moved[moved] = True
        pairs = _pairs_of(Q, moved, self.is_moved, 1.4143 + 6 * C.r + 1e-3)
        pairs = pairs[C.body[pairs[:, 0]] != C.body[pairs[:, 1]]]
        walls = np.array([(q, a) for a in (0, 1) for q in moved], np.int64)
        st, idx, val, rhs, _, _ = lp_rows(
            Q, C.body, self.ref, C.start, C.kind, pairs, walls, nv, C.r, self.S, False
        )
        k = len(rhs)
        for row in old:
            h.changeRowBounds(int(row), -INF, INF)
        if k:
            h.addRows(k, np.full(k, -INF), rhs, len(idx), st[:-1], idx, val)
        h.setOptionValue("simplex_iteration_limit", 4000)
        h.run()
        sig = (
            h.getSolution().col_value[2 * nv]
            if h.getModelStatus() == highspy.HighsModelStatus.kOptimal
            else None
        )
        if k:
            h.deleteRows(k, np.arange(self.nrow, self.nrow + k, dtype=np.int32))
        for row in old:
            h.changeRowBounds(int(row), -INF, float(self.rhs[row]))
        h.setBasis(self.base)
        return sig


class Hopper:
    def __init__(self, P, seed=0, tol=1e-3):
        self.rng = np.random.default_rng(seed)
        self.tol = tol
        self.stats = {"trials": 0, "fit": 0, "promising": 0, "wins": 0}
        self.clock = {"relax": 0.0, "local_lp": 0.0, "compact": 0.0, "reset": 0.0}
        self.history = []
        self.t0 = time.time()
        self.reset(to_origin(P))

    def reset(self, P):
        t = time.perf_counter()
        body, _kind, _start, size = find_bodies(P, self.tol)
        # loose: squares not welded into a bar or the grid, plus their neighbours in bars of up to 12 squares,
        # so that the last squares of a bar at a band end can be re-packed too
        core = size[body] <= 2
        free_ = core.copy()
        for i, j in neighbour_pairs(np.ascontiguousarray(P), 1.45):
            if core[i] and size[body[j]] <= 12:
                free_[j] = True
            if core[j] and size[body[i]] <= 12:
                free_[i] = True
        loose = np.where(free_)[0]
        self.C = Compactor(P, self.tol, singles=loose)
        self.P = self.C.P
        self.S = extent(self.P)[1]
        self.loose = np.zeros(len(P), bool)
        self.loose[loose] = True
        self.L = LocalLP(self.C)
        self.w = (
            np.maximum(
                np.nan_to_num(self.L.loads(), nan=0.0, posinf=0.0, neginf=0.0), 0.0
            )
            * self.loose
        )
        tilts = fold(self.P[:, 2])
        tilts = tilts[np.abs(tilts) > 0.02]
        self.palette = np.concatenate([[0.0], np.unique(np.round(tilts, 3))[:8]])
        self.cen = body_centres(self.P, self.C.body, self.C.size)
        self.C.direction(self.P, self.S)
        self.C.repair(self.P)  # bases of the jammed state
        self.warm = dict(self.C.basis)
        self.history.append((time.time() - self.t0, self.S))
        self.clock["reset"] += time.perf_counter() - t

    def applicable(self):
        return bool(self.L.ok and np.isfinite(self.w).all() and self.w.sum() > 0)

    def trial(self):
        rng = self.rng
        P = self.P
        S = self.S
        C = self.C
        self.stats["trials"] += 1
        i0 = rng.choice(len(P), p=self.w / self.w.sum())
        c0 = P[i0, :2] + rng.normal(0, 0.4, 2)
        rho = rng.uniform(1.0, 2.3)
        d = np.hypot(P[:, 0] - c0[0], P[:, 1] - c0[1])
        cluster = np.where((d < rho) & self.loose)[0]
        if len(cluster) == 0 or len(cluster) > 9:
            return False
        near = np.where(d < rho + 1.5)[0]
        ring = np.where((d >= rho + 1.5) & (d < rho + 3.9))[0]
        sub = np.concatenate([near, ring])
        free = np.zeros(len(sub), np.bool_)
        free[: len(near)] = self.loose[near] | (d[near] < rho)
        Q = P.copy()
        room = rng.random() < 0.6
        if room:
            eta = rng.uniform(0.03, 0.12)
            axis = int(rng.integers(2))
            up = self.cen[C.body, axis] > c0[axis] + rng.uniform(-1.0, 1.0)
            Q[up, axis] += eta
            if min_gap_over(Q, C.near) < -1e-9:
                return False
        for i in cluster:
            Q[i, :2] += rng.normal(0, 0.12 if rng.random() < 0.5 else 0.3, 2)
            u = rng.random()
            if u < 0.35:
                pass
            elif u < 0.6:
                Q[i, 2] = rng.choice(self.palette)
            elif u < 0.8:
                Q[i, 2] += rng.normal(0, 0.05)
            else:
                Q[i, 2] = rng.uniform(-0.78, 0.78)
        t = time.perf_counter()
        R, E = relax(Q[sub], free, S + (eta if room else 0.0) + 1e-9, 250, 1e-16)
        if E <= 1e-14 and room:
            Q[near] = R[: len(near)]
            Q[up, axis] -= eta
            R, E = relax(Q[sub], free, S + 1e-9, 250, 1e-16)
        self.clock["relax"] += time.perf_counter() - t
        if E > 1e-14:
            return False
        Q[near] = R[: len(near)]
        shift = np.abs(Q[near] - P[near]).max(axis=1)
        if shift.max() < 1e-3:
            return False
        Q[near[shift <= 1e-9]] = P[near[shift <= 1e-9]]
        self.stats["fit"] += 1
        t = time.perf_counter()
        pred = self.L.evaluate(Q, near[shift > 1e-9])
        self.clock["local_lp"] += time.perf_counter() - t
        if pred is None or pred > S - 2e-8:
            return False
        self.stats["promising"] += 1
        t = time.perf_counter()
        C.basis = dict(self.warm)
        Q2, S2, ov = C.compact(Q, max_iter=60, patience=1)
        self.clock["compact"] += time.perf_counter() - t
        if ov > 2e-9 or S2 > S - 1e-8:
            if not np.array_equal(C.anchor, self.P[:, :2]):
                C.build(self.P, np.where(self.loose)[0])
            C.P = self.P
            return False
        self.stats["wins"] += 1
        self.reset(Q2)
        return True

    def run(self, seconds):
        # applicable() is re-checked after every trial: a win re-computes the force weights, and a packing
        # can come out of it with no loose square left carrying force
        t = time.time()
        while time.time() - t < seconds and self.applicable():
            self.trial()
        return self.P, self.S


@njit(cache=True)
def min_gap_strict(P):
    # smallest gap, not counting exact contacts of upright squares on half-integer coordinates
    n = P.shape[0]
    m = 1e9
    for i in range(n):
        hi = (P[i, 0] * 2.0 == math.floor(P[i, 0] * 2.0)) and (
            P[i, 1] * 2.0 == math.floor(P[i, 1] * 2.0)
        )
        for j in range(i + 1, n):
            dx = P[j, 0] - P[i, 0]
            dy = P[j, 1] - P[i, 1]
            if dx * dx + dy * dy < 2.0000001:
                hj = (P[j, 0] * 2.0 == math.floor(P[j, 0] * 2.0)) and (
                    P[j, 1] * 2.0 == math.floor(P[j, 1] * 2.0)
                )
                if P[i, 2] == 0.0 and P[j, 2] == 0.0 and hi and hj:
                    g = max(abs(dx), abs(dy)) - 1.0
                    if g >= 0:
                        continue
                else:
                    g = pair_gap(P[i, 0], P[i, 1], P[i, 2], P[j, 0], P[j, 1], P[j, 2])
                m = min(m, g)
    return m


def open_contacts(P, target=3e-12):
    P = np.array(P, dtype=np.float64)
    a = fold(P[:, 2])
    a[np.abs(a) < 1e-15] = 0.0
    P[:, 2] = a
    C = corners(P)
    P[:, 0] -= C[:, :, 0].min()
    P[:, 1] -= C[:, :, 1].min()
    for _ in range(60):
        g = min_gap_strict(P)
        if g >= target:
            return P
        lam = (target - g) * 1.5 + 1e-13
        P[:, 0] *= 1 + lam
        P[:, 1] *= 1 + lam
    raise RuntimeError("could not open contacts")
