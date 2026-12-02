---
name: ai-tinkerers-development
description: Start here for any change to the ai-tinkerers repository, the AI Tinkerers demo of Smarter's no-code tool calling, which holds only Smarter YAML manifests (Secrets, a SqlConnection, an ApiConnection template, a SqlPlugin, an ApiPlugin and two LLMClients) plus its README, pre-commit checks and CI. Use when adding or editing a manifest, a prompt, a plugin's SQL or parameters, an assistant's styles, the README's manifest tables, .smarterignore, or the checks. Covers the layout, the dependency order, naming, the backend values that keep their stackademy names, the template placeholders, the reference checker script, how to validate, and which other ai-tinkerers skill to load.
---

# AI Tinkerers Development

This repository is a demo for a talk at AI Tinkerers in Cambridge, MA. AI Tinkerers is a real organization; the
**AI Tinkerers Online Coding Academy** ("the Academy") is a fictional online coding academy that it sponsors, not a
business. The Academy offers 48 computer science courses, whose catalogue lives in a private database and behind a
private web api. Call it the Academy, never just "AI Tinkerers", in the README and in the manifests. Two
Smarter assistants answer students' questions from that catalogue, one through a **SqlPlugin**, one through
an **ApiPlugin**, with no code: only manifests. The README tells the story. Read it before changing anything a
reader sees.

There is no application code here. Every change is to a YAML manifest, the README, or the tooling that
checks them.

## Layout

| Path                          | What lives there                                                                  |
| ----------------------------- | --------------------------------------------------------------------------------- |
| `src/secrets/`                | Two `Secret`s: the course database password and the course catalogue api key      |
| `src/connections/`            | A `SqlConnection` (`*-db.yaml`) and an `ApiConnection` template (`*-api.yaml.tpl`) |
| `src/plugins/`                | A `SqlPlugin` (`*-sql.yaml`) and an `ApiPlugin` (`*-api.yaml`)                      |
| `src/llm-clients/`            | The two `LLMClient`s, the assistants                                              |
| `.smarterignore`              | Files a Smarter platform must never apply when it loads the repository            |
| `.pre-commit-config.yaml`     | The checks: housekeeping, yamllint, codespell, and each kind's JSON Schema         |
| `.github/workflows/checks.yml`| Runs the pre-commit checks on every pull request and push to main                  |
| `skills/`                     | These skills, symlinked to `.claude/skills`                                       |

The manifests moved from the root into `src/` in December 2026. If `.pre-commit-config.yaml`'s `files:`
patterns or the README's links still say `^secrets/`, `connections/...` without `src/`, they match nothing:
the schema hooks then pass without checking a single file. Fix that in the same change.

## How the manifests fit together

```text
Secret ─▶ SqlConnection ─▶ SqlPlugin ─▶ LLMClient aitinkerers_sql
Secret ─▶ ApiConnection ─▶ ApiPlugin ─▶ LLMClient aitinkerers_api
```

A manifest refers to another by its `metadata.name`, never by file name:

- a `SqlConnection`'s `spec.connection.password` and an `ApiConnection`'s `spec.connection.apiKey` name a Secret
  (the Secret's name, never the password itself);
- a plugin's `spec.connection` names a connection of the matching kind;
- an LLMClient's `spec.plugins` lists plugin names.

Apply them in that order: Secrets, connections, plugins, LLMClients. A resource can refer only to one that
already exists. A platform that loads the repository works the order out itself.

## Naming

- `metadata.name` is snake_case with the `aitinkerers_` prefix, e.g. `aitinkerers_catalog_db`.
- The file is named after it, with hyphens: `aitinkerers-catalog-db.yaml`. The schema hooks tell kinds apart by
  the suffix (`connections/*-db`, `connections/*-api`, `plugins/*-sql`, `plugins/*-api`), so keep it.

## Backend values

These values point at the course database and api in the Smarter backend, which still use the `stackademy`
names. Leave them as they are:

- the SqlConnection's `database: stackademy` and `username: stackademy_catalog`, and the db password Secret's
  value, `stackademy_catalog`;
- the ApiPlugin's `endpoint: /api/v1/demos/stackademy/course-catalogue/`;
- the api key Secret's value, `stackademy_catalog_api_key`.

## The ApiConnection template

`*-api.yaml.tpl` holds `baseUrl: ${environment_platform_scheme}://${environment_platform_domain}`. When a platform
loads the repository, `smarter/smarter/lib/manifest/template.py` fills in those two, and only those two. Don't
add other placeholders. The web console's **Apply Manifest** page and the cli api don't render templates: to
apply it by hand, render a `.yaml` copy outside the repository (see `ai-tinkerers-platform-testing`).

## Rules

1. **Never run git write commands.** `git add`, `commit`, `push`, `reset`, `restore`, `stash`, `checkout` are
   denied in `.claude/settings.local.json` anyway. "Write the commit" means hand the user the commands. See
   `ai-tinkerers-git-commits`.
2. **This repository is public.** The two Secrets hold public demo credentials of a demo database and api,
   and say so. Never commit any other credential, token, private hostname or account id.
3. **No `status:` section.** Smarter writes it on resources it has applied. It is runtime state, not source.
4. **The schemas are the platform's.** Each kind's JSON Schema is in the Smarter repository, at
   `../../smarter-sh/smarter/smarter/smarter/apps/api/v1/contract/sam/<Kind>.schema.json`, beside an
   `<Kind>.example.json`. Read those for a field's meaning and allowed values. Never edit them from here.
5. **A change a reader sees updates the README** in the same change: its manifest tables, file links, Mermaid
   diagrams and examples.

## Checking a change

```console
make init                                                              # once: venv/ with pre-commit
make check                                                             # every hook on every tracked file
venv/bin/pre-commit run --files src/plugins/aitinkerers-sql.yaml        # new or untracked files: --all-files skips them
venv/bin/python skills/ai-tinkerers-development/scripts/check-references.py
```

- `make check` runs the hooks, including the schema validation, which downloads each schema from the Smarter
  repository's `main` on GitHub, so it needs the network.
- `check-references.py` checks what the schemas can't: that every referenced Secret, connection and plugin
  exists here, that files are named and filed by kind, that templates use only the two placeholders, and that
  no manifest has a `status`. Exit code 1 means an error. Warnings (a file named differently from its
  manifest) don't fail it, but fix them.
- Under zsh, pass file lists with `xargs`: `git diff --name-only | xargs venv/bin/pre-commit run --files`.
- Proving that a manifest really works means applying it to a platform and chatting with the assistant. See
  `ai-tinkerers-platform-testing`.

A failed **Checks** run on GitHub is one job running these same hooks: `gh run view <run id> --log-failed`
shows the failing hook, and `make check` reproduces it locally.

## Which skill to load

| Task                                                                  | Skill                            |
| --------------------------------------------------------------------- | -------------------------------- |
| Applying, validating or chatting with the manifests on a platform      | `ai-tinkerers-platform-testing`  |
| Writing a commit                                                      | `ai-tinkerers-git-commits`       |

## Definition of done

- `make check` and `check-references.py` pass, and no file is named differently from its manifest.
- The README matches the manifests.
- If an assistant's behavior changed, you applied it to a local platform and asked it a question, or your
  summary says you couldn't.
- Your summary says what changed, what you verified, and what you skipped.
