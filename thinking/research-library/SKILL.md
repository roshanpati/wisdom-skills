---
name: research-library
description: Check the persistent research library before running any research; save all new research into it. Use whenever a task involves research, market analysis, literature review, or "look into X".
---

# Research library — never pay for the same research twice

Keep one persistent research library at `~/research-library/` (change the path to suit you). Every substantial research effort (web research agents, literature reviews, market analyses, regulatory briefs) MUST flow through it.

## Before researching

1. Read `~/research-library/INDEX.md`.
2. If an existing report covers the question (even partially), READ IT and reuse it. Only research the *delta* — brief agents with "already covered: X, Y (see report); research only Z".
3. Reports carry dates. Treat anything older than ~6 months as needing a freshness check on fast-moving facts (prices, laws, app status), not a full re-run.

## After researching

1. Save the FULL report (not a summary) to `~/research-library/YYYY-MM-DD-<topic-slug>.md`. Keep evidence-strength labels, citations, and "could not verify" flags intact — they are the value.
2. Add one line to `INDEX.md`: `- [title](file.md) — YYYY-MM-DD — one-line scope + headline finding.`
3. When dispatching research subagents, put BOTH steps in their brief so they write their own reports to the library directly — the orchestrator should not have to copy results out of context.

## Rules

- The library is append-mostly. Never delete a report; if superseded, add a `> SUPERSEDED by <file>` header line.
- Reports are facts + citations, not decisions. Decisions live in the project repos (CLAUDE.md / decision docs) and may cite library reports by path.
- One report per topic per run. Split multi-lane research into one file per lane.
