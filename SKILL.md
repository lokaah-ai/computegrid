---
name: computegrid
description: Use ComputeGrid to discover cloud accounts and credits, choose where to run CPU or GPU work, execute approved trials in parallel, or verify and recover an existing run. Use when the user says “use ComputeGrid” or “use computegrid”.
---

# ComputeGrid

Resolve links from the real directory of this file. Read the linked instructions directly, including the bundled provider guides. The user only needs this skill.

- **“Use ComputeGrid”** on its own means [discover](.internal/computegrid-discover/SKILL.md) with existing sign-ins only. Show the inventory and stop. Respect any narrower scope.
- **Where could this run?** Follow [plan](.internal/computegrid-plan/SKILL.md). Explain the choices and stop before submission.
- **Run this workload.** Follow [run](.internal/computegrid-run/SKILL.md). It calls the planner for new work. Reuse the user's constraints and the current plan. Never launch held trials.
- **Check, resume or stop.** Follow [run](.internal/computegrid-run/SKILL.md) with the original record. Do not resubmit. Stay offline for a saved-results review.

Use the provider's own sign-in and tools. Never treat a plan, a successful login or a provider example as permission to share files, run work or spend. If the request is ambiguous, stay read-only.
