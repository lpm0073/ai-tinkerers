# Agent Skills for the AI Tinkerers demo

This folder holds the [Agent Skills](https://agentskills.io/specification) for working on this repository with
an AI coding agent such as Claude Code. A skill is a folder of written know-how, a `SKILL.md` and sometimes
`references/` and `scripts/`, that an agent loads only when a task needs it. They are developer tooling, like
the `Makefile` and `.pre-commit-config.yaml`, and no Smarter platform reads them.

| Skill                           | Use it when                                                                              |
| ------------------------------- | ---------------------------------------------------------------------------------------- |
| `ai-tinkerers-development`      | You're changing anything here: a manifest, the README, the checks. Start here.           |
| `ai-tinkerers-platform-testing` | You're applying the manifests to a Smarter platform and asking the assistants questions. |
| `ai-tinkerers-git-commits`      | You've been asked to write a commit.                                                     |

`ai-tinkerers-development/scripts/check-references.py` checks what the schema hooks can't: that every
Secret, connection and plugin a manifest names exists here, and that files are named and filed by kind. Run
it yourself after `make init`:

```console
venv/bin/python skills/ai-tinkerers-development/scripts/check-references.py
```

## How Claude Code finds them

Claude Code reads project skills from `.claude/skills/`, which is a symlink to this folder:

```console
mkdir -p .claude && ln -s ../skills .claude/skills
```

If the symlink breaks, for example on a Windows checkout without symlink support, the skills silently
disappear.

## Where these came from

These are trimmed from the skills for developing Smarter itself, in
[smarter-sh/smarter](https://github.com/smarter-sh/smarter/tree/main/skills), which cover the Django
platform, its containers, tests, docs and blog. Load those from a checkout of that repository when the work
is there.

## Changing a skill

- A skill is instructions an agent follows, often without asking: review a change here like a change to CI.
  Look for instructions unrelated to the skill's purpose, new network calls in scripts, and text that tells
  the agent to skip confirmations or checks.
- Keep `SKILL.md` short, explain why a rule exists, and point at real files instead of copying them.
- When a convention changes (a folder, a name, a check), update the skill in the same commit. A stale skill
  is followed as confidently as a current one.
- This repository is public: no keys, tokens, private hostnames or account ids, in a skill or anywhere.
