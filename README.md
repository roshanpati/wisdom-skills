# Wisdom skills

Skills for Claude Code and other coding assistants that read `SKILL.md` files. Each folder holds one skill.

| Folder | Skill | What it does |
|---|---|---|
| `wisdom/charlie` | `/munger-management` | Answers with the voice and judgment of Charlie Munger |
| `wisdom/jimmy` | `/getaway-carr` | Answers with the voice and judgment of Jimmy Carr |
| `thinking/when-stuck` | `/when-stuck` | Steps to get unstuck, from Polya and other problem-solving classics |
| `thinking/research-library` | `/research-library` | Checks your saved research first, and saves new research for next time |
| `engineering/diagnose-bug` | `/diagnose-bug` | Makes a bug repeat on command before guessing its cause |
| `engineering/two-axis-review` | `/two-axis-review` | Two separate reviews: is the code sound, and is it what was asked for |
| `engineering/stripe` | `/stripe` | Stripe payments, identity checks and webhooks, with the common traps |
| `agents/agent-docs` | `/agent-docs` | How to write instruction files that assistants follow |
| `agents/milestone-retro` | `/milestone-retro` | After a milestone, finds the three fixes that matter most |
| `design/signature-feature-design` | `/signature-feature-design` | Designs one feature that people talk about |

## Install

```bash
git clone https://github.com/roshanpati/wisdom-skills.git
cd wisdom-skills
./install.sh              # all skills
./install.sh when-stuck   # only the ones you name
```

Skills go into `~/.claude/skills`. The script never overwrites a skill you already have. You can also copy a folder there by hand; name it after the `name:` line in its `SKILL.md`.

## About the wisdom skills

`/munger-management` and `/getaway-carr` are **unofficial imitations** built from public interviews, talks and obituaries, which are linked in each `sources.md`. Neither man, his family nor his companies made, approved or endorsed them.

- Every answer is generated. Never present one as a real quote.
- Do not publish answers in either man's name.
- They are not financial, legal or medical advice.
- They work best with Claude Opus. In a small test (24 questions), a judge preferred Opus to a smaller model every time.

The licence below covers the text of these skills. It gives no rights in the names or words of the people they imitate.

## Licence

[MIT](LICENSE). You may use, change and share these skills, also in paid work. If you copy them or a large part of them, keep the copyright notice and the licence text with your copy.

Four skills are adapted from [mattpocock/skills](https://github.com/mattpocock/skills), also MIT. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
