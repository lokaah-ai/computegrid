# ComputeGrid Cloud

Discover compute, choose where to run a workload and verify independent experiments across Kaggle, Google Colab, Hugging Face Jobs, Modal, Nebius, Lightning AI, Baseten and RunPod.

Give the agent a question, a trusted workload and a spending limit. It uses your existing provider sign-ins and saves a private note with the results and any resources still running.

[Discover accounts](computegrid-discover/SKILL.md) · [Plan assignments](computegrid-plan/SKILL.md) · [Run experiments](computegrid-run/SKILL.md) · [Provider versions](providers/versions.json) · [Why it works this way](PHILOSOPHY.md)

## Discover compute

Open this folder with your coding agent. You can try discovery without installing a skill.

> Read computegrid-discover/SKILL.md. Check all eight providers in parallel. Include every visible account, organization, credit and quota. Show what I can use without extra spending.

The agent returns one table and saves a private `inventory.json` and `REPORT.md`. A visible organization balance may require separate permission to run jobs. Discovery stops before allocation.

The agent tries existing sign-ins, provider-managed refresh and other configured profiles first. To allow a new sign-in if needed, ask in a fresh session.

> Use $computegrid-discover across all eight providers. Sign in through the provider only if needed. Ask me only for steps I must complete. No extra spending.

For a check without a new login, say “use existing sessions only.” Expired profiles stay visible. A working profile covers its own workspace. The agent never changes a working default to get around an expired login.

Keep the whole folder together. The agent reads the providers’ own instructions from [providers/](providers/) on demand. You only need tools, accounts and funding for the providers you use. You can read the skills offline. Checking capacity, pricing and account access still needs a live connection.

On Nebius, use [Token Factory](providers/nebius/token-factory/SKILL.md) for hosted model calls through the Nebius Physical AI workbench and [Serverless Jobs](providers/nebius/cloud/nebius-serverless-jobs/SKILL.md) for CPU and GPU containers. Check funding for each separately.

## Decide where to run

Give [computegrid-plan](computegrid-plan/SKILL.md) your actual program, the result you need and your constraints.

> Read computegrid-plan/SKILL.md. Plan a comparison of train.py on a CPU and a Tesla T4. Consider all eight providers. Only train.py could leave this folder. Use existing allowances with no extra spending. Explain the choices and stop before submission.

The planner uses discovery and the local provider guides. It saves a private `PLAN.md` and `plan.json` with proposed assignments, holds and exclusions. To plan offline, supply a saved `inventory.json`. A plan reserves nothing. Check availability and funding again before any run.

## Use it in other projects

For [Codex](https://developers.openai.com/codex/skills/), link the skills from the repository root. For discovery alone, run the first block. These links follow local edits and leave existing installations alone.

```sh
skills="$HOME/.agents/skills"
mkdir -p "$skills"
test -f computegrid-discover/SKILL.md &&
  test ! -e "$skills/computegrid-discover" && test ! -L "$skills/computegrid-discover" &&
  ln -s "$PWD/computegrid-discover" "$skills/computegrid-discover"
```

To add the planner, run this block. The planner can also read the bundled discovery skill directly.

```sh
skills="$HOME/.agents/skills"
mkdir -p "$skills"
test -f computegrid-plan/SKILL.md &&
  test ! -e "$skills/computegrid-plan" && test ! -L "$skills/computegrid-plan" &&
  ln -s "$PWD/computegrid-plan" "$skills/computegrid-plan"
```

For execution, link the runner. It uses the planner and provider guides in the same checkout.

```sh
skills="$HOME/.agents/skills"
mkdir -p "$skills"
test -f computegrid-run/SKILL.md &&
  test ! -e "$skills/computegrid-run" && test ! -L "$skills/computegrid-run" &&
  ln -s "$PWD/computegrid-run" "$skills/computegrid-run"
```

The [original entry point](SKILL.md) remains available for existing workflows.

```sh
skills="$HOME/.agents/skills"
mkdir -p "$skills"
grep -qx 'name: computegrid-cloud' SKILL.md &&
  test ! -e "$skills/computegrid-cloud" && test ! -L "$skills/computegrid-cloud" &&
  ln -s "$PWD" "$skills/computegrid-cloud"
```

In a fresh session, use `$computegrid-discover` for an inventory, `$computegrid-plan` for assignments and `$computegrid-run` to execute, resume or verify a study. To uninstall, remove only the links you created.

## Maintain provider versions

[versions.json](providers/versions.json) records each source, release or Git revision, license and Git tree. Each key names a folder under `providers/`. The `paths` map goes from upstream paths to their local destinations. A dot means the top of that copy.

Keep inventory, placement and execution decisions in their respective skills. Keep provider files unchanged, including licenses, examples and helpers. Upgrading a CLI leaves these copies in place. Modal’s optional documentation download and the wider [Nebius workbench documentation](https://github.com/nebius/nebius-physical-ai/tree/b6c6f87b546a7eceb6c2cf8dd46b2eed8b8e9ff2/docs) are external. Follow links beyond the bundled Token Factory guides from that revision.

To update one provider, choose a compatible upstream commit and review the changes. Rebuild just that folder from the mapped files so deleted files disappear too. Compare the copy with the originals and check its links. Stage the replacement, update its version entry and commit both together. Git retains earlier versions.

For example, after staging Kaggle, get its new `tree` value with `git rev-parse "$(git write-tree):providers/kaggle"`. Compare `git rev-parse HEAD:providers/kaggle` with the recorded `tree` to check the committed copy. Run `git status --short -- providers/kaggle` to see local edits.

## Run a study

This example assumes your own `train.py` prints a score.

> Use $computegrid-run. Compare train.py on one CPU and one Tesla T4 across two providers at the same time. Only train.py may leave this folder. Keep the trials private. Use existing allowances with no extra spending. Skip any route whose cost you can’t verify. Check both scores and confirm shutdown.

If you have a saved `plan.json`, supply its path and authorize the trials you want. Held and unassigned trials stay blocked. A changed placement needs a new plan. The runner saves `RUN.md` and `run.json` privately, including the exact provider references.

Later, give the agent the saved note and outputs.

> Use $computegrid-run to review this study from saved files only. Recheck the scores. Tell me when each resource was last checked and what remains unknown.

## What we verified

Live discovery checked all eight providers in parallel without starting a workload. It found both personal and organization balances on Hugging Face. A second Modal profile remained accessible when the default login expired. Some providers exposed usage without a remaining balance.

The planner compared a CPU trial and a Tesla T4 trial of a handwritten digit classifier against one live inventory spanning all eight providers. Two agents chose Kaggle for CPU and Colab for T4. Neither cleared the trials because the inventory could not confirm full cost coverage. Planning submitted no work.

For a live test, the agent checked billing settings in the providers’ dashboards and made a new plan. The runner used Hugging Face Jobs for CPU and a Modal sandbox for Tesla T4. The classifier processes overlapped for about 5.33 seconds. Both got 253 of 297 digits right and agreed on every prediction. The job finished and the sandbox exited. Existing credits covered usage.

In earlier tests, a Kaggle CPU and a Colab Tesla T4 ran the same classifier. Both got 253 of 297 images right and made the same 44 mistakes. A second agent repeated the live comparison and confirmed both runs ended.

A separate local check matched every prediction and target in eleven saved cloud results from Kaggle, Colab, Hugging Face, Modal and Lightning AI.

A free Lightning AI CPU Studio matched all 297 predictions. The Lightning CLI could inspect and stop the Studio. Its command and file requests were denied, so the test ran in the signed-in Studio editor. We verified the saved results and confirmed the Studio stopped.

## Limits

There is no ComputeGrid service, credential store or local compute backend. Provider controls enforce spending limits. The skill cannot enforce a cap. Remote jobs may keep running after you close the agent. Keep the private note so you can check them without submitting again.
