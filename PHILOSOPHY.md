# Why ComputeGrid Cloud exists

A researcher should be able to ask one agent to compare trials across cloud accounts they already use and come back later to check the results.

## Work backwards from a result

Start with a question the experiment can answer. For each provider, find out what its own tools can run, what survives when the run ends and how to find that exact run again.

Keep each provider’s strengths. A Kaggle notebook version, a Colab session, a Hugging Face job and a Modal function call can all contribute to one comparison.

## Keep the division of work simple

- The owner decides which files can leave the project, which resources may run and what may be spent.
- The provider manages sign-in, infrastructure, execution and billing.
- The agent plans the trials, keeps the evidence and checks the result.

When a reply goes missing, preserve the original reference. Investigate before spending again. An honest unknown is more useful than a second untracked job.

## Before adding software

Show a real case that fails. Check the provider’s tools first. Then see whether clearer instructions let a fresh agent finish the same task safely. Add code only for a gap that remains.
