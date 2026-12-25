---
name: two-axis-review
description: Review a diff, branch or milestone as two separate reviewers, Standards and Spec. Use for code/security review rounds and before a gate, merge or release build.
---

# Two-axis review

Adapted from mattpocock/skills `code-review`. A change can follow every standard and build the wrong thing, or do exactly what was asked and break the repo's conventions. Two reviewers, two reports, never merged.

## Steps

1. **Pin the diff.** `git rev-parse <base>` resolves and `git diff <base>...HEAD --stat` is non-empty. Note `git log <base>..HEAD --oneline`. Done when both commands work.
2. **Find the spec.** In order: the brief or decision for this work, the PLAN.md milestone and exit checks, the design doc, `docs/DECISIONS.md`, project CLAUDE.md product/copy rules, `docs/GLOSSARY.md`. Done when you have paths (or "no spec": the Spec reviewer then checks only CLAUDE.md product/copy rules).
3. **Find the standards.** Project CLAUDE.md/AGENTS.md rules, lint/tsc config, existing patterns in neighbouring files, known traps for that project.
4. **Spawn both reviewers in one message** (parallel). Model: **opus** for both when the diff ships to users, touches auth/data/money/privacy, or is a release gate (adversarial review); **sonnet** for a small, low-risk diff. State the choice and reason. Each brief is self-contained: diff command, commit list, file paths to read, "under 400 words, cite file:line, label each finding blocker / should-fix / judgement call".
   - **Standards**: correctness bugs, security (secrets, auth, RLS, injection, PII in logs), error handling, tests (tautological tests, tests at the wrong seam), code quality versus this repo's idioms. Fowler smells (duplicated code, speculative generality, feature envy, shotgun surgery, mysterious names) only as judgement calls; repo conventions override them. Skip what lint/tsc already enforces.
   - **Spec**: (a) asked for but missing or partial; (b) built but not asked for (scope creep); (c) present but wrong. Includes design and copy rules, banned words, design tokens and glossary terms. Quote the spec line for each finding.
5. **Verify before fixing.** For every blocker and should-fix, confirm it yourself (read the code, run the test, reproduce) before acting. Mark each finding confirmed / false positive. Done when every finding has a verdict.
6. **Report** (exec summary first): one line per axis (count, worst confirmed issue), then `## Standards` and `## Spec` sections kept separate. No cross-axis ranking. Fix confirmed findings within the task's scope; list the rest for the owner.
