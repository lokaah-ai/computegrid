"""Replay the CPU workload adapted from Rogue Scientist. See LICENSE-MIT."""

import argparse
import csv
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOCAL = HERE.parent / ".local"
METRIC = LOCAL / "metric.py"
SHA256 = "abce6231e3eda28d040455e651bfe3578bce31bb69449c99f67f0b82a4a6c56b"
URL = "https://www.kaggle.com/api/v1/kernels/pull/metric/squares-in-squares"


def checked(source):
    if hashlib.sha256(source).hexdigest() != SHA256:
        raise SystemExit(
            "Metric checksum mismatch. Supply the original v20 code in .local/metric.py."
        )
    return source


def fetch_metric():
    raw = subprocess.check_output(
        ["curl", "-q", "-fsSL", "--proto", "=https", "--max-time", "60", URL]
    )
    notebook = json.loads(json.loads(raw)["blob"]["source"])
    cells = [
        "".join(c["source"]) for c in notebook["cells"] if c["cell_type"] == "code"
    ]
    code = checked(("\n".join(cells).rstrip() + "\n").encode())
    LOCAL.mkdir(exist_ok=True)
    METRIC.write_bytes(code)
    print("Verified Kaggle v20 and saved .local/metric.py")


def score(rows):
    floats = [
        dict(row, **{k: repr(float(row[k])) for k in ("x", "y", "angle")})
        for row in rows
    ]
    results = [
        metric.evaluate_single_puzzle(len(rows), data) for data in (rows, floats)
    ]
    if all(r[3] == "ok" for r in results):
        return [r[1] for r in results]
    return None


class Trial:
    def __init__(self, n):
        self.n = n
        with (HERE / "layouts.csv").open() as f:
            rows = [row for row in csv.DictReader(f) if int(row["n"]) == n]
        scores = score(rows)
        if len(rows) != n or not scores:
            raise ValueError(f"Invalid starting layout for {n}")
        self.baseline = min(scores)
        self.x = engine.to_origin(
            np.array([[r["x"], r["y"], r["angle"]] for r in rows], dtype=float)
        )
        self.side = self.best = engine.side(self.x)
        self.gain = 0.0
        self.candidate = None

    def save(self, points):
        if engine.side(points) > self.side + 1e-8:
            return
        points = engine.open_contacts(points)
        if engine.side(points) > self.side - 1e-10:
            return
        rows = [
            {
                "n": self.n,
                "square_id": i,
                "x": repr(float(x)),
                "y": repr(float(y)),
                "angle": repr(float(a)),
            }
            for i, (x, y, a) in enumerate(points)
        ]
        scores = score(rows)
        if scores:
            gain = self.baseline - max(scores)
            if gain >= 1e-12 and gain > self.gain:
                self.gain, self.candidate = gain, rows

    def run(self, config):
        if not math.isclose(
            self.baseline, float(config["replay_baseline"]), rel_tol=0, abs_tol=1e-14
        ):
            raise ValueError(f"Baseline mismatch for {self.n}")
        method, seed = config["method"], int(config["seed"])
        radius, penalty, threshold = (
            float(config[k]) for k in ("radius", "penalty", "threshold")
        )
        rng = np.random.default_rng(seed)
        steps = 0
        start = time.monotonic()
        if method == "hop":
            hopper = engine.Hopper(self.x, seed=seed, tol=radius)
        while time.monotonic() - start < 14:
            if method == "lp":
                self.x = self.x[rng.permutation(self.n)].copy()
                linear.tighten(self, radius, penalty, threshold)
            elif method == "hop":
                if not hopper.applicable():
                    break
                hopper.trial()
                if hopper.S < self.side - 1e-9:
                    self.save(hopper.P.copy())
            else:
                raise ValueError(method)
            steps += 1
        report = {
            "n": self.n,
            "method": method,
            "iterations": steps,
            "seconds": round(time.monotonic() - start, 2),
            "baseline": self.baseline,
            "gain": self.gain,
            "candidate": self.candidate,
        }
        output = LOCAL / f"result-{self.n}.json"
        output.write_text(json.dumps(report, allow_nan=False) + "\n")
        print(
            json.dumps({k: v for k, v in report.items() if k != "candidate"}),
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", help="a square count, all, or fetch-metric")
    case = parser.parse_args().case
    if case == "fetch-metric":
        try:
            fetch_metric()
        except (
            OSError,
            subprocess.CalledProcessError,
            KeyError,
            ValueError,
            TypeError,
        ) as error:
            raise SystemExit(
                "Could not retrieve the v20 scoring notebook. See SOURCES.md for local setup."
            ) from error
        sys.exit()
    with (HERE.parent / "results/trials.csv").open() as f:
        configs = {r["n"]: r for r in csv.DictReader(f)}
    if case == "all":
        for n in configs:
            subprocess.run([sys.executable, __file__, n], check=True)
        sys.exit()
    if case not in configs:
        parser.error("Choose a size from results/trials.csv")
    if not METRIC.is_file():
        parser.error(
            "Missing .local/metric.py. See the README before using fetch-metric."
        )
    source = checked(METRIC.read_bytes())
    for var in (
        "OPENBLAS_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "MKL_NUM_THREADS",
        "OMP_NUM_THREADS",
        "NUMBA_NUM_THREADS",
    ):
        os.environ[var] = "1"
    os.environ["NUMBA_CACHE_DIR"] = str(LOCAL / "jit")
    import engine
    import linear
    import numpy as np

    metric = types.ModuleType("metric")
    sys.modules["metric"] = metric
    # Execute only the verified bytes. A path import could load a stale bytecode cache.
    exec(compile(source, str(METRIC), "exec"), metric.__dict__)  # noqa: S102
    Trial(int(case)).run(configs[case])
