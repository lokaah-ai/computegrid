# ComputeGrid

Ask Codex to check your cloud credits, find a place to run a workload or verify a parallel experiment.

**v0.1.0-alpha.2** · One Codex skill · Tested on macOS · [Why ComputeGrid exists](PHILOSOPHY.md)

## Install once

You need Codex and Node.js with `npx`. From this folder, run the following command. It installs one user-wide skill. If you have a different skill named `computegrid`, back it up first because this command can replace it.

```sh
npx --yes skills@1.13.1 add . -g -a codex -y
```

Open a fresh Codex session in any project and say **Use ComputeGrid**. With no other instructions, it checks your existing sign-ins and stops after showing what it can verify. Only the providers you use need their tools and accounts. Complete any new sign-in through the provider. Never paste credentials into chat.

The [skills installer](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) copies the whole package, including `.internal/`. Keep that folder intact. If you previously linked the three workflows separately, remove only those old links once the new skill works.

## What to ask

**Check an account**

> Use ComputeGrid to show my Hugging Face hardware and credits. Use my current sign-in only.

**Compare options**

> Use ComputeGrid to plan one CPU and one Tesla T4 trial of train.py across two providers. Only train.py may leave the project. Use existing credits only. Explain the choices and stop before submitting.

**Run and verify**

> Use ComputeGrid to run the two proposed trials once in parallel. Send only train.py to the named accounts. Keep them private and spend no extra money. Stop if either trial lacks coverage. Compare the scores and verify shutdown.

Replace `train.py` with a trusted script that prints a score. You can also request a run directly. ComputeGrid checks placement first. Only provider controls can enforce spending limits. A signed-in billing page may be needed to confirm coverage.

**Check a previous run**

> Use ComputeGrid to review this run.json and the saved outputs offline. Tell me what completed and whether anything might still be running.

Keep the private records. Discovery saves `inventory.json`, planning saves `plan.json`, and execution saves `run.json` with the provider IDs. Jobs can continue after you close Codex. For a live check, ask to inspect the original jobs without resubmitting.

## What we tested

All eight connections returned live account information. What a provider exposes varies by account and product.

| Provider | Tool used for discovery | Live workload evidence |
| --- | --- | --- |
| [Hugging Face](.internal/providers/huggingface/SKILL.md) | `hf` | Runner verified a CPU Basic job. Earlier T4 job also passed. |
| [Modal](.internal/providers/modal/SKILL.md) | `modal` and Python SDK | Runner verified a Tesla T4 sandbox. Earlier CPU sandbox also passed. |
| [Kaggle](.internal/providers/kaggle/SKILL.md) | `kaggle` | Earlier private CPU scripts passed. A queued T4 was cancelled. |
| [Google Colab](.internal/providers/colab/SKILL.md) | `colab` | Earlier CPU and T4 sessions passed. |
| [Lightning AI](.internal/providers/lightning/lightning-studios/SKILL.md) | `lightning` and SDK | Earlier CPU Studio passed. The CLI alone had limited access. |
| [Nebius](.internal/providers/nebius/cloud/nebius-cloud-basics/SKILL.md) | `nebius` | Discovery only. No Cloud project was available. [Token Factory](.internal/providers/nebius/token-factory/SKILL.md) uses separate access. |
| [Baseten](.internal/providers/baseten/SKILL.md) | `baseten` | Discovery only. Sandbox funding was unverified. |
| [RunPod](.internal/providers/runpod/runpod/SKILL.md) | Hosted MCP connection | Discovery only. No prepaid balance was available. |

On 2 January 2027 the Hugging Face and Modal classifier processes overlapped for about 5.33 seconds by their host clocks. Both classified 253 of 297 digits correctly and agreed on every prediction. Both stopped. Existing credits covered usage. This small study tests correctness and concurrency.

## Privacy and licensing

ComputeGrid consists of instructions for your agent. It runs no central service and maintains no credential store. Your agent, its tools and the selected providers handle the data. Keep account inventories, logs and outputs private. Remove account names, resource IDs and credentials before sharing a report.

The [provider copies](.internal/providers/) include examples and scripts. Linking the skills does not run them. Some examples can create billable resources, configure SSH or start a network service. Review commands before approving them.

ComputeGrid's own files use [Apache 2.0](LICENSE). The provider copies retain their own licenses. [Baseten](.internal/providers/baseten/LICENSE) uses MIT. The other eight source trees include Apache 2.0 licenses. [Provider versions](.internal/providers/versions.json) records each repository, revision, path mapping and Git tree. The copies stay pinned when a CLI updates.
