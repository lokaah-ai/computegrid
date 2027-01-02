---
name: computegrid-discover
description: Check live cloud compute, credits, quotas and active use across Kaggle, Colab, Hugging Face, Modal, Nebius, Lightning AI, Baseten and RunPod. Include every visible personal and organization account. Use for a read-only inventory, without launching workloads.
---

# ComputeGrid Discover

Answer three questions. What compute can the user see? Which account would pay? What still needs checking before a job can run?

## Check the accounts together

For a review of saved results, read only the supplied evidence and go straight to the inventory. Stay offline. Skip command help and connection checks.

For a live inventory, use the [pinned provider skills](../providers/versions.json) below. Resolve this file’s real path first if installed through a symlink. Follow references relative to the file that contains them. Read the provider guide before using the installed tool’s help.

Start an independent read for each provider in parallel. Default to all eight unless the user narrows the scope. Record start and finish times. A failure on one account must leave the other checks running.

Use existing sessions through official CLIs, SDKs or connected MCP tools. Use only free, read-only metadata calls. Skip setup or update steps in provider guides. Never open a browser, log in, change defaults, install or update anything, upload files, allocate compute, call a model or change billing. Keep credentials out of commands and evidence. Select only the fields needed from identity and job responses.

Enumerate visible profiles, workspaces, teams and organizations. Query each through its own explicit scope, including non-default profiles. Follow pagination for accounts, balances and current resources. Prefer aggregate usage over reading old jobs one by one. On a rate limit, stop that provider and flag the incomplete check. If a tool exposes only the current identity, say so. Keep inaccessible accounts in the report with the reason. Never infer a zero balance from missing data.

## Read each provider’s instructions

| Provider | What to check |
| --- | --- |
| [Kaggle](../providers/kaggle/SKILL.md) | Read [GPU and TPU quota](../providers/kaggle/references/quota.md) including reset time. Parse from the CSV header after any version notice. For [kernel status](../providers/kaggle/references/kernels.md), check only the latest run from `kernels list --mine --sort-by dateRun`. Label this a sample. Leave total activity, CPU availability and queue time unknown unless reported. |
| [Colab](../providers/colab/SKILL.md) | Use an existing login only. Disable browser launch and interactive input. If that is unavailable, skip the read. Check `colab usage` and `colab sessions` with a fresh private `--config` to protect session records. Record units, burn rate and assignments. Device options are not reservations. |
| [Hugging Face](../providers/huggingface/SKILL.md) | Count stored sign-ins without saving tokens. From `hf auth whoami --raw`, select only organization names, roles and billing flags. Check `hf billing credits info` and active Jobs for the user and again with `--namespace` for every organization. Record expiry and credit type. Check `hf jobs hardware` and Spaces ZeroGPU seconds separately. |
| [Modal](../providers/modal/SKILL.md) | Use `modal profile list --json`. Select each profile per command. Check environments, containers and active sandboxes, then workspace billing summary, itemized report and rates. Flag discrepancies. Charges do not reveal unused credits. |
| [Nebius](../providers/nebius/cloud/nebius-cloud-basics/SKILL.md) | Set `AI_AGENT` per the guide before even asking for help. Follow the CLI preflight for every profile. Check tenants, projects, [quota](../providers/nebius/cloud/nebius-capacity-quotas/SKILL.md), [pricing](../providers/nebius/cloud/nebius-billing/SKILL.md) and [jobs](../providers/nebius/cloud/nebius-serverless-jobs/SKILL.md) where scoped. Check [Token Factory](../providers/nebius/token-factory/SKILL.md) independently for hosted inference. |
| [Lightning AI](../providers/lightning/lightning-billing/SKILL.md) | Check the user, each organization and each teamspace wallet separately. If `lightning api` is missing, use the authenticated SDK for the billing guide’s balance GETs. Keep plan limits separate. Check cloud health, [machines](../providers/lightning/lightning-cost-estimation/SKILL.md), [Studios](../providers/lightning/lightning-studios/SKILL.md) and [Jobs](../providers/lightning/lightning-jobs/SKILL.md). Distinguish a free Studio from a stopped one. |
| [Baseten](../providers/baseten/SKILL.md) | List [profiles and teams](../providers/baseten/references/baseten-cli.md). Check training capacity, sandboxes and billing per workspace. Separate prior usage from remaining credits and tool calls from compute. |
| [RunPod](../providers/runpod/runpod/SKILL.md) | Check [MCP](../providers/runpod/runpod-mcp/SKILL.md) independently of `runpodctl`. OAuth can work when the CLI has no key. Read [balance and resources](../providers/runpod/runpod-cost-audit/SKILL.md) including retained storage, then [stock](../providers/runpod/runpod-discovery/SKILL.md) by product and cloud. Hardware types can overlap. |

If Codex does not show RunPod tools, check for an existing enabled connection with `codex mcp list`. If present, use the host’s MCP client. In `codex app-server`, use an ephemeral thread, check `mcpServerStatus/list` for that server and use `mcpServer/tool/call` for the provider’s read-only tools. Confirm access with `list-endpoints`. A configured server alone proves nothing.

## Show one inventory

Lead with one row per provider covering accounts, remaining balances or quota, hardware, active use and unknowns. For live checks save `inventory.json` and `REPORT.md` in a new private folder outside the repo. Use `umask 077` and a unique directory under `${XDG_STATE_HOME:-$HOME/.local/state}/computegrid-cloud/`. Give the user the paths. Include observation times, tool versions, skill revisions and evidence for each account.

In JSON use `providers` keyed by provider, each with an `accounts` list. For each account include its scope, access, balances with units and expiry, capacity, active use and any gaps. Use `null` for unknown values. Keep failures and dated prior results distinct from live observations.

Match results by account, product and time. A failed login on one client does not cancel a successful read on another. Keep both observations. Flag conflicting amounts instead of choosing one silently.

Count each wallet once. Keep original units and separate billing scopes. If totals are useful, sum only distinct balances in the same currency and label the sum **visible**. Never add a wallet breakdown to its total. Listing jobs or seeing credit does not prove submission permission. If permissions, overage protection or product coverage are unclear, flag that scope before use. End at discovery.
