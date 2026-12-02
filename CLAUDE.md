# CLAUDE.md

Guidance for Claude Code (and other coding agents) working in this repository.

This repository is the **AI Tinkerers demo** of [Smarter](https://smarter.sh)'s no-code tool calling: an AI
course advisor for the AI Tinkerers Online Coding Academy, a fictional online coding academy sponsored by AI
Tinkerers, whose catalogue lives in a private database and behind a
private web api. It holds only Smarter YAML manifests (two Secrets, a SqlConnection, an ApiConnection
template, a SqlPlugin, an ApiPlugin and two LLMClients) under `src/`, plus the README and the checks. There
is no application code.

Smarter itself (the Django platform, its containers, tests and docs) lives in `../../smarter-sh/smarter`. Its
rules about Django, Docker, coverage and Sphinx don't apply here.

Detailed know-how is in the Agent Skills under `skills/` (symlinked to `.claude/skills`). **Load
`ai-tinkerers-development` first for any change.**

## Hard rules

1. **Never run git write commands.** "Write the commit" means hand the user the `git add` and `git commit`
   commands as text. See `ai-tinkerers-git-commits`.
2. **This repository is public.** The two Secrets hold public demo credentials and say so. No other key,
   token, private hostname or account id, anywhere.
3. **The backend values keep their `stackademy` names:** the course database, its user and password, the
   course catalogue's route and its api key. See `ai-tinkerers-development`, "Backend values".
4. **Manifests are source, not runtime state:** no `status:` section.
5. **A change a reader sees updates the README** in the same change.

## Checking a change

```console
make init                                                               # once
make check                                                              # the pre-commit hooks, schemas included
venv/bin/python skills/ai-tinkerers-development/scripts/check-references.py
```

To prove an assistant really works, apply the manifests to a local Smarter platform and ask it a question:
see `ai-tinkerers-platform-testing`. Live, billable model calls for that are fine. Never deploy an LLMClient.

## Definition of done

- `make check` and `check-references.py` pass.
- The README matches the manifests.
- Your summary says what changed, what you verified, and what you skipped.
