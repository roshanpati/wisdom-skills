---
name: milestone-retro
description: Post-milestone retro that proposes the top 3 fixes to the agent environment. Use after a milestone, gate, release build, or a session with repeated agent mistakes.
---

# Milestone retro

Adapted from mattpocock/skills `retro`. Goal: make the next run cheaper and less error-prone by changing the environment (checks, pointers, docs), not by adding more prose rules.

## Steps

1. **Spawn one cheap agent.** Model: **sonnet** (reading logs and docs against a fixed checklist). Use **opus** only if the retro must judge a design or architecture failure. State the choice. Brief it with: the milestone/session, the repo path, the test reports folder, the git log range, and the checklist below. Read-only.
2. **Checklist** the agent works through, citing evidence for each candidate:
   - **Mechanical mistakes** (wrong path, banned API, missing env var, layout rule broken, forgotten migration): propose a deterministic check (lint rule, test, selftest case, pre-commit or Claude hook, script guard). A written rule is the fallback only when no check can catch it.
   - **Navigation**: time lost finding a file or fact; propose a precise pointer in CLAUDE.md or a doc.
   - **Steering bloat / no-ops**: CLAUDE.md, AGENTS.md or MEMORY.md lines that changed nothing or went stale; propose deletion or a move behind a pointer (skill `agent-docs`).
   - **Tool economy**: expensive or repeated tool calls, oversized agent models; propose the cheaper path. If you keep an optimization log, add missing rows and flag any lesson that was repeated.
   - **Missing information**: logs, dashboards or data the agent couldn't see.
   - **Review misses**: what the Standards or Spec reviewer (skill `two-axis-review`) should have caught.
   - **Model mapping**: if you keep a log of delegated work (model, task, result, defects), read the rows since the last retro; per model tier and task type, count results, defects found later and rework. Propose a tier change only where a tier shows repeated defects or rework (or a cheaper tier passed the same task type cleanly). Fill in any missing rows for this milestone's lanes first.
3. **Output: top 3 only**, ranked by cost of the mistake times how often it recurs. Each: the problem with evidence, the proposed fix, the file it changes, reversible or not. Done when there are exactly 3 (or fewer, with "nothing else recurring").
4. **Act.** Reversible, in-scope fixes (a new lint rule, test, pointer): build and report them. Changes to settings/hooks, global rules, or anything that spends money: propose to the owner with a recommended answer.
