# From installation to a first result

[ComputeGrid](../README.md) / Getting started

## Before installing

Install Git and an agent CLI that can load plugins and run provider tools. ComputeGrid is public, so you can install it without a GitHub account. If the installer cannot reach the repository, try `git ls-remote https://github.com/lokaah-ai/computegrid.git HEAD` in the same terminal. Keep keys and tokens out of chat.

No separate service, compiler or Node installation is required by ComputeGrid. Your agent and providers may have their own prerequisites.

**Upgrading from an older ComputeGrid?** Check for an earlier `computegrid` folder in `~/.agents/skills`, `~/.claude/skills` and `~/.codex/skills`. A copy that mentions `computegrid-alpha protected` points to the retired service. Cursor can also load Claude's skills. Move old ComputeGrid folders and individual workflow links outside the agent's skill directories for safekeeping. Leave unrelated skills and provider credentials alone. Start a new session after installing the plugin.

## Install ComputeGrid

Run the command for your agent once in a terminal.

### Codex

```sh
codex plugin marketplace add https://github.com/lokaah-ai/computegrid.git && codex plugin add computegrid@lokaah-ai
```

### Claude Code

```sh
claude plugin install computegrid --marketplace https://github.com/lokaah-ai/computegrid.git
```

### Cursor CLI

We verified installation on the Grok Build version of `cursor-agent`. Review the [plugin](../plugin.json) and its [skill](../skills/computegrid/SKILL.md) before using `--trust`.

```sh
cursor-agent plugin install https://github.com/lokaah-ai/computegrid.git --trust
```

## Start using ComputeGrid

Open a new chat in your project and say [Use ComputeGrid](../README.md#first-conversation). This checks your existing accounts without launching jobs.

## Check or remove the installation

| Client checked on macOS | Confirm the installation | Remove the plugin |
| --- | --- | --- |
| Codex CLI 0.174.0 | `codex plugin list --marketplace lokaah-ai` | `codex plugin remove computegrid@lokaah-ai` |
| Claude Code 2.1.358 | `claude plugin details computegrid@lokaah-ai` | `claude plugin uninstall computegrid@lokaah-ai` |
| Cursor CLI reporting Grok Build 2.0.15 | `cursor-agent plugin details computegrid` | `cursor-agent plugin uninstall computegrid` |

Each installation should expose one ComputeGrid skill. A client may qualify its name as `computegrid:computegrid`. If your CLI has no plugin command, check its version and plugin support. Removing a plugin does not stop jobs.

## What we tested

We tested all three install lines in a clean home directory. Each client loaded a single ComputeGrid skill. We then asked each agent to retrieve the CPU logs from [the live experiment](experiment/README.md) and compare them with the saved GPU output.

| Agent | Result |
| --- | --- |
| Codex | Fetched the Hugging Face logs and confirmed all 297 predictions and targets matched. |
| Claude Code | Independently retrieved the logs and confirmed the same result. |
| Cursor CLI | Found the installed skill. The model hit a usage limit before it could read the files. Live execution remains unverified. |

We ran the experiment once. The agents checked its results without submitting more jobs. A model usage limit and a cloud provider balance are separate. Installing the plugin does not include either.

## Connect a provider

Start with one account you already use. Run the provider's own sign-in in a trusted terminal. If it already works, skip this step. The plugin has no account of its own.

| Provider | First sign-in or connection | What to check |
| --- | --- | --- |
| [Hugging Face](../references/providers/huggingface/SKILL.md) | `hf auth login` | Check personal and organization credits separately. Jobs and Spaces have different allowances. |
| [Modal](../references/providers/modal/SKILL.md) | `modal token new` for a new setup. Use a fresh profile and `--no-activate` if preserving an existing default. | Confirm the workspace, environment and remaining included credits. |
| [Kaggle](../references/providers/kaggle/references/auth.md) | `kaggle auth login` | GPU and TPU quotas are separate. Neither tells you how long a CPU queue will take. |
| [Colab](../references/providers/colab/SKILL.md) | Let `colab usage` use the provider's OAuth flow. | Verify the balance and that the command succeeded. An error followed by an empty list leaves activity unknown. |
| [Lightning AI](../references/providers/lightning/lightning-billing/SKILL.md) | `lightning login` | Personal, organization and teamspace wallets can differ. |
| [Nebius](../references/providers/nebius/cloud/nebius-cloud-basics/SKILL.md) | Set up the CLI profile yourself with the intended tenant and project. | Check AI Cloud and [Token Factory](../references/providers/nebius/token-factory/SKILL.md) separately. |
| [Baseten](../references/providers/baseten/references/baseten-cli.md) | `baseten auth login --web --no-switch` | Check the intended team. Tool-call credits alone do not establish sandbox funding. |
| [RunPod](../references/providers/runpod/runpod-mcp/SKILL.md) | Connect RunPod's MCP server in your agent and complete its sign-in. | Confirm available balance, active resources, storage and auto-pay. |

Open a new chat and ask **Use ComputeGrid to check only Hugging Face. Use my current sign-in.** Substitute any provider above. To check all eight, say **Use ComputeGrid**.

If the agent cannot refresh an existing sign-in, run the provider's read-only account check in a regular terminal and try again. Some clients must write to their own settings directory. Grant only the access needed. A denied billing page, empty wallet or missing project does not by itself mean a login expired.

## Permissions and costs

The agent can read your project and call tools with the permissions you give it. ComputeGrid includes no independent sandbox or billing enforcement. Tell the agent which files, accounts, machines and budget it may use.

For **no extra spending**, require coverage for compute, storage and transfers. If overages or automatic purchases are possible, keep that trial on hold. Review the provider's own settings when a CLI omits billing details. A spending estimate does not cap a bill.

## Return to a run

Keep the private paths your agent gives you. `inventory.json` records the accounts checked, `plan.json` records the proposal and `run.json` identifies submitted jobs. These records can contain account names, resource IDs and file paths.

> Use ComputeGrid to check these original jobs, retrieve the results and confirm shutdown. Do not resubmit.

For an offline review, supply the records and outputs and say so. A saved report tells you what was true at its last observation. If a job might still be active, check its original ID with the same provider before starting anything else.
