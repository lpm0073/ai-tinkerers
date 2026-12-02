---
name: ai-tinkerers-git-commits
description: Use whenever the user asks you to "write a git commit", "write the commit", a commit message, or the git add, in the ai-tinkerers repository. Covers the never-execute rule, authorship, the one-command multiple -m format, conventional-commit types and scopes for a repository of manifests, the header length, zsh quoting traps, and how thorough the body must be.
---

# AI Tinkerers Git Commits

## The rule: write, never execute

"Write a git commit", in any wording or tone, means **hand the user the commands as text**: the `git add` and
the `git commit`, ready to paste. It never means run them, and it never means a bare commit message without
the command. Emphatic or frustrated phrasing asks for the same thing.

- Never run `git add`, `git commit`, `git reset`, `git restore`, `git push`, `git stash`, `git tag` or any other
  git command that writes. `.claude/settings.local.json` denies them too. The user stages, commits and pushes.
- Read-only git (`git status`, `git diff`, `git log`, `git show`) is fine, and needed.
- Don't volunteer a commit. Write one when asked.

## Authorship

You are the author; Lawrence McDaniel is the co-author:

- `--author="Claude <noreply@anthropic.com>"`
- The last `-m` is `Co-authored-by: Lawrence McDaniel <lpm0073@gmail.com>`.

## Format

Two code blocks: first the `git add`, listing every path explicitly, then exactly one `git commit`.

```console
git add src/plugins/aitinkerers-sql.yaml README.md
```

```console
git commit --author="Claude <noreply@anthropic.com>" \
  -m "<type>(<scope>): <subject>" \
  -m "<body paragraph>" \
  -m "<body paragraph or bullet list>" \
  -m "Co-authored-by: Lawrence McDaniel <lpm0073@gmail.com>"
```

- One `-m` per paragraph; git joins them with blank lines. No heredoc, no `-F`.
- Leave out of the `git add` whatever doesn't belong to the change, such as untracked work for another task. A
  move (`git mv`-style, a folder renamed) needs both sides: the deleted paths and the new ones, or `git add -A
  <old folder> <new folder>`.
- Inside the double-quoted messages, avoid backticks, `$` and `!`. The user's shell is zsh: backticks and `$`
  expand, and a `!` is history expansion that aborts the whole command (`zsh: event not found`). Reword rather
  than escape. Manifest placeholders such as `${environment_platform_domain}` are the usual trap: write
  "the environment_platform_domain placeholder" instead.
- Never write a CI skip instruction anywhere in the message, not even to describe one (`[skip ci]`,
  `[ci skip]`, `[no ci]`, `skip-checks: true`): GitHub reads the whole message and then runs no Checks.

## Header

`<type>(<scope>): <subject>`, imperative mood, lower case, no trailing period, **72 characters or fewer**.
Measure it, don't count by eye:

```console
printf %s "fix(plugins): send the course filters as query parameters" | wc -c
```

- **type:**
  - `fix`: a manifest that didn't work, or worked wrongly: a broken reference, a wrong endpoint, a SQL bug,
    a prompt that let the assistant guess, a wrong color.
  - `feat`: a new resource or capability, e.g. a third assistant, a new plugin, a new parameter.
  - `chore`: housekeeping with no change in behavior, e.g. renaming resources or files, tidying descriptions
    and annotations.
  - `docs`: the README or comments only. `ci`: the Checks workflow. `build`: the pre-commit config, Makefile,
    requirements and Dependabot. `refactor`: moving files around without changing a manifest's meaning.
- **scope:** the folder or area, e.g. `secrets`, `connections`, `plugins`, `llm-clients`, `readme`,
  `pre-commit`, `skills`. Leave it out for a change across the whole repository.

## Body

Write for a reader with no context, such as someone forking the demo months from now.

- Start with why: what was wrong or missing, and how it showed.
- Then area by area: a short paragraph naming the files, then one bullet per change, with the reason for any
  choice that isn't obvious. Name resources by `metadata.name` and files by path.
- Say how it was verified: `make check`, `check-references.py`, and whether the assistants were applied to a
  platform and asked a question, with what result. Say what wasn't verified.
- Plain sentences, good grammar.

## Before writing

1. Run `git status` and `git diff --stat` (and `git diff` on anything unclear), so the commit describes the
   working tree, not your memory of it.
2. If it's unclear which files belong in the commit, ask.
3. Measure the header with `wc -c`.
4. Start your reply with a one-line `Written for:` note naming the commit's readers.

See [references/canonical-git-commit.md](references/canonical-git-commit.md) for an example from this
repository.
