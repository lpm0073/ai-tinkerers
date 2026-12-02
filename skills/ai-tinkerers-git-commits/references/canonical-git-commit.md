# Canonical Git Commit

A real commit from this repository (939b5f7), in the required format. What makes it a good one:

- The header names what the commit achieves, in 72 characters or fewer.
- The first paragraph says what changed for the reader of the repository.
- The second explains why the tooling had to change too (the schema checks had stopped matching any file),
  then lists each file's change with its reason.
- Nothing in the quoted messages expands in zsh: no backticks, `$` or `!`.

One thing to add to a commit like it: a paragraph on how it was verified, e.g. that `make check` passed and
the schema hooks validated each manifest.

```console
git add README.md .pre-commit-config.yaml .github/ Makefile requirements.txt .smarterignore
```

```console
git commit --author="Claude <noreply@anthropic.com>" \
  -m "docs: rewrite the README for the demo, and align the checks" \
  -m "Rewrite the README around the eight remaining manifests: the SQL and API course advisors, their plugins, connections and secrets. Document that the ApiConnection template's baseUrl comes from smarter_settings (the scheme of environment_url, and environment_platform_domain)." \
  -m "Align the tooling with the flattened connections/ and plugins/ folders, whose manifests the schema checks had stopped matching, so that they passed without checking anything:" \
  -m "- pre-commit: match connections/*-db, connections/*-api, plugins/*-sql and plugins/*-api; drop the rules for removed kinds and the shellcheck hook
- CI: drop the Test workflow and the course database job, which ran the removed tests/ and scripts/
- Makefile, requirements.txt, .smarterignore, dependabot.yml: drop what referred to tests/ and scripts/" \
  -m "Co-authored-by: Lawrence McDaniel <lpm0073@gmail.com>"
```
