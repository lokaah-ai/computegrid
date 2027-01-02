# ComputeGrid Cloud

Use your coding agent to find compute across your cloud accounts, choose where a workload fits and verify the results of parallel runs.

**v0.1.0-alpha.1** · Tested with Codex on macOS · [Why ComputeGrid exists](PHILOSOPHY.md)

| Skill | What to ask | Private records |
| --- | --- | --- |
| [Discover](computegrid-discover/SKILL.md) | Which accounts, credits and machines can I see? | `REPORT.md` and `inventory.json` |
| [Plan](computegrid-plan/SKILL.md) | Where could this workload run within my limits? | `PLAN.md` and `plan.json` |
| [Run](computegrid-run/SKILL.md) | Run approved trials, check results and confirm shutdown. | `RUN.md` and `run.json` |

## Start with one account

Open this entire folder in Codex. You can read the skills directly without installing anything. For a live check, use a provider you already have access to and its tool from the table below. Replace Hugging Face with that provider in this prompt.

> Read computegrid-discover/SKILL.md. Check only Hugging Face using my existing sign-in. Show available compute, credits and anything you cannot verify. If the tool or login is missing, tell me what I need. Do not install anything, sign in, upload files or start jobs.

Expect an inventory with the observation time and any gaps. To compare providers, ask for all eight. To allow a new sign-in, say so explicitly. Complete authentication in the provider's own interface. Never paste keys into chat.

## Install the three skills in Codex

To use them from other projects, unpack the archive into a directory you plan to keep. Run this from its root in a macOS or Linux shell. This creates [Codex skill links](https://developers.openai.com/codex/skills/) and skips existing installations.

```sh
skills="$HOME/.agents/skills"
mkdir -p "$skills" &&
for name in computegrid-discover computegrid-plan computegrid-run
do
  if [ ! -f "$PWD/$name/SKILL.md" ] || [ ! -f "$PWD/providers/versions.json" ]; then
    printf 'Open the ComputeGrid Cloud folder first.\n' >&2
    break
  elif [ -e "$skills/$name" ] || [ -L "$skills/$name" ]; then
    printf 'Keeping existing %s\n' "$skills/$name"
  else
    ln -s "$PWD/$name" "$skills/$name"
  fi
done
```

Start a fresh Codex session. Keep the provider guides beside the skills. To uninstall, remove only the three links you created. If you previously installed [`computegrid-cloud`](SKILL.md), it still routes requests to these skills.

## Plan, then run

Use a trusted script in your project that prints a score. Replace `train.py` with its path.

> Use $computegrid-plan to compare train.py on one CPU and one Tesla T4 across two providers. Use only existing allowances, with no extra spending. Only train.py may leave the project. Explain the choices and stop before submission.

Review the paying accounts and the evidence. A proposal reserves nothing. A held trial needs more evidence. An unassigned trial has no compatible destination. To plan offline, provide an existing `inventory.json` and ask for a saved-file review.

**Check billing before you run.** Only provider controls can enforce spending limits. A signed-in billing page may be needed to check automatic recharge or overages. Jobs can continue after you close your agent.

> Use $computegrid-run with the plan.json I supplied. Run both proposed trials once in parallel on the named accounts. Keep them private. Send only train.py. Use existing credits with no extra spending. Stop if either trial lacks coverage. Compare the scores and verify shutdown.

Keep the private run record outside the project. If the agent disconnects, give a new session `run.json` and ask it to check the original jobs without resubmitting. For an offline review, supply the saved outputs too and request no provider calls.

## What we tested

All eight connections returned live account information. What a provider exposes varies by account and product.

| Provider | Tool used for discovery | Live workload evidence |
| --- | --- | --- |
| [Hugging Face](providers/huggingface/SKILL.md) | `hf` | Runner verified a CPU Basic job. Earlier T4 job also passed. |
| [Modal](providers/modal/SKILL.md) | `modal` and Python SDK | Runner verified a Tesla T4 sandbox. Earlier CPU sandbox also passed. |
| [Kaggle](providers/kaggle/SKILL.md) | `kaggle` | Earlier private CPU scripts passed. A queued T4 was cancelled. |
| [Google Colab](providers/colab/SKILL.md) | `colab` | Earlier CPU and T4 sessions passed. |
| [Lightning AI](providers/lightning/lightning-studios/SKILL.md) | `lightning` and SDK | Earlier CPU Studio passed. The CLI alone had limited access. |
| [Nebius](providers/nebius/cloud/nebius-cloud-basics/SKILL.md) | `nebius` | Discovery only. No Cloud project was available. [Token Factory](providers/nebius/token-factory/SKILL.md) uses separate access. |
| [Baseten](providers/baseten/SKILL.md) | `baseten` | Discovery only. Sandbox funding was unverified. |
| [RunPod](providers/runpod/runpod/SKILL.md) | Hosted MCP connection | Discovery only. No prepaid balance was available. |

On 2 January 2027 the Hugging Face and Modal classifier processes overlapped for about 5.33 seconds by their host clocks. Both classified 253 of 297 digits correctly and agreed on every prediction. Both stopped. Existing credits covered usage. This small study tests correctness and concurrency.

## Privacy and licensing

ComputeGrid consists of instructions for your agent. It runs no central service and maintains no credential store. Your agent, its tools and the selected providers handle the data. Keep account inventories, logs and outputs private. Remove account names, resource IDs and credentials before sharing a report.

The [provider copies](providers/) include examples and scripts. Linking the skills does not run them. Some examples can create billable resources, configure SSH or start a network service. Review commands before approving them.

ComputeGrid's own files use [Apache 2.0](LICENSE). The provider copies retain their own licenses. [Baseten](providers/baseten/LICENSE) uses MIT. The other eight source trees include Apache 2.0 licenses. [Provider versions](providers/versions.json) records each repository, revision, path mapping and Git tree. The copies stay pinned when a CLI updates.
