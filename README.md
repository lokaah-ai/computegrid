<h1 align="center">
  <img src="docs/media/banner.png" width="100%" alt="ComputeGrid">
</h1>

<p align="center">
  <a href="docs/architecture.md#where-the-implementation-lives"><img src="https://img.shields.io/badge/v0.1.0--alpha.4-6D28D9" alt="ComputeGrid v0.1.0-alpha.4"></a>
  <a href="#install"><img src="https://img.shields.io/badge/3_agents-FFDC19" alt="3 agents"></a>
  <a href="#providers"><img src="https://img.shields.io/badge/8_providers-36DDB2" alt="8 providers"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/Apache_2.0-FF7733" alt="Apache 2.0 license"></a>
</p>

**ComputeGrid lets you run experiments in parallel across the compute you already have, using the AI agent you already use.**

You want to try four learning rates. You have GPU hours on Kaggle, compute units on Google Colab and credits on Modal. Can you run all four trials at once without paying extra?

- **Discover.** Ask your agent to check available hardware, remaining credits and running jobs.
- **Plan.** See where each trial could run, which account would pay and what has to wait.
- **Run.** Approve a batch. Your agent runs the trials in parallel, compares results and checks that the jobs stopped.

Your agent can also check Hugging Face, Lightning AI, Nebius, Baseten and RunPod. [See what we verified on all eight providers](#providers).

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

If your project has a training script, try planning the four trials from the opening example.

> Use ComputeGrid to plan four runs of `train.py` with learning rates 0.1, 0.01, 0.001 and 0.0001. Can I run all four in parallel across Kaggle, Colab and Modal using only my existing credits? Show me the plan and stop.

[See how to approve a batch and check the results](#how-would-you-run-1000-experiments)

## Live experiment

We ran the same handwritten digit classifier on a Hugging Face CPU and a Modal T4 GPU. Both got **253 of 297** digits right. Did they make the same mistakes?

[![Replay of two classifier processes running in parallel on Hugging Face and Modal.](docs/media/replay.gif)](docs/experiment/README.md)

**Yes.** The two machines agreed on all 297 predictions, including the same 44 mistakes. In the [first row of the results](docs/experiment/predictions.csv), both machines read a 1 as a 9.

The two processes overlapped for about 2.18 seconds according to the hosts’ clocks. Both jobs stopped, and we observed $0 in extra charges after credits. The [experiment notes](docs/experiment/README.md) explain the timing and billing limits.

<details>
<summary><strong>Check all 297 predictions yourself</strong></summary>

Give your agent [predictions.csv](docs/experiment/predictions.csv) and [results.json](docs/experiment/results.json), or use the local command below.

> Review these files offline. Count disagreements, list the first five shared mistakes and calculate the overlap from the timestamps. Don’t contact any provider.

The first five errors have test indices 0, 8, 11, 14 and 22. To check the totals yourself, run this command from the root of a local clone.

```sh
awk -F, 'NR > 1 {
  if ($3 != $4) disagreements++
  if ($3 == $4 && $3 != $2) shared_errors++
}
END { printf "%d predictions, %d disagreements, %d shared errors\n", NR-1, disagreements, shared_errors }' docs/experiment/predictions.csv
```

```text
297 predictions, 0 disagreements, 44 shared errors
```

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

We ran workloads on five providers. On the other three, we could only check account access. [Connect a provider](docs/setup.md#connect-a-provider)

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

[Architecture](docs/architecture.md) · [Design principles](PHILOSOPHY.md) · [Apache 2.0 license](LICENSE) · [Provider licenses and credits](docs/credits.md)
