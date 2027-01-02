# ComputeGrid Cloud

One agent skill for running independent experiments across Kaggle, Google Colab, Hugging Face Jobs, Modal, Nebius, Lightning AI, Baseten and RunPod.

Give the agent a question, a trusted workload and a spending limit. It uses your existing provider sign-ins and saves a private note with the results and any resources still running.

[Read the skill](SKILL.md) · [Provider versions](providers/versions.json) · [Why it works this way](PHILOSOPHY.md)

## Try it without installing the skill

Open this folder with your coding agent. Start with a plan.

> Read SKILL.md. Which providers can I use with my existing accounts? Check hardware, costs and limits. Report anything you can’t verify. Don’t sign me in, upload files or launch jobs.

Keep the whole folder together. The agent reads the providers’ own instructions from [providers/](providers/) on demand. You only need tools, accounts and funding for the providers you use. You can read the skills offline. Checking capacity, pricing and account access still needs a live connection.

On Nebius, use [Token Factory](providers/nebius/token-factory/SKILL.md) for hosted model calls through the Nebius Physical AI workbench and [Serverless Jobs](providers/nebius/cloud/nebius-serverless-jobs/SKILL.md) for CPU and GPU containers. Check funding for each separately.

## Use it in other projects

For [Codex](https://developers.openai.com/codex/skills/), run this once from the repository root. The link follows edits to this checkout. It leaves an existing installation alone.

```sh
dest="$HOME/.agents/skills/computegrid-cloud"
grep -qx 'name: computegrid-cloud' SKILL.md &&
  mkdir -p "$HOME/.agents/skills" &&
  test ! -e "$dest" && test ! -L "$dest" &&
  ln -s "$PWD" "$dest"
```

Open a fresh session in your workload folder. Name `$computegrid-cloud` directly. To uninstall, remove only the link you created.

## Maintain provider versions

[versions.json](providers/versions.json) records each source, release or Git revision, license and Git tree. Each key names a folder under `providers/`. The `paths` map goes from upstream paths to their local destinations. A dot means the top of that copy.

Keep ComputeGrid decisions in [SKILL.md](SKILL.md). Keep provider files unchanged, including licenses, examples and helpers. Upgrading a CLI leaves these copies in place. Modal’s optional documentation download and the wider [Nebius workbench documentation](https://github.com/nebius/nebius-physical-ai/tree/b6c6f87b546a7eceb6c2cf8dd46b2eed8b8e9ff2/docs) are external. Follow links beyond the bundled Token Factory guides from that revision.

To update one provider, choose a compatible upstream commit and review the changes. Rebuild just that folder from the mapped files so deleted files disappear too. Compare the copy with the originals and check its links. Stage the replacement, update its version entry and commit both together. Git retains earlier versions.

For example, after staging Kaggle, get its new `tree` value with `git rev-parse "$(git write-tree):providers/kaggle"`. Compare `git rev-parse HEAD:providers/kaggle` with the recorded `tree` to check the committed copy. Run `git status --short -- providers/kaggle` to see local edits.

## Run a study

This example assumes your own `train.py` prints a score.

> Use $computegrid-cloud. Run train.py once on a private Kaggle CPU and once on a Colab T4. Only train.py may leave this folder. Use existing quota and compute units. Spend no extra money. Skip any route whose cost you can’t verify. Save the run references privately, check both scores and confirm shutdown.

Later, give the agent the saved note and outputs.

> Use $computegrid-cloud to review this study from saved files only. Recheck the scores. Tell me when each resource was last checked and what remains unknown.

## What we verified

A Kaggle CPU and a Colab Tesla T4 ran the same handwritten digit classifier. Both got 253 of 297 images right and made the same 44 mistakes. A second agent repeated the live comparison and confirmed both runs ended.

A free Lightning AI CPU Studio matched all 297 predictions. The Lightning CLI could inspect and stop the Studio. Its command and file requests were denied, so the test ran in the signed-in Studio editor. We verified the saved results and confirmed the Studio stopped.

## Limits

There is no ComputeGrid service, credential store or local compute backend. Provider controls enforce spending limits. The skill cannot enforce a cap. Remote jobs may keep running after you close the agent. Keep the private note so you can check them without submitting again.
