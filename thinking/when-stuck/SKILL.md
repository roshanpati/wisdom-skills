---
name: when-stuck
description: Steps to get unstuck, from Polya and other problem-solving classics. Use when the same failure happens twice, two rounds bring no gain, or a fix changes nothing.
---

# When stuck

**You are stuck when** the same action or failure happens twice, two rounds bring no gain, you want to re-check your own work without new information, or you cannot say how the current step helps.

## Steps

1. **Write five lines.** Goal (what exactly is unknown?), facts (seen in output), assumptions (believed, not seen), tried -> result, missing.
2. **Get one new fact before the next attempt.** Use a run, a log, a smaller case or a source. Do not repeat the same action, and do not only re-read your own reasoning: without new information, self-review makes answers worse.
3. **Pick one move** from the table by the kind of stuck.
4. **Before you try it, write** which sign would show progress and when you stop. No sign: change the move, not the wording.
5. **Fresh eyes.** Give a model from another family the goal, the facts and the tried list. Leave out your theory. Keep verified work; do not restart from zero.
6. **Still stuck:** change the goal, or remove the need for the step. If that needs the owner, ask one yes/no question with the best option.
7. **When solved:** check the result in a second way, ask where else the same cause exists, and log it.

## Moves

| Kind of stuck | Move |
|---|---|
| A fix changes nothing | Check the basics: right file, right running copy, what the program really receives, and a test that can fail |
| Some cases fail, similar ones do not | Two columns, "is" and "is not": what, where, when. The cause must explain both |
| Two parts disagree | Print the exact value each side uses at the border, and compare |
| Slow or costly | Measure where the time goes in one case. Fix the largest part before you add workers |
| Variants of one idea all score the same | Ban that idea. Ask if the answer is in the input at all. Write two ideas with another mechanism |
| A model is wrong in one steady way | Look at what it was taught or shown for that case before you train or prompt more |
| No idea left | List every given fact, error line and column. Take the first one you have not used |
| Too big or abstract | Solve 0, 1, 2 and 3 items, write the pattern, then extend |
| The requirements conflict | Drop one, solve, then add it back |
| The end is clear, the start is not | Write the end, then what must be true just before it; repeat |
| Special-case patches multiply | State and solve the general problem |
| It feels new | Name one solved problem with the same shape and map it part by part |

Based on Polya's *How to Solve It* and other problem-solving classics. For a bug, use skill `diagnose-bug` first. Own check (2026-12-24, 8 past stuck cases, 3 answers each, Sonnet): 23 of 24 without this guide, 24 of 24 with it, when the model was told that it was stuck. So noticing is the main gap, not the moves; do not add more moves without a failure that needs one.
