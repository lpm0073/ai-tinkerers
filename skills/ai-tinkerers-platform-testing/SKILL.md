---
name: ai-tinkerers-platform-testing
description: Use when an ai-tinkerers manifest must be proven against a real Smarter platform, e.g. to validate or apply the Secrets, connections, plugins or LLMClients, render the ApiConnection template, ask an assistant (aitinkerers_sql, aitinkerers_api) a question to see that its tool call works, or clean up afterwards. Covers checking the local platform is up, POSTing to its cli api with a throwaway api key instead of running the smarter CLI, rendering the .yaml.tpl, the apply order, the prompt endpoint, and deleting what you created.
---

# Testing the Manifests on a Smarter Platform

The pre-commit hooks only prove a manifest matches its schema. Whether the SQL runs, the api answers and the
assistant calls its tool shows only on a platform. Use the local one, from the Smarter repository at
`../../smarter-sh/smarter`, at `http://localhost:9357`.

## 1. Is it running?

```console
curl -s -o /dev/null -w '%{http_code}\n' --max-time 5 http://localhost:9357/    # 302 means up
```

Anything else: tell the user the local platform is down, and that it's started from the Smarter repository
with `make run`. Don't start it from here, and never in the foreground: `make run` never returns. Never point
these steps at a deployed platform unless the user asks for that one by name.

## 2. A throwaway api key

Use HTTP, not the `smarter` CLI: the CLI is a separate program with its own failure points, and its
configured key goes stale whenever the dev database is rebuilt. Create a key for the platform's admin user,
marked for deletion:

```console
docker exec smarter-api bash -c 'cd /home/smarter_user/smarter && python manage.py shell -c "
from smarter.lib.drf.models import SmarterAuthToken
from smarter.apps.account.utils import smarter_cached_objects as s
from smarter.apps.account.models import UserProfile
u = s.smarter_admin
up = UserProfile.objects.filter(user=u).first()
_, key = SmarterAuthToken.objects.create(user=u, user_profile=up, name=\"aitinkerers_probe\", description=\"DELETE ME\", is_active=True)
print(\"KEY=\" + key)
"' 2>/dev/null | grep '^KEY='
```

The key is shown once. Keep it in a shell variable or your scratchpad, never in this repository.

## 3. Render the template

The cli api doesn't fill in `${...}` placeholders. Render a copy into your scratchpad, never into the
repository:

```console
sed -e 's|${environment_platform_scheme}|http|' -e 's|${environment_platform_domain}|localhost:9357|' \
  src/connections/aitinkerers-catalog-api.yaml.tpl > "$SCRATCH/aitinkerers-catalog-api.yaml"
```

The plugin's api calls are made from inside the `smarter-api` container or a worker, where `localhost:9357`
may not be the platform. If the ApiPlugin's call fails to connect, say so, and try the platform's address as the
containers see it.

## 4. Validate, then apply, in order

| Command  | Request                                                          |
| -------- | ---------------------------------------------------------------- |
| validate | `POST /api/v1/cli/validate/`, the manifest YAML as the body       |
| apply    | `POST /api/v1/cli/apply/`, the manifest YAML as the body          |
| describe | `POST /api/v1/cli/describe/<Kind>/?name=<name>`                   |
| get      | `POST /api/v1/cli/get/<Kind>/`                                    |
| delete   | `POST /api/v1/cli/delete/<Kind>/?name=<name>`                     |
| prompt   | `POST /api/v1/cli/prompt/<llmclient name>/`, a chat request       |

```console
for f in src/secrets/*.yaml src/connections/aitinkerers-catalog-db.yaml "$SCRATCH/aitinkerers-catalog-api.yaml" \
         src/plugins/*.yaml src/llm-clients/*.yaml; do
  echo "== $f"
  curl -s -X POST -H "Authorization: Token $KEY" -H "Content-Type: application/x-yaml" \
    --data-binary @"$f" http://localhost:9357/api/v1/cli/apply/
  echo
done
```

- **Always send `Content-Type: application/x-yaml`.** Without it Django parses the body as a form, sees no
  manifest, and answers `Could not find broker for None manifest`, for a valid manifest.
- Use `--data-binary`, not `-d`, so the YAML's newlines survive.
- Responses are JSON: `{"data": ...}` on success, an error and a matching HTTP status otherwise.
- The routes are in `../../smarter-sh/smarter/smarter/smarter/apps/api/v1/cli/urls.py`. Read the prompt view
  there for its request body before calling it.

Ask each assistant one of its example prompts, e.g. _"My budget is $1,000. What courses can I take?"_, and
check that the answer names real courses (CS210 Artificial Intelligence, ...), which proves the tool call
reached the catalogue. These are live, billable model calls, which is fine. Don't deploy an LLMClient
(`deploy`): it creates real infrastructure, and the manifests keep `deployed: false` on purpose.

## 5. Clean up

Delete what you applied, in reverse order (LLMClients, plugins, connections, Secrets), unless the user wants to
keep it, then the key:

```console
docker exec smarter-api bash -c 'cd /home/smarter_user/smarter && python manage.py shell -c "
from smarter.lib.drf.models import SmarterAuthToken
print(SmarterAuthToken.objects.filter(name=\"aitinkerers_probe\", description=\"DELETE ME\").delete())
"' 2>/dev/null
```
