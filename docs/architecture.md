# How ComputeGrid works

[ComputeGrid](../README.md) / Architecture

One skill connects a question to the providers that can answer it. Suppose you want to know whether a CPU and a GPU will classify the same digits identically.

![An agent uses ComputeGrid to discover accounts, plan placements and run approved trials through the providers' tools.](media/architecture.svg)

| Step | Decision | Evidence |
| --- | --- | --- |
| [Discover](../references/computegrid-discover/SKILL.md) | Which account has a CPU, which has a T4 and who would pay? | An inventory of balances, capacity, permissions and unknowns. |
| [Plan](../references/computegrid-plan/SKILL.md) | Can both trials run in parallel within the user's limits? | A proposal with reasons, cost assumptions and holds. Nothing starts here. |
| [Run](../references/computegrid-run/SKILL.md) | Did the approved program run on the requested devices, what did it return and did both resources stop? | Original provider IDs, output hashes, per-trial results and cleanup evidence. |

In the [digits experiment](experiment/README.md), the answer was yes. Two identical scores would not have proved it. Comparing the actual predictions showed that the two devices made exactly the same mistakes.

## Where the implementation lives

- [The entry point](../skills/computegrid/SKILL.md) selects a workflow based on the request. Its links resolve inside the plugin. A bare request stops after discovery.
- [The three workflows](../references/) contain the cross-provider decisions. They live outside the agent's skill discovery directory, so users see a single entry.
- [Provider guides](../references/providers/) contain upstream instructions, examples and supporting files. The [version manifest](../references/providers/versions.json) records the source commits and file trees. Eight providers use nine source trees because Nebius has separate products.
- [The portable manifest](../plugin.json) identifies the package. [Codex](../.agents/plugins/marketplace.json) and [Claude Code](../.claude-plugin/marketplace.json) read their own catalogs. [Claude's manifest](../.claude-plugin/plugin.json) names the same plugin. The Cursor CLI we tested reads the portable package directly.

The providers own the infrastructure and credentials. The agent uses the provider's CLI, SDK or connected MCP tools. For example, the RunPod fallback that mentions Codex applies only in Codex. Other clients need their own RunPod connection.

## What survives a closed chat

The provider keeps its job or sandbox record according to its retention policy. The agent saves evidence locally. There is no always-on ComputeGrid scheduler, shared reservation database or automatic recovery service. An uncertain submission requires investigation. A lost reply alone never justifies launching a second job.

[Design principles](../PHILOSOPHY.md) · [Installation and permissions](setup.md)
