---
name: signature-feature-design
description: Playbook for designing a fun, talk-worthy product feature (a game mode, a collecting mechanic, a "moment" people screenshot) from idea to approved mockup to parallel implementation. Use when someone asks for something "unique, fun, catchy, viral", a hidden/secret mode, a Pokémon-GO-like or collection mechanic, or "iterate until you're proud" on a feature's design.
---

# Signature feature design

Distilled from a real collecting feature that was approved on its first showing. Tools in `tools/` next to this file.

## 0. Frame it (5 minutes, no agents)

- Write the feature's **one job** and its **signature moment**: the 2 seconds people will describe to a friend. Everything else serves that moment.
- List the binding constraints before designing: the project's copy rules, design system, banned looks (including the default look your AI tool falls into), safety, cost ceilings, what needs the owner's go (paid image runs, builds, publishing).
- If the feature is meant to be a secret, treat discoverability as a design problem (one wordless hint), not a tooltip.

## 1. Research in parallel (sonnet, through the `research-library` skill)

Check `~/research-library/INDEX.md` first. Then run three lanes at once, each writing its own report:
1. **The reference and the field**: how the famous version does it (e.g. Pokémon GO's catch), what existing competitors do and where they're weak, the psychology that makes it work (endowed progress, collection completion, variable reward from the real world, social proof). Study to differ, never to copy.
2. **IP and naming**: live trademarks on names/taglines/coined words (USPTO serials), patents on the mechanic's claims (what exactly is claimed: e.g. "aim + launch a catch item"), safe alternatives. Label risk high/medium/low; it's evidence, not legal advice.
3. **Feasibility and cost**: what the platform does on-device for free (e.g. Apple Vision animal detection, subject lift), which steps need a cloud model and their per-use cost, which library each step needs (and whether that forces a native rebuild).

## 2. Find the mechanic (one sentence wins)

Generate ~5 concepts for the core verb. Judge each on three tests and write the verdict down:
- **Does it feel like the verb?** (catching, finding, making…)
- **Is it clearly ours**, not the reference's? Avoid anything near the IP lane's claims.
- **Can someone describe it in one sentence?** ("You photograph birds to collect them.")
Pick one. Keep the best runners-up as *beats* inside the moment, and drop the rest with reasons. A verb people already say beats an invented one.

## 3. Choreograph the moment as beats

Break the signature moment into 4–6 beats. For each beat specify **motion + sound + haptic + the screenshot frame**. Rules that held up:
- Time budget: the reward is yours in under ~2 s. Never make the moment wait on the network; AI results arrive *during* a later beat (naming), and late facts land as an extra beat (a second stamp), not a spinner.
- One beat is the **screenshot frame** (for example, the shaped hole left behind by a peeled sticker).
- Feedback stacks at the finger: ring + word + sound + haptic, with a skill bonus for precision.
- Reduce Motion gets crossfades; haptics stay.

## 4. Give it its own world from a physical object

"Different app, same family": pick a real object the feature *is* (a sticker album with sleeve pockets, a passport with stamps) and derive materials from it: textures, stamped numbers, handwriting, rubber-stamp ink. That is what stops it reading as "dark mode". Keep the parent app's type and palette family; hide its chrome (no tab bar).

## 5. Virality and retention checklist (no dark patterns)

- A **verb** people repeat, a **bragging bonus**, a **screenshot frame**, a **before/after**.
- A **give-away to a non-user** (for example, a card they can keep by scanning a code, so their first look at the app is about them).
- A **secret** worth showing someone; findable through one wordless hint.
- **Endowed progress** (the first item is already theirs; the next ones are the most likely finds).
- Reasons to return without streaks: a weekly target, repeat-meeting stamps, a list that never really ends.
- Guardrails: rarity only from the real world, no paid packs, no leaderboards by default, no exact locations or maps of other people's things, no use at driving speed.

## 6. Art (only with the owner's explicit go for paid generation)

- Preflight cost and get an explicit go per run. Record credits used.
- Characters must be **faithful to the source photo** (same pose, markings, colours) — critique round 1 failed on generic drawings that didn't look like the subject.
- Post-process with `tools/sticker_tools.py` (trim, silhouette, die-cut sticker, the hole a peeled sticker leaves). Convert to webp with cwebp.
- Ship what the product can really produce: if v1 can't afford/run the art model, the mockup and demo data must show the v1 art.

## 7. Mockup as one HTML page, every screen addressable

Single file, artifact-safe (tokens on `:root`, fonts from Google Fonts, inline assets or files beside it). Requirements:
- Every phone screen renders alone with `?shot=<id>` at 390×844 → `tools/shots.sh MOCKUP.html OUT ids…`, contact sheet with `tools/sheet.py DIR OUT.png id1,id2`.
- Live demos of the moment and the navigation (replay buttons).
- Sections: the moment beat by beat · how you get there · every screen grouped by journey · user flow (mermaid) · before/after per critique round · components table (what it does | motion, sound, haptic | build note) · the concepts tried and why · copy table with a launch-safe toggle · what makes it spread · build path (v1 / v1.1 / never) · decisions needed.
- Look at every screenshot yourself before showing anyone.

## 8. Critique loop until proud (opus critic, independent)

Send the screenshots + the brief to a fresh opus agent as an adversarial design critic ("would you ship this; what reads wrong; what's generic"). Fix, re-render, re-critique. Two rounds caught, in order: art not resembling the subject, a night mode that read as dark mode, a moment that waited on AI, a blurry cutout edge, a card whose layout drifted between screens, a logical slip (the weekly target was something already owned). Show the before/after pairs on the page; they sell the decisions.

## 9. Publish and ask

Publish the page as an artifact (private), lead the reply with an executive summary, list the open decisions with a recommended default for each. Never claim features ship before they're built.

## 10. Implementation handoff (when approved)

1. **Serial foundation** (integrator): build spec doc mapping every screen → mockup `?shot=` id → code file → owner lane; shared types, one copy file (with the launch-safe switch), theme tokens for the new world, native/API contracts with JS fallbacks, routes, dev params that open every screen *and every phase of the moment* frozen, demo data using shippable art. Commit.
2. **Parallel lanes by file ownership** (no lane commits; integrator commits): native/platform (opus), world + collection screens (opus — ships to users, high craft), the moment (opus), data/backend/AI endpoint with eval (sonnet). Each lane verifies by screenshotting its screens next to the mockup shots (web render or simulator; reserve the single allowed simulator for one lane at a time).
3. **Integrate**, run on the simulator, screenshot every screen and phase, then rerun the opus critique against the *mockup* until it passes. Device-only proofs (camera, haptics, sound, on-device ML) go on a checklist for the test build.
