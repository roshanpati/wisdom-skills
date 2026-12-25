---
name: diagnose-bug
description: Debug loop for bugs, crashes, flaky tests and perf regressions. Use when something is broken, throwing, failing or slow and the cause isn't already known.
---

# Diagnose bug

Adapted from mattpocock/skills `diagnosing-bugs`. Core rule: **no hypothesis before a red loop.** A red loop is one command that fails on this exact bug.

Redact secrets in every command, output and log you show (`<REDACTED>`); keep credentials in env vars, never inline.

## Phase 1: build a red loop (most of the effort goes here)

Start from the project's canonical loop and narrow it to this bug:

| Project | Canonical loops |
|---|---|
| *Your project* | list the commands you trust here: the regression script, a single test file, a replay of a recorded fault, a check of the release build |
| Any | failing unit/integration test; curl script against a dev server; CLI + fixture diffed against a known-good snapshot; replay of a captured payload/log; throwaway harness; fuzz loop; `git bisect run` script; old-vs-new differential |

Then tighten it: faster (narrow scope, skip unrelated setup), sharper (assert the exact symptom, not "didn't crash"), deterministic (pin time, seed RNG, file input instead of mic). For flaky bugs, raise the repro rate (loop 100x, stress, parallel) until it fails often enough to debug.

**Done when** you can show one command you already ran that is: red on the user's exact symptom; same verdict every run (or a pinned high rate); seconds to minutes, not a full gate; runnable without a human. If a human step is unavoidable (device-only, someone's phone), write a numbered step script for them and capture their output.

Can't build one? Stop and say so: list what you tried, and ask for access, a redacted artifact (log, crash report, screen recording with timestamps), or approval for temporary instrumentation. Don't theorise in its place.

## Phase 2: reproduce and minimise

Run the loop; confirm it fails the way the user described (wrong bug = wrong fix). Cut inputs, steps, config one at a time, re-running each time. **Done when** removing any remaining element turns the loop green.

## Phase 3: hypotheses

Write 3–5 ranked, falsifiable hypotheses: "If X is the cause, changing Y makes the bug disappear." Show the list to the user if they're present; don't block on it.

## Phase 4: instrument

One variable per probe, each probe tied to a hypothesis. Debugger beats logs; targeted logs beat "log everything". **Tag every temporary log** `[DEBUG-<4 hex>]` so cleanup is one grep. Perf bugs: baseline measurement first, then bisect.

## Phase 5: fix and prove

1. If a seam reaches the real bug pattern, turn the minimal repro into a failing test there first. No correct seam? Record that as a finding.
2. If you forced red by mutating code or a fixture, `diff` against a clean copy to prove the mutation landed.
3. Fix. The same loop goes green; then re-run the original un-minimised scenario and the project's full test gate.

## Phase 6: cleanup (done criteria)

- [ ] Original loop green; regression test passes (or missing seam documented)
- [ ] `grep -rn "DEBUG-"` finds none of your tags
- [ ] Throwaway harnesses deleted or moved to a marked debug folder (keep screenshots and logs that prove the result)
- [ ] The confirmed root cause is in the commit message; if it's a trap others will hit, save a memory
