<p align="center">
  <img src="docs/media/banner.png" width="100%" alt="ComputeGrid">
</p>

<p align="center">
  <a href="plugin.json"><img src="https://img.shields.io/badge/v0.1.0--alpha.4-6D28D9" alt="Plugin v0.1.0-alpha.4"></a>
  <a href="#install"><img src="https://img.shields.io/badge/3_agents-FFDC19" alt="3 agents"></a>
  <a href="#providers"><img src="https://img.shields.io/badge/8_providers-36DDB2" alt="8 providers"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Apache_2.0-FF7733" alt="Apache 2.0 license"></a>
</p>

<h1 align="center">Your agent knows your code. Show it your compute.</h1>

You’ve got GPU hours on **Kaggle**, compute units on **Google Colab** and credits on **Hugging Face** and **Modal**. Your agent can write the training script. How does it know what you have left, which GPUs are free or how to split the work?

**ComputeGrid** is a plugin for **Codex**, **Claude Code** and **Cursor CLI**. It checks those accounts alongside **Lightning AI**, **Nebius**, **Baseten** and **RunPod**. Your agent uses each provider’s own tools to plan the split, run approved trials in parallel and compare results in one chat.

<p align="center">
  <strong><a href="#install">Install</a></strong> ·
  <a href="#first-conversation">First prompt</a> ·
  <a href="#live-experiment">Live run</a> ·
  <a href="#providers">Providers</a>
</p>

## How would you run 1,000 experiments?

Imagine testing **100 model configurations with 10 random seeds each**. You have a training script and a CSV with one row per trial. The same approach works for independent simulations.

> Use ComputeGrid to plan 1,000 runs of `train.py`, one per row in `sweep.csv`. Use only my existing credits. Which machines can run in parallel? Show me the first batch, what has to wait and why. Stop before launch.

Suppose Kaggle and Colab each have one GPU available and Modal has two. Your credits cover the first four trials. What if Colab runs out of units after that?

| Provider | First batch | Proposed next batch |
| --- | --- | --- |
| <img src="docs/media/providers/kaggle.png" width="18" alt=""> Kaggle | Trial 1 | Trial 5 |
| <img src="docs/media/providers/colab.png" width="18" alt=""> Google Colab | Trial 2 | On hold |
| <img src="docs/media/providers/modal.svg" width="18" alt=""> Modal | Trials 3 and 4 | Trials 6 and 7 |

**Four trials can run together.** That leaves 996 to plan. With Colab on hold, the next batch fits three. Your agent checks the remaining credits and GPU availability before you approve more work. Any trial without confirmed coverage stays on hold.

This is a planning example. ComputeGrid has no background scheduler. The live run below shows what we verified across two providers.

## Live experiment

> Use ComputeGrid to run my digit classifier on a CPU and a GPU at the same time. Use existing credits only. Do they make the same mistakes?

[![Replay of the Hugging Face CPU and Modal T4 classifying handwritten digits in parallel.](docs/media/replay.gif)](docs/experiment/README.md)

**Yes.** The Hugging Face CPU and the Modal T4 each got **253 of 297** digits right. We compared every prediction. They missed the same **44 digits**. On the very first image, both read a 1 as a 9.

Both jobs stopped. We observed **$0 in extra charges** after credits. [See the measurements and costs](docs/experiment/README.md) · [Watch the 18-second replay](docs/media/replay.mp4)

<details>
<summary><strong>Check the result yourself without a cloud account</strong></summary>

Give your agent [predictions.csv](docs/experiment/predictions.csv) and [results.json](docs/experiment/results.json). If you cloned this repo, they’re in `docs/experiment/`.

> Use ComputeGrid to review these files offline. Did the CPU and GPU ever disagree? Show me the first five mistakes and check how long the classifier processes overlapped. Don’t contact any providers.

Look for mistakes at test indices 0, 8, 11, 14 and 22, and about 2.18 seconds of overlap.

</details>

## Install

With Git and your agent’s CLI installed, paste one command into a terminal. ComputeGrid uses your provider sign-ins. There’s no separate account or background service.

**Codex**

```sh
codex plugin marketplace add https://github.com/lokaah-ai/computegrid.git && codex plugin add computegrid@lokaah-ai
```

**Claude Code**

```sh
claude plugin install computegrid --marketplace https://github.com/lokaah-ai/computegrid.git
```

**Cursor CLI** · For `cursor-agent` builds that report Grok Build. Review the plugin before using `--trust`. [Installation verified, live check incomplete](docs/setup.md#what-we-tested).

```sh
cursor-agent plugin install https://github.com/lokaah-ai/computegrid.git --trust
```

[Check your installation](docs/setup.md) · [Connect a provider](docs/setup.md#connect-a-provider)

## First conversation

Open a fresh chat in your project. Start with two words.

```text
Use ComputeGrid
```

Your agent checks your signed-in accounts and shows available hardware, credits, quotas and running jobs. It flags anything it couldn’t verify. **Nothing gets uploaded or launched.**

For the [1,000-trial example](#how-would-you-run-1000-experiments), ask for the plan above. Review the accounts, files and costs. If the first four trials fit your limits, you could say

> Check that `train.py` can use one row of settings and access the data without uploading it. If so, run only trials 1–4 in parallel on the approved accounts. Send only the script and each trial’s own settings. Hold any trial that might cost extra. Report validation accuracy, verify shutdown and stop.

To pick up later, give your agent the saved run file.

> Use ComputeGrid to check the original jobs in `run.json`. Which configurations finished? Is anything still running? Plan the next batch without resubmitting any jobs.

## Before you run

**Only providers can enforce spending caps.** Check storage, transfers and automatic purchases as well as compute. [Permissions and costs](docs/setup.md#permissions-and-costs)

Closing a chat can leave jobs running. Keep `inventory.json`, `plan.json`, `run.json` and logs private.

## Providers

Start with one account. ComputeGrid checks all eight by default, or you can ask it to check only the providers you name.

| Provider | What we verified |
| --- | --- |
| <img src="docs/media/providers/hf.svg" width="22" alt=""> [Hugging Face](references/providers/huggingface/SKILL.md) | CPU Basic and T4 jobs completed. |
| <img src="docs/media/providers/modal.svg" width="22" alt=""> [Modal](references/providers/modal/SKILL.md) | CPU and Tesla T4 sandboxes completed. |
| <img src="docs/media/providers/kaggle.png" width="22" alt=""> [Kaggle](references/providers/kaggle/SKILL.md) | Private CPU scripts completed. We cancelled a queued T4 request. |
| <img src="docs/media/providers/colab.png" width="22" alt=""> [Google Colab](references/providers/colab/SKILL.md) | CPU and T4 sessions completed. |
| <img src="docs/media/providers/lightning.png" width="22" alt=""> [Lightning AI](references/providers/lightning/lightning-studios/SKILL.md) | CPU Studio worked through the editor. CLI permissions varied. |
| <img src="docs/media/providers/nebius.png" width="22" alt=""> [Nebius](references/providers/nebius/cloud/nebius-cloud-basics/SKILL.md) | Discovery only. We had no AI Cloud project. Token Factory access is separate. |
| <img src="docs/media/providers/baseten.png" width="22" alt=""> [Baseten](references/providers/baseten/SKILL.md) | Discovery only. We couldn’t confirm sandbox funding. |
| <img src="docs/media/providers/runpod.png" width="22" alt=""> [RunPod](references/providers/runpod/runpod/SKILL.md) | Discovery only. The account had no prepaid balance. |

## Inside the plugin

One [skill](skills/computegrid/SKILL.md) guides your agent through [discovery](references/computegrid-discover/SKILL.md), [planning](references/computegrid-plan/SKILL.md) and [execution](references/computegrid-run/SKILL.md). Your agent uses each provider’s own tools and keeps the original job IDs so it can check a run later.

[Design principles](PHILOSOPHY.md) · [Architecture](docs/architecture.md) · [Apache 2.0 license](LICENSE) · [Provider licenses and credits](docs/credits.md)
