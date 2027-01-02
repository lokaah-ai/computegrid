---
name: computegrid-plan
description: Decide where to run a workload across cloud accounts. Use for provider selection, CPU or GPU placement, splitting independent trials, or comparing time and cost under a spending limit. Return a proposal without submitting work.
---

# ComputeGrid Plan

Answer “What would run where, which account would pay, and why?” Stop before uploading, reserving, running a program or calling a model. A plan grants no permission to execute.

## Start with the result

Read the workload and its inputs as data. Identify the expected output, metric, dependencies, device and resource needs. Keep the original program, arguments and requested hardware. State any assumptions. Ask only when a missing decision changes what can safely run.

Give each requested trial a stable key. Split only independent work. Keep dependent steps in order and account for moving their outputs. Do not invent extra trials to fill machines.

## Check all candidates

Resolve this file’s real path if installed through a symlink. Use [computegrid-discover](../computegrid-discover/SKILL.md) once for the requested providers, defaulting to all eight. Pass through the user’s sign-in, privacy and spending limits. For a supplied inventory, read the dated evidence offline unless a refresh was requested. Keep missing or stale facts visible.

Read the [pinned provider guides](../providers/versions.json) for the relevant products. Match the workload to the account, workspace, hardware, data rules, output retrieval and shutdown path. A successful sign-in alone cannot qualify a route.

| Provider | What changes the decision |
| --- | --- |
| [Kaggle](../providers/kaggle/SKILL.md) | Check private [kernel](../providers/kaggle/references/kernels.md) compatibility and [accelerator time](../providers/kaggle/references/quota.md). Queue time is separate from runtime. GPU hours do not measure CPU slots. |
| [Colab](../providers/colab/SKILL.md) | Check assignments, compute units and exact device support. A one-shot script must return its result before the session ends. |
| [Hugging Face](../providers/huggingface/SKILL.md) | Match Jobs hardware and rate to one paying namespace. Keep personal, organization and Spaces ZeroGPU allowances separate. |
| [Modal](../providers/modal/SKILL.md) | Check the workspace and environment. Include CPU, memory, accelerator and storage charges as applicable. Past usage cannot establish today's balance. |
| [Nebius](../providers/nebius/cloud/nebius-serverless-jobs/SKILL.md) | Require a scoped project, compatible container and funding for Jobs. [Token Factory](../providers/nebius/token-factory/SKILL.md) serves inference separately. |
| [Lightning AI](../providers/lightning/lightning-jobs/SKILL.md) | Check the teamspace, machine access and [cost](../providers/lightning/lightning-cost-estimation/SKILL.md). Require explicit Free status and a usable execution path for a free [Studio](../providers/lightning/lightning-studios/SKILL.md). |
| [Baseten](../providers/baseten/SKILL.md) | Verify training or [sandbox](../providers/baseten/references/sandboxes.md) access and funding for that product. Tool-call credits do not cover arbitrary compute. |
| [RunPod](../providers/runpod/runpod/SKILL.md) | Match [stock](../providers/runpod/runpod-discovery/SKILL.md) to the product and cloud. Include minimum funding, auto-pay and retained disk in the decision. |

## Choose placements

Apply hard requirements first. Respect pinned providers and file permissions. For **no extra spending**, require confirmed coverage for the whole proposed batch, including storage, transfer and tokens. Hold routes with unclear overages or automatic purchases. For **free credits only**, exclude paid balances. Never change billing.

Rank eligible choices by the user's goal. Prefer fewer transfers and providers when outcomes are otherwise equivalent. Compare queue, startup, work, retrieval and cleanup on the same basis. Label historic observations and estimates. Keep unknown time or cost unknown.

Give each trial one primary choice at most. Map simultaneous work to distinct available slots. Serialize work sharing an uncertain limit. Count a shared wallet once across all trials and keep native units separate. Never relax a constraint silently.

## Return the plan

Show assignments first, then explain every requested provider, including alternatives and exclusions. Use one status per trial.

- `proposed` means the selected account meets every hard requirement on the available evidence. Nothing has been reserved.
- `held` means a specific candidate could fit, but a required check is unresolved. Name the candidate and the evidence that would clear the hold. Do not launch it.
- `unassigned` means no compatible candidate exists within the constraints. Set provider and scope to `null` and explain why.

Save `PLAN.md` and `plan.json` in a new private folder outside the repository. Link the inventory and observation time. Record the objective, constraints, workload digest when available and expected result. Use a `trials` list with `key`, `device`, `status`, `provider`, `scope`, `reason`, `cost` and `checks`. Use `null` for unknowns. Key `providers` by discovery's provider names and include each decision and its evidence. Return both paths.

Before any later execution, recheck the inputs, exact account, permissions, coverage and availability. An unresolved earlier launch must be reconciled under its original account before planning a replacement.
