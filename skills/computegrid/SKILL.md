---
name: computegrid
description: Use ComputeGrid to check cloud compute and credits, choose where to run CPU or GPU work, execute approved trials in parallel, or verify and recover an existing run. Use when the user says “Use ComputeGrid”.
---

# ComputeGrid

Resolve the links below from the real directory of this file. Open the linked instructions and the relevant provider guides in the installed plugin. Use the current agent's own tools and connected accounts.

- **“Use ComputeGrid”** by itself means [discover](../../references/computegrid-discover/SKILL.md) with existing sign-ins only. Show the inventory and stop. Respect a narrower scope.
- **Where could this run?** Follow [plan](../../references/computegrid-plan/SKILL.md). Explain the options and stop before submission.
- **Run this workload.** Follow [run](../../references/computegrid-run/SKILL.md). It calls the planner for new work. Reuse the user's constraints and current plan. Never launch held trials.
- **Check, resume or stop.** Follow [run](../../references/computegrid-run/SKILL.md) with the original record. Do not resubmit. Stay offline for a saved-results review.

Use the provider's own sign-in. A client-specific fallback applies only inside that client. For RunPod, prefer the current host's connected MCP tools. If a tool or permission is missing, report the gap and continue the other checks. A failed check leaves usage unknown even if a CLI also prints an empty list.

A plan, sign-in or provider example grants no permission to upload files, launch work or spend. If the request is ambiguous, stay read-only.
