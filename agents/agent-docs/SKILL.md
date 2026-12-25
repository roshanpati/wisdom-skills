---
name: agent-docs
description: Writing rules for agent-read docs. Use when creating or editing CLAUDE.md, AGENTS.md, a skill, or a memory file / MEMORY.md.
---

# Agent docs

Rules for any document an agent reads: a CLAUDE.md / AGENTS.md, a skill, a memory file, a doc reached by a pointer. Adapted from mattpocock/skills `writing-for-agents`.

## 1. Two loads

- **Context load**: always-loaded text (CLAUDE.md, AGENTS.md, MEMORY.md, every skill `description`) costs tokens and attention on every turn, fired or not.
- **On-demand**: a doc, memory file or skill body is paid for only when its pointer fires.

Default every line to on-demand. A line earns always-loaded status only if most sessions in that scope need it, or if missing it once does real damage (a spend gate, a secret rule, a never-touch-X boundary).

## 2. Pointers

A pointer is an always-loaded line that names material and the condition for reaching it: a skill description, a MEMORY.md hook, a CLAUDE.md line like "See `docs/X.md` (§Activation) for rollback".

- **Precise target**: exact path plus heading or section. "See the docs" is a weak pointer.
- **Leading word first**: the trigger word goes at the start, where it does the triggering.
- **One trigger per branch**: synonyms that rename the same case are one branch written twice; keep one.
- **No identity the body already says**: the pointer states what and when, not how.
- If a must-have doc is skipped in practice, sharpen the pointer wording first. Inline the material only if that fails.

## 3. Where each piece goes

- **Rule** (do / never do, a gate, a boundary): stays always-loaded, one line, stated positively. Pair a hard "never" with what to do instead.
- **Rationale, history, dated debate, step-by-step recipe, full config list**: move to a doc behind a pointer. Keep the date and decider on the rule line if the rule depends on them ("owner 2026-10-10").
- **Facts the environment already holds** (`package.json` scripts, `--help`, file layout): don't copy them. Copy only what lookup can't give: the unwritten convention, the reason, the trap.
- **Detail only some tasks need**: push behind a pointer. Detail every task needs: inline.
- Keep a concept's rule, caveats and pointer together under one heading, not scattered.

## 4. Pruning pass (CLAUDE.md, AGENTS.md, MEMORY.md)

Steps, in order. Done when every line is either a rule, a pointer, or a fact no lookup gives.

1. Count lines and bytes before (`wc -lc`).
2. For each line: is it a rule, a pointer, or rationale/history? Move rationale/history into a doc (an existing one if it fits; else a new one), then leave a one-line rule + precise pointer.
3. **Never drop a rule or fact.** Before shortening a pointer or hook, confirm every fact it holds exists in its target; if not, write it into the target first.
4. Delete no-ops: sentences that don't change behaviour versus the default ("be careful", "write clean code"). Delete the whole sentence.
5. Merge duplicates into one source of truth; other places point to it.
6. Count after; report before/after and a "moved X -> path §heading" list.

## 5. MEMORY.md specifics

- One line per memory: `- [Title](file.md) — hook`. Hook ≤ ~150 chars, the facts that decide whether to open the file (trigger, key rule, status). Details live in the file.
- New memory: write the file first (frontmatter `name`, `description`, `metadata.type`), then add its index line. Every `*.md` in the folder has exactly one index line.
- Superseded memory: update the file and its hook; don't add a second line for the same topic.

## 6. Skills

- `description` is always-loaded: one or two short sentences, "what it is. Use when <distinct branches>." No trigger synonym lists.
- Body: steps first (each ends on a checkable done-condition), reference after, long reference in sibling files behind pointers.
- Use our rules, not generic ones: name the model choice per subagent, approval gates (spend, release, push), research goes through the `research-library` skill.
- Prefer a deterministic check (lint, test, hook, script) over a written rule for anything mechanical.
