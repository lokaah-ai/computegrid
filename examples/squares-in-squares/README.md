# Squares in Squares

[ComputeGrid](../../README.md) · 2 January 2027 · [Trial data](results/trials.csv) · [Sources and licenses](SOURCES.md)

**Would you start five cloud workers for 15 short searches?** We tried it. All five worked at once, but we got the results **104.15 seconds sooner on Modal alone**.

Take the yellow pattern below. Its 371 unit squares fit inside a square about 19.7763 units wide. Can you make the outer square any smaller? You can move and rotate the pieces, but they cannot overlap. We gave each of 15 puzzles a 14-second search budget. None of the searches found a smaller valid layout in either run.

![Five providers working in three waves. The selected Kaggle search shows 371 unit squares, with tilted squares in yellow.](timeline.png)

## Check the results offline

From the root of a local copy of [ComputeGrid](https://github.com/lokaah-ai/computegrid), run these commands with Python 3.9 or later. No accounts, packages or network access are needed.

```sh
cd examples/squares-in-squares
python3 check.py
```

Open `.local/timeline.html` in your browser. Click any bar to inspect its layout, search method and iteration count. The chart shows when each search ran. The table below includes the time you would spend waiting for results.

| What we measured | Modal alone | Five providers |
| --- | ---: | ---: |
| Concurrent CPU searches at peak | 3 | 5 |
| First solver start to last exit | 105.66 s | 74.40 s |
| **First submission to last result saved** | **131.37 s** | **235.51 s** |
| Search iterations | 7,556 | 6,257 |
| Improved layouts | 0 | 0 |

We calculated the difference before rounding the totals. The [checker](check.py) recalculates process spans, iteration totals and estimated overlap from the [15 trial records](results/trials.csv). It reads the single-provider elapsed time and the five providers’ submission and retrieval times from the [timing record](results/timing.json). It checks the public input file and the recorded gains. To score the geometry yourself, [run the solver](#run-the-solver-locally).

## Where the time went

We first ran three searches at a time inside one Modal sandbox, in five batches. Then we gave each provider one search at a time, in three waves. Both runs used the same 15 [Rogue Scientist](https://github.com/Venkat-RJ/RogueScientist) search configurations, including the seeds. An earlier Qwen run had already chosen the parameters. We made no model calls during the comparison.

| CPU worker | First wave | Second wave | Third wave | Final state |
| --- | ---: | ---: | ---: | --- |
| Kaggle | 738 | 371 | 914 | Private notebook completed |
| Google Colab | 685 | 303 | 962 | Runtime terminated |
| Modal | 295 | 976 | 797 | Sandbox terminated |
| Hugging Face | 540 | 638 | 530 | Job completed |
| Lightning AI | 401 | 736 | 636 | Studio stopped |

Each number is a puzzle size. The [discovery and planning records](../../docs/placement.csv) show why three other providers received no work.

We scheduled the waves for 0, 24 and 48 seconds after a common start. A busy worker finished its previous search first.

- **96.52 seconds** passed before the last worker was ready.
- **47.93 more seconds** passed before our scheduled start. We chose that wait to make overlap easy to observe.
- **91.06 seconds** passed from the common start until we saved the last output.

All five search loops overlapped for an estimated **27.46 seconds** across the three waves. We estimated each start by subtracting the reported search duration from the time the worker wrote its result. Worker clocks may differ. The end-to-end comparison uses the submitting computer’s clock.

This was one comparison. Hardware, queue times and concurrency differed. For another batch of short jobs, we’d start with one provider. For longer independent jobs, we’d time a sample and let each worker start as soon as it’s ready.

## Run the solver locally

Stay in `examples/squares-in-squares`. The public example includes **13 exact starting layouts**. For **530 and 738** we could verify public alternatives but could not confirm redistribution rights for the original coordinates. The chart and local searches use those alternatives. The timing and outcome columns preserve the original cloud runs.

Review the [Kaggle scoring notebook](https://www.kaggle.com/code/metric/squares-in-squares) and [source notes](SOURCES.md) first. If you can use the metric, the first command downloads it with `curl` and checks its SHA-256. The second uses [uv](https://docs.astral.sh/uv/getting-started/installation/) to install the pinned dependencies and run one search on your CPU.

```sh
python3 workload/search.py fetch-metric
uv run --python 3.12 --with-requirements workload/requirements.txt python workload/search.py 371
```

Look for `"n": 371`, `"method": "hop"` and a starting score near `0.02673451`. A gain of zero means the starting layout still won. The first run can take longer while Numba compiles the solver.

To run all 15 searches in sequence, allow several minutes.

```sh
uv run --python 3.12 --with-requirements workload/requirements.txt python workload/search.py all
```

Each run replaces its own `.local/result-N.json`, including the improved coordinates if it finds any. The saved comparison stays untouched. A local run tests the searches and scoring. Only a new cloud run can measure your providers’ wait times.

### How to read the scores

A smaller enclosing square wins. The score is its side length divided by the square root of the number of pieces, minus one. The solver checks both the original decimal coordinates and a round trip through 64-bit floats. A candidate must pass both checks and improve the better starting score by at least `1e-12` even on its worse check.

In the CSV, `baseline` is the recorded starting score and `replay_baseline` is the public input’s score. Each `lp` step uses linear programming to tighten a layout. Each `hop` step tries changing which pieces touch. These steps do different amounts of work. The solver checks the time between steps, so the last step can run past 14 seconds. Iteration counts vary by machine.

## Try the comparison with ComputeGrid

After [installing ComputeGrid](../../README.md#install), open the repo in your agent and ask for a plan.

> Use ComputeGrid to plan the 15 CPU searches in examples/squares-in-squares/results/trials.csv. Compare three at a time on one provider with the five groups in the case study. Use only my existing credits or free CPU time. Show startup time, coverage and cleanup for each provider. Stop before uploading files or launching jobs.

Review the accounts, rates, data permissions and proposed commands. Skip any route where coverage is unclear. If you approve a plan, you can ask your agent to run it.

> Run only the groups I approved. Give each worker the relevant rows and public workload files. Use the verified metric where permitted. Run workload/search.py once per assigned size. Save every result, report any missing trials and confirm each worker stopped. Measure from first submission to last saved result. Do not submit anything to the competition or incur extra charges.

We observed no extra charges at the time of our checks. Modal reported $0.01712 of usage for the first run and $0.01122 for the second, with $0 billed. The Hugging Face grant fell by $0.000835 across the account during the second run. Kaggle used CPU time, Colab’s displayed units stayed unchanged and Lightning recorded 175 seconds with $0 shown. Reports can lag and other accounts may have different terms.
