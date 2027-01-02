"""Check the recorded comparison and build a local, self-contained timeline."""

import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LAYOUT_SHA = "c4f738f5b0d4ff68f176d1e4090545769c534ecfd7ba89406fd3d9a5ba4f398b"
PROVIDERS = {
    "kaggle": "Kaggle",
    "colab": "Google Colab",
    "modal": "Modal",
    "huggingface": "Hugging Face",
    "lightning": "Lightning AI",
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def main():
    rows = read_csv("results/trials.csv")
    timing = json.loads((ROOT / "results/timing.json").read_text())
    jobs = timing["providers"]
    sizes = {int(row["n"]) for row in rows}
    require(
        len(sizes) == len(rows) == 15 and set(jobs) == set(PROVIDERS), "Incomplete run"
    )
    require(
        {int(r["n"]) for r in read_csv("workload/credits.csv")} == sizes,
        "Missing credits",
    )
    data = (ROOT / "workload/layouts.csv").read_bytes().replace(b"\r\n", b"\n")
    require(hashlib.sha256(data).hexdigest() == LAYOUT_SHA, "Public layouts changed")
    layouts = {n: [] for n in sizes}
    for row in read_csv("workload/layouts.csv"):
        layouts[int(row["n"])].append([float(row[k]) for k in ("x", "y", "angle")])
    intervals = []
    view = []
    for provider, name in PROVIDERS.items():
        job = jobs[provider]
        group = [row for row in rows if row["provider"] == provider]
        require(
            job["released"]
            and job["submit_s"]
            <= job["ready_s"]
            <= timing["shared_start_s"]
            < job["retrieved_s"],
            f"Check {name} job",
        )
        require(
            [int(r["offset_s"]) for r in group] == [0, 24, 48], f"Check {name} schedule"
        )
        last = -math.inf
        for r in group:
            n = int(r["n"])
            start, a, b, end = (
                float(r[k])
                for k in ("start_s", "search_start_s", "search_end_s", "end_s")
            )
            require(last <= start <= a < b <= end, f"Check {name} intervals")
            last = end
            require(
                0 <= float(r["modal_start_s"]) < float(r["modal_end_s"]),
                "Invalid Modal interval",
            )
            require(
                len(layouts[n]) == n and r["method"] in ("lp", "hop"), f"Check case {n}"
            )
            exact = n not in (530, 738)
            require(
                r["layout"] == ("exact" if exact else "public substitute")
                and (float(r["baseline"]) == float(r["replay_baseline"])) == exact,
                f"Check layout {n}",
            )
            require(
                float(r["gain"]) == float(r["modal_gain"]) == 0,
                f"Unexpected gain for {n}",
            )
            intervals.append((a, b))
            view.append(
                {
                    "provider": name,
                    "n": n,
                    "start": a,
                    "duration": b - a,
                    "method": r["method"],
                    "iterations": int(r["iterations"]),
                    "exact": exact,
                    "points": layouts[n],
                    "side": (1 + float(r["replay_baseline"])) * math.sqrt(n),
                }
            )
    # Trials on one provider never overlap. Five active intervals mean five providers.
    ticks = sorted(t for ab in intervals for t in ab)
    overlap = sum(
        ticks[i + 1] - x
        for i, x in enumerate(ticks[:-1])
        if sum(a <= x < b for a, b in intervals) == 5
    )
    require(round(overlap, 2) == 27.46, "Overlap differs from the published run")
    print("15 searches on 5 providers. No recorded gain in either run.")
    print("13 original layouts and 2 public substitutes (530, 738).")
    print(f"Estimated five-way overlap: {overlap:.2f} s")
    elapsed = max(j["retrieved_s"] for j in jobs.values()) - min(
        j["submit_s"] for j in jobs.values()
    )
    for label, prefix, total in [
        ("Modal only", "modal_", timing["modal_elapsed_s"]),
        ("Five providers", "", elapsed),
    ]:
        span = max(float(r[prefix + "end_s"]) for r in rows) - min(
            float(r[prefix + "start_s"]) for r in rows
        )
        count = sum(int(r[prefix + "iterations"]) for r in rows)
        expected = (105.66, 131.37, 7556) if prefix else (74.40, 235.51, 6257)
        require(
            (round(span, 2), round(total, 2), count) == expected,
            f"Check {label} totals",
        )
        print(
            f"{label}: {span:.2f} s solver span, {total:.2f} s end to end, {count:,} iterations"
        )
    print(
        f"Five providers took {elapsed - timing['modal_elapsed_s']:.2f} s longer end to end."
    )
    template = (ROOT / "timeline.html").read_text(encoding="utf-8")
    output = ROOT / ".local/timeline.html"
    output.parent.mkdir(exist_ok=True)
    output.write_text(
        template.replace("/*TRIALS*/[]", json.dumps(view, separators=(",", ":"))),
        encoding="utf-8",
    )
    print("Open .local/timeline.html in a browser.")


if __name__ == "__main__":
    main()
