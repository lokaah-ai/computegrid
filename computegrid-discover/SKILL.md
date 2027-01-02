---
name: computegrid-discover
description: Check compute, credits, quotas and active use across Kaggle, Colab, Hugging Face, Modal, Nebius, Lightning AI, Baseten and RunPod. Reuse or restore provider sign-ins for a live inventory of personal and organization accounts. Never launch workloads.
---

# ComputeGrid Discover

Answer three questions. What compute can the user see? Which account would pay? What still needs checking before a job can run?

## Check the accounts together

For a review of saved results, read only the supplied evidence and go straight to the inventory. Stay offline. Skip command help and connection checks.

For a live inventory, use the [pinned provider skills](../providers/versions.json) below. Resolve this file’s real path first if installed through a symlink. Follow references relative to the file that contains them. Read the provider guide before using the installed tool’s help.

Start an independent read for each provider in parallel. Default to all eight unless the user narrows the scope. Record start and finish times. A failure on one account must leave the other checks running.

Use only free, read-only account and resource checks. Sign-in is the only allowed setup step when authorized. Never install or update tools, create accounts, enable billing, change plans, upload files, allocate compute or call a model. Keep secrets out of commands, chat, logs and evidence. Select only needed fields from responses.

## Let the provider handle sign-in

1. Start noninteractively. Verify a session with an authenticated read. Let the official CLI, SDK or MCP client refresh its own session. A saved profile or public catalog alone proves nothing.
2. If access is missing or expired, try the other configured profiles and official clients before starting a login. Select profiles per command. Verify the account and workspace. For a general inventory, use every working account and leave unavailable profiles listed. Never substitute a different account for one the user named.
3. If no session covers a requested provider or explicitly named account, start its native sign-in once when authorized. Respect existing-session-only, no-browser and read-only requests. Preserve working defaults and credentials. Never force, revoke or replace a login. Use a browser only for the provider’s own sign-in.
4. Ask only when the provider needs the user to choose an account, approve access or complete a private sign-in. Tell them where to act. Never request a password, code or key in chat. Continue other checks. After sign-in, repeat the authenticated read and verify the intended scope. If it fails or is cancelled, report the gap and stop that login attempt.

Missing project IDs, a denied billing permission, empty credits, rate limits and outages do not establish an expired login. Report the gap without starting another login.

Enumerate visible profiles, workspaces, teams and organizations. Query each through its own explicit scope, including non-default profiles. Follow pagination for accounts, balances and current resources. Prefer aggregate usage over reading old jobs one by one. On a rate limit, stop that provider and flag the incomplete check. If a tool exposes only the current identity, say so. Keep inaccessible accounts in the report with the reason. Never infer a zero balance from missing data.

## Read each provider’s instructions

| Provider | What to check |
| --- | --- |
| [Kaggle](../providers/kaggle/SKILL.md) | Use [`kaggle auth login`](../providers/kaggle/references/auth.md) if needed. Read [GPU and TPU quota](../providers/kaggle/references/quota.md) including reset time. Parse from the CSV header after any version notice. Sample only the latest [kernel status](../providers/kaggle/references/kernels.md) from `kernels list --mine --sort-by dateRun`. Leave total activity and queue time unknown unless reported. |
| [Colab](../providers/colab/SKILL.md) | Check `colab usage` and `colab sessions` with a fresh private `--config` to protect session records. Suppress interactive fallback on the first pass. Use existing ADC where configured or the CLI’s own OAuth flow when authorized. Never run `colab auth` for CLI login. Record units, burn rate and assignments. |
| [Hugging Face](../providers/huggingface/SKILL.md) | Count stored sign-ins without saving tokens. From `hf auth whoami --raw`, select only organization names, roles and billing flags. Check `hf billing credits info` and active Jobs for the user and again with `--namespace` for every organization. Record expiry and credit type. Check `hf jobs hardware` and Spaces ZeroGPU seconds separately. |
| [Modal](../providers/modal/SKILL.md) | Use `modal profile list --json` and verify each with `MODAL_PROFILE=<name> modal environment list --json`. If sign-in is needed, use `modal token new --profile <unused-name> --no-activate`. Check containers, active sandboxes, billing summary, itemized report and rates. Flag discrepancies. |
| [Nebius](../providers/nebius/cloud/nebius-cloud-basics/SKILL.md) | Set `AI_AGENT` per the guide before even asking for help. Follow the CLI preflight for every profile. Check tenants, projects, [quota](../providers/nebius/cloud/nebius-capacity-quotas/SKILL.md), [pricing](../providers/nebius/cloud/nebius-billing/SKILL.md) and [jobs](../providers/nebius/cloud/nebius-serverless-jobs/SKILL.md) where scoped. Check [Token Factory](../providers/nebius/token-factory/SKILL.md) independently for hosted inference. |
| [Lightning AI](../providers/lightning/lightning-billing/SKILL.md) | Check the user, each organization and each teamspace wallet separately. If `lightning api` is missing, use the authenticated SDK for the billing guide’s balance GETs. Keep plan limits separate. Check cloud health, [machines](../providers/lightning/lightning-cost-estimation/SKILL.md), [Studios](../providers/lightning/lightning-studios/SKILL.md) and [Jobs](../providers/lightning/lightning-jobs/SKILL.md). Distinguish a free Studio from a stopped one. |
| [Baseten](../providers/baseten/SKILL.md) | List [profiles and teams](../providers/baseten/references/baseten-cli.md). Check training capacity, sandboxes and billing per workspace. Separate prior usage from remaining credits and tool calls from compute. |
| [RunPod](../providers/runpod/runpod/SKILL.md) | Check [MCP](../providers/runpod/runpod-mcp/SKILL.md) independently of `runpodctl`. OAuth can work when the CLI has no key. Read [balance and resources](../providers/runpod/runpod-cost-audit/SKILL.md) including retained storage, then [stock](../providers/runpod/runpod-discovery/SKILL.md) by product and cloud. Hardware types can overlap. |

For login only, use Hugging Face browser login through `hf auth login`, `lightning login`, `baseten auth login --web --no-switch`, or the configured RunPod MCP host’s OAuth flow. Follow Nebius’s human-only profile setup rule. Token Factory requires separate access. Do not generate API keys to complete an inventory.

If Codex does not show RunPod tools, check for an existing enabled connection with `codex mcp list`. If present, use the host’s MCP client. In `codex app-server`, use an ephemeral thread, check `mcpServerStatus/list` for that server and use `mcpServer/tool/call` for the provider’s read-only tools. Confirm access with `list-endpoints`.

## Show one inventory

Lead with one row per provider covering accounts, remaining balances or quota, hardware, active use and unknowns. For live checks save `inventory.json` and `REPORT.md` in a new private folder outside the repo. Use `umask 077` and a unique directory under `${XDG_STATE_HOME:-$HOME/.local/state}/computegrid-cloud/`. Give the user the paths. Include observation times, tool versions, skill revisions and evidence for each account.

In JSON use `providers` keyed by provider, each with an `accounts` list. Include `scope`, `access`, `auth`, `balances`, `capacity`, `active_use` and `gaps` for each account. Each balance has `remaining`, `unit`, `kind` and `expires_at`. Use `null` for unknowns. Keep dated prior results separate.

Record `auth.client`, `auth.check` and `auth.outcome` (`reused`, `refreshed`, `fallback`, `signed_in` or `unresolved`). Use `refreshed` only if the client confirmed a refresh. Keep failed attempts alongside successes. Match results by account, product and time. Flag conflicting amounts.

Count each wallet once. Keep original units and separate billing scopes. If totals are useful, sum only distinct balances in the same currency and label the sum **visible**. Never add a wallet breakdown to its total. Listing jobs or seeing credit does not prove submission permission. If permissions, overage protection or product coverage are unclear, flag that scope before use. End at discovery.
