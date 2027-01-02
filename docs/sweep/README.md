# How much time did a second worker save?

[ComputeGrid](../../README.md#live-experiment) · 2 January 2027 · [22-second replay](../media/sweep.mp4)

**77.65 seconds on this batch.** We wanted to know which of 12 random forest settings read handwritten digits most accurately. We ran the whole batch twice so we could measure the difference.

| Run | Hugging Face CPU Basic | Modal CPU sandbox | Time to all results |
| --- | --- | --- | ---: |
| Sequential | Trials 1 through 12 in order | Idle | 207.39 s |
| Parallel | 1, 3, 5, 8, 10, 12 | 2, 4, 6, 7, 9, 11 | 129.74 s |

Each worker ran one trial at a time. Modal returned its six results 64.67 seconds into the parallel run. We still had to wait for Hugging Face. The last result arrived at 129.74 seconds.

[See the eight provider checks and assignments](../placement.csv). The `digits` rows cover the parallel run. Each number identifies one trial in the [leaderboard](leaderboard.csv). The `squares` rows use puzzle sizes instead.

## Try two trials on your CPU

From the root of a [local copy of ComputeGrid](https://github.com/lokaah-ai/computegrid), run this with [uv](https://docs.astral.sh/uv/getting-started/installation/). It can download Python and the listed packages. The images come with scikit-learn. Neither trial needs a cloud account.

```sh
uv run --python 3.11 --with-requirements docs/sweep/requirements.txt python docs/sweep/study.py 3 9
```

Look for the two lines containing `"event":"result"`. Compare `correct` out of `total`. Each model uses 400 trees and considers 16 features per split. Only the depth limit changes.

| Trial | Maximum depth | Correct in the cloud runs | Validation accuracy |
| --- | ---: | ---: | ---: |
| 3 | 5 | 3,367 of 3,594 | 93.68% |
| 9 | 12 | 3,518 of 3,594 | 97.89% |

The deeper model got **151 more predictions right**. Omit `3 9` to train all 12 settings. To try the same pair across providers, use the [planning prompt](../../README.md#try-your-first-experiment).

Fresh training can give slightly different results. When we retrained all 12 settings on an Apple silicon Mac with Python 3.11.15, the data, folds and package versions matched the cloud study. We saw 38 different predictions out of 43,128. Trial 9 still won, and both counts in the table stayed the same. The [offline check](#check-the-numbers-offline) compares the two saved cloud runs.

## What the clock measured

We used one monotonic clock on the submitting computer. Each timer started just before the first submission and stopped when we saved the last output. That includes queueing, startup, dependency installation, training, prediction, polling and retrieval. Discovery, planning, verification and final shutdown checks were outside the timer.

We saved 207.391067 − 129.742979 = **77.648088 seconds**, or **37.4%** of the sequential wait. This was one comparison, with the sequential run first. The workers differed in speed. Hardware, queue times and setup can all change the result.

The replay compresses the parallel run into 6.6 seconds. The numbered tiles follow the start and finish times recorded by each worker. The two workers were fitting models or making predictions simultaneously for about 35.37 seconds according to their clocks. We did not measure clock skew. The savings above use only the submitting computer’s clock.

## Which settings won?

[Trial 9](leaderboard.csv) used 400 trees, a maximum depth of 12 and 16 candidate features per split. It got 3,518 of 3,594 predictions right (97.89%). Trial 12 removed the depth limit and got 3,517 right (97.86%). A one-prediction lead is a good reason to check both on new data before choosing a model.

We used the 1,797 images in scikit-learn’s digits dataset. Every setting used the same two repetitions of stratified five-fold cross-validation, with shuffle seeds 42 and 43. Each image received one prediction per repetition from a model trained without that image. These are validation scores. We did not test the winner on a separate holdout.

The [program](study.py) tried four depth limits (5, 8, 12 and unlimited) and three feature counts (4, 8 and 16). All workers used one training thread, Python 3.11 and the same [package versions](requirements.txt). Both runs produced identical predictions for every setting.

## What did it cost?

We observed **$0 in extra charges**. The Hugging Face prepaid grant decreased by about $0.001336 across both runs. This is an account-wide change. Modal reported $0.00285408 in usage for the app and $0 billed to the workspace after credits and allowances. These figures reflect the provider reports at the [recorded check time](results.json). Billing can lag.

Both Hugging Face jobs completed. The Modal sandbox exited successfully, the app stopped and its task count reached zero. We created no persistent volumes.

## Check the numbers offline

From the repository root, run this with Python 3. It reads only the saved [timings](results.json) and [predictions](predictions.json). Each prediction string follows the dataset’s image order.

```sh
python3 - <<'PY'
import json
from pathlib import Path

folder = Path("docs/sweep")
workers = json.loads((folder / "results.json").read_text())["workers"]
data = json.loads((folder / "predictions.json").read_text())
one = workers["serial"]
pair = [workers["hf"], workers["modal"]]
serial = one["retrieved_s"] - one["submit_s"]
parallel = max(w["retrieved_s"] for w in pair) - min(w["submit_s"] for w in pair)
print(f"Saved {serial - parallel:.2f} s ({100 * (serial - parallel) / serial:.1f}%)")

assert data["sequential"] == data["parallel"]
labels = data["labels"] * 2
scores = {}
for trial, repeats in data["parallel"].items():
    digits = "".join(repeats)
    assert len(digits) == len(labels)
    scores[int(trial)] = sum(a == b for a, b in zip(digits, labels))
assert set(scores) == set(range(1, 13))
best = max(scores, key=scores.get)
print(f"{len(scores) * len(labels):,} matching predictions")
print(f"Trial {best} won with {scores[best]} of {len(labels)} correct")
PY
```

```text
Saved 77.65 s (37.4%)
43,128 matching predictions
Trial 9 won with 3518 of 3594 correct
```

Data and sample images come from E. Alpaydin and C. Kaynak’s [Optical Recognition of Handwritten Digits](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits), via scikit-learn, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The replay colors and enlarges four images.

[Earlier experiment comparing CPU and GPU predictions](../experiment/README.md)
