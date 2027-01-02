<h1 align="center">
  <img src="docs/media/banner.png" width="100%" alt="ComputeGrid">
</h1>

<p align="center">
  <a href="https://github.com/lokaah-ai/computegrid/releases/tag/v0.1.0-alpha.4"><img src="https://img.shields.io/badge/v0.1.0--alpha.4-6D28D9" alt="ComputeGrid v0.1.0-alpha.4"></a>
  <a href="#install"><img src="https://img.shields.io/badge/3_agents-FFDC19" alt="3 agents"></a>
  <a href="#providers"><img src="https://img.shields.io/badge/8_checked-5_ran_jobs-36DDB2" alt="8 providers checked, jobs completed on 5"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Apache_2.0-FF7733" alt="Apache 2.0 license"></a>
</p>

**ComputeGrid lets you run experiments in parallel across the compute you already have, using the AI agent you already use.**

You want to try four learning rates. You have GPU hours on Kaggle, compute units on Google Colab and credits on Modal. Can you run all four trials at once without paying extra?

- **Discover.** Ask your agent to check available hardware, remaining credits and running jobs.
- **Plan.** See where each trial could run, which account would pay and what has to wait.
- **Run.** Approve a batch. Your agent runs the trials in parallel, compares results and checks that the jobs stopped.

**Discovery covers eight providers.** We completed jobs on Kaggle, Google Colab, Hugging Face, Modal and Lightning AI. We checked Nebius, Baseten and RunPod for access and funding only. [See what we verified on all eight providers](#providers).

## Install

You can [explore a real experiment](#live-experiment) without installing anything or signing into a cloud provider.

With Git and your agent’s CLI installed, run the command for your agent.

**Codex**

```sh
codex plugin marketplace add https://github.com/lokaah-ai/computegrid.git && codex plugin add computegrid@lokaah-ai
```

**Claude Code**

```sh
claude plugin install computegrid --marketplace https://github.com/lokaah-ai/computegrid.git
```

**Cursor CLI** · We tested the Grok Build version of `cursor-agent`. [Review what you’re installing](docs/setup.md#cursor-cli) before using `--trust`.

```sh
cursor-agent plugin install https://github.com/lokaah-ai/computegrid.git --trust
```

We verified installation on all three. A model usage limit interrupted Cursor’s live check.

[Setup and upgrades](docs/setup.md) · [Connect a provider](docs/setup.md#connect-a-provider) · [Tested clients](docs/setup.md#what-we-tested)

## First conversation

Open a new chat in your project. Your first prompt can be just two words.

```text
Use ComputeGrid
```

Your agent checks all eight providers using existing sign-ins. It reports what it found and what it couldn’t verify. **This first check is read-only.** It doesn’t upload your files or start jobs.

To check just one provider, name it in your prompt.

> Use ComputeGrid to check only Kaggle. How much GPU time do I have left, and when does it reset?

### What did ComputeGrid find?

We checked eight providers before each of two CPU experiments on 2 January 2027. In the first, we could confirm two places to run. In the second, we could use five.

| Provider | 12 digit classifiers | 15 square packings |
| --- | --- | --- |
| Hugging Face | 6 trials on prepaid CPU Basic | 3 searches on CPU Basic |
| Modal | 6 trials using included credits | 3 searches using included credits |
| Kaggle | GPU quota visible, CPU slot uncertain | 3 searches in a private CPU notebook |
| Google Colab | Units available, no confirmed job limit | 3 searches with automatic teardown |
| Lightning AI | No healthy region listed | 3 searches in an existing free Studio |
| Nebius | No verified cloud project | Skipped for the same reason |
| Baseten | CPU funding unclear | Skipped for the same reason |
| RunPod | No prepaid funds | Skipped for the same reason |

The Lightning AI listing still showed no healthy region during the second check. The plan allowed one existing Studio if we could reach it. We verified access and ran all three searches there.

[Download the two parallel plans](docs/placement.csv) · [Compare the results](#when-is-one-provider-faster-than-five)

### Try your first experiment

Does a deeper random forest read handwritten digits more accurately? ComputeGrid includes the [training script](docs/sweep/study.py). The data comes with scikit-learn. Copy this into your agent.

```text
Use ComputeGrid to plan two CPU jobs. Find docs/sweep in your ComputeGrid installation.
Use Python 3.11 and the packages in requirements.txt.
Compare tree depths 5 and 12 with these commands in docs/sweep.

python study.py 3
python study.py 9

Use existing sign-ins and free quota or included credits only.
Show where each job would run and why. Stop before uploads or launches.
```

Review the accounts, files and costs. If the plan works for you, approve it.

> Run only the two approved trials. Send only the script and requirements. Skip any job that could cost extra. Compare validation accuracy and confirm both workers stopped.

**No cloud accounts?** [Run the two trials on your CPU](docs/sweep/README.md#try-two-trials-on-your-cpu) or [check the saved results offline](docs/sweep/README.md#check-the-numbers-offline).

## Live experiment

**12 experiments finished 77.65 seconds sooner using two cloud accounts we already had.**

> Use ComputeGrid to find the best of 12 random forest settings for reading handwritten digits. Use only my existing credits. Compare the results and check that everything stopped.

We timed all 12 trials on one Hugging Face CPU worker. Then we ran the same trials again, six on Hugging Face and six on Modal in parallel.

[![Replay of 12 trials split across two CPU workers. The wait fell from 207.39 to 129.74 seconds, with trial 9 winning both runs.](docs/media/sweep.gif)](docs/sweep/README.md)

| From submission to the last result | Time |
| --- | ---: |
| Hugging Face alone | 207.39 s |
| Hugging Face and Modal together | 129.74 s |
| **Time saved in this run** | **77.65 s (37.4%)** |

**Trial 9 won by one correct prediction** with 97.89% validation accuracy. All 43,128 predictions matched between runs. Both workers stopped and we observed **$0 in extra charges** after credits.

[See all 12 scores](docs/sweep/leaderboard.csv) · [Check the timing and costs](docs/sweep/README.md) · [Watch the replay with playback controls](docs/media/sweep.mp4)

### What you see in Codex

We opened a fresh Codex session and asked ComputeGrid to review the [saved results](docs/sweep/README.md#check-the-numbers-offline). It read the local files without contacting either compute provider or starting another job.

[![Prompt and answer from the Codex terminal. Trial 9 won with 97.89% validation accuracy. The two workers saved 77.65 seconds and we observed no extra charges.](docs/media/codex-review.png)](docs/media/codex-review.gif)

<details>
<summary>Watch the full terminal session</summary>

The image above pairs the original prompt with the final answer. This recording includes the commands Codex ran in between. The 18 seconds shown here measure the review of the saved files.

![Codex uses ComputeGrid to review the 12 saved trials and report the winner, elapsed time and credit usage.](docs/media/codex-review.gif)

</details>

## When is one provider faster than five?

We tried to pack hundreds of unit squares into a smaller square. ComputeGrid split 15 searches across Kaggle, Google Colab, Modal, Hugging Face and Lightning AI.

The searches finished **31 seconds sooner** on five providers. We still waited **104 seconds longer** for the results once we counted startup, synchronization and retrieval. For short jobs like these, we’d use Modal alone.

[Explore the Squares in Squares case study and run it on your laptop](examples/squares-in-squares/README.md)

## How would you run 1,000 experiments?

You can plan larger batches of independent training runs or simulations the same way. Here’s a planning example for 100 configurations with 10 random seeds each. We haven’t tested a sweep of this size.

> Use ComputeGrid to plan 1,000 runs of `train.py`, one per row in `sweep.csv`. Use existing credits only. Show me what can run in parallel and why. Stop before launch.

Suppose four GPUs are available for the first batch. If Colab runs out of units, the next batch fits three trials.

| Provider | First batch | Next batch if credits allow |
| --- | --- | --- |
| Kaggle | Trial 1 | Trial 5 |
| Google Colab | Trial 2 | On hold |
| Modal | Trials 3 and 4 | Trials 6 and 7 |

Review the accounts, files and costs before approving a batch.

> Run only trials 1–4 in parallel on the proposed accounts. Send only `train.py` and each trial’s settings. Skip any trial that needs a dataset upload or could cost extra. Compare validation accuracy and verify shutdown.

To continue in a new chat, give your agent the private `run.json` file.

> Use ComputeGrid to check the original jobs. Retrieve missing results without resubmitting anything. Plan the next batch.

## Before you run

- **Costs.** Only the provider can enforce a spending cap. If you want no extra charges, ask your agent to hold any trial unless credits cover compute, storage and transfers.
- **Access.** Use your provider’s sign-in. Keep credentials out of chat and [run records](docs/setup.md#return-to-a-run) private.
- **Recovery.** Closing a chat can leave jobs running. If a submission times out, check the original job ID before trying again.

## Providers

We ran workloads on five providers. For the other three, our checks stopped at discovery. [Connect a provider](docs/setup.md#connect-a-provider)

| Provider | What we verified |
| --- | --- |
| <img src="docs/media/providers/kaggle.png" width="20" alt=""> Kaggle | Private CPU scripts completed. We cancelled a queued T4 request. |
| <img src="docs/media/providers/colab.png" width="20" alt=""> Google Colab | CPU and T4 sessions completed. |
| <img src="docs/media/providers/hf.svg" width="20" alt=""> Hugging Face | CPU Basic and T4 jobs completed. |
| <img src="docs/media/providers/modal.svg" width="20" alt=""> Modal | CPU and T4 sandboxes completed. |
| <img src="docs/media/providers/lightning.png" width="20" alt=""> Lightning AI | CPU Studio worked through the editor. CLI permissions varied. |
| <img src="docs/media/providers/nebius.png" width="20" alt=""> Nebius | Discovery only. No AI Cloud project was available. Token Factory access is separate. |
| <img src="docs/media/providers/baseten.png" width="20" alt=""> Baseten | Discovery only. We couldn’t confirm sandbox funding. |
| <img src="docs/media/providers/runpod.png" width="20" alt=""> RunPod | Discovery only. The account had no prepaid balance. |

## How it works

Your agent uses each provider’s own tools and sign-in. Each trial runs on one provider. ComputeGrid needs no separate account or background scheduler.

| Workflow | Private record |
| --- | --- |
| Discover | `inventory.json` records accounts, balances, capacity and unknowns. |
| Plan | `plan.json` explains each assignment and any holds. |
| Run | `run.json` links trials to job IDs, outputs and shutdown checks. |

[Report a bug or request a feature](https://github.com/lokaah-ai/computegrid/issues/new/choose) · [Report a security issue privately](SECURITY.md)

[Architecture](docs/architecture.md) · [Design principles](PHILOSOPHY.md) · [Apache 2.0 license](LICENSE) · [Provider licenses and credits](docs/credits.md)
