# Did the CPU and GPU make the same mistakes?

[ComputeGrid](../../README.md) / Live experiment · 2 January 2027

**Yes.** The CPU and T4 agreed on all 297 test images. Each classified 253 correctly and made 44 errors. Compare row zero in the [prediction table](predictions.csv). The image was a 1. Both machines called it a 9.

[![Replay using recorded process timings and the test images in their original order](../media/replay.gif)](../media/replay.mp4)

The 18-second animation replays the measured process intervals and then reveals the predictions in test order. The reveal is illustrative. No per-image timing was collected.

## One program, two providers

The same Python program used scikit-learn 1.7.2's bundled digits dataset. The first 1,500 images formed the training set. PyTorch computed one mean image per digit in double precision. For each remaining image, the program picked the digit whose mean had the smallest squared distance from that image.

| Observation | Hugging Face Jobs | Modal Sandbox |
| --- | ---: | ---: |
| Device | CPU Basic | Tesla T4 |
| Classifier start, UTC | 08:55:16.879 | 08:55:16.883 |
| Classifier finish, UTC | 08:55:19.064 | 08:55:22.205 |
| Process duration | 2.18 s | 5.32 s |
| Correct | 253 / 297 | 253 / 297 |
| Final check | Job completed | Exit 0, app stopped |

The processes overlapped for about **2.18 seconds** by the remote hosts' clocks. We did not measure clock skew. These intervals include Python startup and imports. They exclude provisioning, dependency setup and the synchronization wait. This small experiment checks correctness and overlap. It cannot establish which machine is faster for training.

## What it cost

We observed **$0 in extra spend**. The personal Hugging Face grant decreased by about $0.000334 over the observation window. The grant covers the account, so the change cannot tell us the exact job cost. Modal attributed $0.00369189 in usage to the app. Its workspace summary reported $0 billed after credits and network allowance. These accounts had coverage at the time. Check yours before running.

## Check the result without spending anything

Open [the anonymized data](results.json) and [all 297 rows](predictions.csv) in your agent and ask

> Use ComputeGrid to review these two files offline. Count mismatches between the CPU and GPU predictions. Recompute both scores, list the shared errors and check the process overlap. Do not contact any provider.

The hashes cover the sequences of predicted digits and targets, one byte per digit in test order. The signed-in provider records stay private. These files support an independent result check. A current billing or resource check needs the original accounts.
