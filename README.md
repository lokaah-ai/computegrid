# ComputeGrid Cloud

One agent skill for comparing experiments across Kaggle, Google Colab, Hugging Face Jobs, Modal, Nebius, Lightning AI, Baseten, RunPod and Prime Intellect.

Give the agent a question, a trusted workload and a spending limit. It uses your existing provider sign-ins and saves a private note with the results and any resources still running.

[Read the skill](SKILL.md) · [Why it works this way](PHILOSOPHY.md)

## Try it without installing the skill

Open this folder with your coding agent. Start with a plan.

> Read SKILL.md. Which providers can I use with my existing accounts? Check hardware, costs and limits. Report anything you can’t verify. Don’t sign me in, upload files or launch jobs.

You only need tools and accounts for the providers you choose. The skill links to each provider’s instructions. A listed provider still needs an eligible account and funding for the specific workload.

On Nebius, use [Token Factory](https://docs.tokenfactory.nebius.com/ai-models-inference/playground) for hosted model calls and [Serverless Jobs](https://github.com/nebius/skills/blob/main/skills/nebius-serverless-jobs/SKILL.md) for CPU or GPU containers. Check funding for each separately. A Token Factory balance alone cannot establish that a GPU job is covered.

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
