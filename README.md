<h1 align="center">
  <img src="docs/media/banner.png" width="100%" alt="ComputeGrid">
</h1>

<p align="center"><strong>Use the compute you already have, with the agent you already use.</strong></p>
<p align="center"><a href="#install">Install</a> · <a href="#first-conversation">First conversation</a> · <a href="#providers">8 providers</a> · <a href="docs/experiment/README.md">Live experiment</a> · <a href="docs/architecture.md">How it works</a></p>

You have CPU credits on Hugging Face and a T4 available through Modal. Will your classifier make the same mistakes on both? Ask one agent to check the accounts, compare options, and bring back both results.

> Use ComputeGrid to compare my classifier on a CPU and a T4. Use existing credits only. Show me the plan first.

We ran this comparison on Hugging Face and Modal. **Both machines made the same 297 predictions, including the same 44 mistakes.** Both stopped. Existing credits covered the run.

[![Replay of the CPU and T4 experiment. The processes overlapped for 2.18 seconds. Both classified 253 of 297 digits correctly.](docs/media/replay.gif)](docs/experiment/README.md)

[18-second replay (MP4)](docs/media/replay.mp4) · [Inspect every prediction](docs/experiment/predictions.csv) · [Check the measurements](docs/experiment/results.json)

## Install

Choose your agent and paste **one line** into a terminal. You need its CLI and Git read access to this private repository. Only the providers you use need accounts and tools. [Setup and upgrades](docs/setup.md)

**Codex** registers the marketplace, then installs the plugin.

```sh
codex plugin marketplace add https://github.com/lokaah-ai/computegrid.git && codex plugin add computegrid@lokaah-ai
```

**Claude Code**

```sh
claude plugin install computegrid --marketplace https://github.com/lokaah-ai/computegrid.git
```

**Cursor CLI** on installations where `cursor-agent` provides Grok Build. Review the repository first. The required `--trust` flag lets this client load the plugin.

```sh
cursor-agent plugin install https://github.com/lokaah-ai/computegrid.git --trust
```

## First conversation

Open a fresh session in your project and say

> Use ComputeGrid

Your agent checks existing sign-ins and reports accounts, credits, hardware and active work. Missing access stays visible. This first request stops at the inventory. It grants no permission to upload or start a job.

| When you want to | Ask your agent |
| --- | --- |
| Compare options | Use ComputeGrid to plan two trials of `train.py` on different providers. Use my credits only. Stop before launch. |
| Run the approved plan | Run the two proposed trials once in parallel. Send only `train.py` to the two named accounts. Spend no extra money. Verify the scores and shutdown. |
| Resume later | Use ComputeGrid to check the original jobs in `run.json`. Do not resubmit them. |

Your agent keeps private records for [discovery](references/computegrid-discover/SKILL.md), [planning](references/computegrid-plan/SKILL.md) and [execution](references/computegrid-run/SKILL.md). The providers handle authentication, compute and billing. ComputeGrid runs no background service.

## Providers

| Provider | What we verified |
| --- | --- |
| <img src="docs/media/providers/hf.svg" width="22" alt=""> [Hugging Face](references/providers/huggingface/SKILL.md) | CPU Basic in this experiment. An earlier T4 job also passed. |
| <img src="docs/media/providers/modal.svg" width="22" alt=""> [Modal](references/providers/modal/SKILL.md) | Tesla T4 sandbox in this experiment. An earlier CPU sandbox also passed. |
| <img src="docs/media/providers/kaggle.png" width="22" alt=""> [Kaggle](references/providers/kaggle/SKILL.md) | Private CPU scripts passed. We cancelled a queued T4 request. |
| <img src="docs/media/providers/colab.png" width="22" alt=""> [Google Colab](references/providers/colab/SKILL.md) | Earlier CPU and T4 sessions passed. |
| <img src="docs/media/providers/lightning.png" width="22" alt=""> [Lightning AI](references/providers/lightning/lightning-studios/SKILL.md) | CPU Studio passed through its editor. CLI permissions varied. |
| <img src="docs/media/providers/nebius.png" width="22" alt=""> [Nebius](references/providers/nebius/cloud/nebius-cloud-basics/SKILL.md) | Discovery only. No AI Cloud project was available. Token Factory has separate access. |
| <img src="docs/media/providers/baseten.png" width="22" alt=""> [Baseten](references/providers/baseten/SKILL.md) | Discovery only. We could not confirm sandbox funding. |
| <img src="docs/media/providers/runpod.png" width="22" alt=""> [RunPod](references/providers/runpod/runpod/SKILL.md) | Discovery only. The account had no prepaid balance. |

## Before you run

A balance alone does not guarantee free execution. Only provider controls can enforce a spending limit. When coverage is unclear, ask your agent to hold the trial. Keep `inventory.json`, `plan.json`, `run.json` and logs private. Closing a chat may leave a cloud job running.

[Connect a provider](docs/setup.md#connect-a-provider) · [Understand permissions](docs/setup.md#permissions-and-costs) · [Read the design](PHILOSOPHY.md) · [Explore the plugin](docs/architecture.md)

ComputeGrid is licensed under [Apache 2.0](LICENSE). Bundled provider materials keep their [original licenses and marks](docs/credits.md).
